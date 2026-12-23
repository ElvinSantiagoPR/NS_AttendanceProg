import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import Mock, patch

from app import AttendanceApp
from attendance import AttendanceRepository, PaymentRepository


class RecordEditorHarness:
    _record_editor_dirty = AttendanceApp._record_editor_dirty
    _select_record_student = AttendanceApp._select_record_student
    _toggle_record_payment = AttendanceApp._toggle_record_payment
    _save_record_edits = AttendanceApp._save_record_edits

    def __init__(self, path: Path) -> None:
        self.attendance_date = date(2025, 12, 10)
        self.attendance_repository = AttendanceRepository(path / "attendance.csv")
        self.payment_repository = PaymentRepository(path / "payments.csv")
        self.attendance_repository.mark_attendance("Ana", "Present", self.attendance_date)
        self.attendance_statuses = {"Ana": "Present"}
        self.record_saved_statuses = self.attendance_statuses.copy()
        self.record_payment_statuses = {"Ana": "Unpaid", "Ben": "Unpaid"}
        self.record_saved_payment_statuses = self.record_payment_statuses.copy()
        self.record_selected_student = "Ana"
        self.attendance_status_label = Mock()
        self._update_record_editor = Mock()

    def _t(self, text: str, **values: object) -> str:
        return text.format(**values)


class RecordEditorTests(unittest.TestCase):
    def test_partial_save_preserves_unsaved_payment_for_retry(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            editor = RecordEditorHarness(Path(directory))
            editor.attendance_statuses["Ana"] = "Absent"
            editor.record_payment_statuses["Ana"] = "Paid"
            with patch.object(editor.payment_repository, "save_payment_changes",
                              side_effect=OSError("disk error")), \
                 patch("app.messagebox.showerror") as showerror:
                editor._save_record_edits(editor.attendance_status_label)

            self.assertIn("Attendance was saved, but payment was not", showerror.call_args.args[1])
            self.assertEqual(editor.record_saved_statuses["Ana"], "Absent")
            self.assertEqual(editor.record_saved_payment_statuses["Ana"], "Unpaid")
            self.assertTrue(editor._record_editor_dirty())
            editor._save_record_edits(editor.attendance_status_label)
            self.assertFalse(editor._record_editor_dirty())
            self.assertEqual(editor.attendance_repository.load_records()[0].status, "Absent")
            self.assertEqual(editor.payment_repository.load_records()[0].status, "Paid")

    def test_student_without_attendance_can_save_payment_and_cancel_switch(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            editor = RecordEditorHarness(Path(directory))
            editor._select_record_student("Ben")
            editor._toggle_record_payment()
            with patch("app.messagebox.askyesno", return_value=False):
                editor._select_record_student("Ana")
            self.assertEqual(editor.record_selected_student, "Ben")
            editor._save_record_edits(editor.attendance_status_label)
            self.assertEqual(len(editor.attendance_repository.load_records()), 1)
            self.assertEqual(editor.payment_repository.load_records()[0].student_name, "Ben")
            self.assertFalse(editor._record_editor_dirty())
