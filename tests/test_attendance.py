import csv
from datetime import date
from pathlib import Path
import tempfile
import unittest

from attendance import (
    AttendanceRecord,
    AttendanceRepository,
    PaymentRecord,
    PaymentRepository,
    StudentRepository,
)
from localization import LanguagePreferenceRepository, translate


class AttendanceRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.csv_path = Path(self.temp_dir.name) / "data" / "attendance.csv"
        self.repository = AttendanceRepository(self.csv_path)

    def test_creates_csv_with_header_when_loading_missing_file(self) -> None:
        self.assertEqual(self.repository.load_records(), [])
        with self.csv_path.open(encoding="utf-8", newline="") as csv_file:
            self.assertEqual(next(csv.reader(csv_file)), ["Date", "StudentName", "Status"])

    def test_saves_and_loads_attendance_records(self) -> None:
        expected_date = date(2026, 10, 25)
        record = self.repository.mark_attendance(
            "  John Smith  ", "Present", expected_date
        )

        self.assertEqual(record.student_name, "John Smith")
        self.assertEqual(self.repository.load_records(), [record])
        with self.csv_path.open(encoding="utf-8", newline="") as csv_file:
            self.assertEqual(
                list(csv.reader(csv_file)),
                [["Date", "StudentName", "Status"], ["2026-10-25", "John Smith", "Present"]],
            )

    def test_marking_same_student_and_date_updates_existing_record(self) -> None:
        expected_date = date(2026, 10, 25)
        self.repository.mark_attendance("Jane Doe", "Present", expected_date)
        updated = self.repository.mark_attendance("jane doe", "Absent", expected_date)

        self.assertEqual(updated.student_name, "jane doe")
        self.assertEqual(
            self.repository.load_records(),
            [updated],
        )

    def test_rejects_empty_student_name(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            self.repository.mark_attendance("  ", "Present")

    def test_save_attendance_updates_day_and_preserves_other_dates(self) -> None:
        previous_day = date(2026, 10, 24)
        attendance_day = date(2026, 10, 25)
        self.repository.mark_attendance("Alex Kim", "Absent", previous_day)
        self.repository.mark_attendance("Jane Doe", "Absent", attendance_day)

        self.repository.save_attendance(
            [
                AttendanceRecord(attendance_day, "Jane Doe", "Present"),
                AttendanceRecord(attendance_day, "John Smith", "Absent"),
            ]
        )

        self.assertEqual(
            self.repository.load_records(),
            [
                AttendanceRecord(previous_day, "Alex Kim", "Absent"),
                AttendanceRecord(attendance_day, "Jane Doe", "Present"),
                AttendanceRecord(attendance_day, "John Smith", "Absent"),
            ],
        )

    def test_save_attendance_rejects_duplicate_entries(self) -> None:
        attendance_day = date(2026, 10, 25)
        with self.assertRaisesRegex(ValueError, "Duplicate attendance entry"):
            self.repository.save_attendance(
                [
                    AttendanceRecord(attendance_day, "Jane Doe", "Present"),
                    AttendanceRecord(attendance_day, "jane doe", "Absent"),
                ]
            )

    def test_rename_student_history_updates_all_dates_case_insensitively(self) -> None:
        self.repository.mark_attendance("Jane Doe", "Present", date(2026, 10, 24))
        self.repository.mark_attendance("jane doe", "Absent", date(2026, 10, 25))
        self.repository.mark_attendance("John Smith", "Present", date(2026, 10, 25))

        self.repository.rename_student_history("JANE DOE", "Jane Santiago")

        self.assertEqual(
            self.repository.load_records(),
            [
                AttendanceRecord(date(2026, 10, 24), "Jane Santiago", "Present"),
                AttendanceRecord(date(2026, 10, 25), "Jane Santiago", "Absent"),
                AttendanceRecord(date(2026, 10, 25), "John Smith", "Present"),
            ],
        )


class PaymentRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.csv_path = Path(self.temp_dir.name) / "payments.csv"
        self.repository = PaymentRepository(self.csv_path)

    def test_creates_csv_with_header_when_loading_missing_file(self) -> None:
        self.assertEqual(self.repository.load_records(), [])
        with self.csv_path.open(encoding="utf-8", newline="") as csv_file:
            self.assertEqual(
                next(csv.reader(csv_file)),
                ["Month", "StudentName", "Status"],
            )

    def test_saves_and_replaces_one_month(self) -> None:
        self.repository.save_month(
            "2026-12",
            [PaymentRecord("2026-12", "John Smith", "Paid")],
        )
        self.repository.save_month(
            "2026-12",
            [PaymentRecord("2026-12", "John Smith", "Unpaid")],
        )

        self.assertEqual(
            self.repository.load_records(),
            [PaymentRecord("2026-12", "John Smith", "Unpaid")],
        )

    def test_rejects_invalid_month_and_status(self) -> None:
        with self.assertRaisesRegex(ValueError, "Invalid payment month"):
            self.repository.save_month(
                "2026-13",
                [PaymentRecord("2026-13", "John Smith", "Paid")],
            )
        with self.assertRaisesRegex(ValueError, "Payment status must be"):
            self.repository.save_month(
                "2026-12",
                [PaymentRecord("2026-12", "John Smith", "Pending")],
            )

    def test_payment_changes_preserve_other_students_and_months(self) -> None:
        self.repository.save_month(
            "2026-12",
            [
                PaymentRecord("2026-12", "Ana", "Unpaid"),
                PaymentRecord("2026-12", "Former Student", "Paid"),
            ],
        )
        self.repository.save_month(
            "2026-11", [PaymentRecord("2026-11", "Ana", "Paid")]
        )

        self.repository.save_payment_changes(
            "2026-12", [PaymentRecord("2026-12", "ana", "Paid")]
        )

        self.assertEqual(
            self.repository.load_records(),
            [
                PaymentRecord("2026-11", "Ana", "Paid"),
                PaymentRecord("2026-12", "ana", "Paid"),
                PaymentRecord("2026-12", "Former Student", "Paid"),
            ],
        )


class StudentRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.csv_path = Path(self.temp_dir.name) / "data" / "students.csv"
        self.repository = StudentRepository(self.csv_path)

    def test_creates_csv_with_header_when_loading_missing_file(self) -> None:
        self.assertEqual(self.repository.load_students(), [])
        with self.csv_path.open(encoding="utf-8", newline="") as csv_file:
            self.assertEqual(next(csv.reader(csv_file)), ["StudentName"])

    def test_adds_trimmed_name_and_persists_roster(self) -> None:
        self.assertTrue(self.repository.add_student("  John Smith  "))
        self.assertEqual(self.repository.load_students(), ["John Smith"])

    def test_ignores_case_insensitive_duplicate(self) -> None:
        self.repository.add_student("Jane Doe")

        self.assertFalse(self.repository.add_student("  jane doe "))
        self.assertEqual(self.repository.load_students(), ["Jane Doe"])

    def test_rejects_empty_student_name(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be empty"):
            self.repository.add_student("  ")

    def test_renames_student_and_rejects_existing_name(self) -> None:
        self.repository.add_student("Jane Doe")
        self.repository.add_student("John Smith")

        self.assertFalse(self.repository.rename_student("Jane Doe", " john smith "))
        self.assertTrue(self.repository.rename_student("Jane Doe", "Jane Santiago"))
        self.assertEqual(
            self.repository.load_students(),
            ["Jane Santiago", "John Smith"],
        )


class LanguagePreferenceRepositoryTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.csv_path = Path(self.temp_dir.name) / "data" / "language.csv"
        self.repository = LanguagePreferenceRepository(self.csv_path)

    def test_creates_default_english_preference(self) -> None:
        self.assertEqual(self.repository.load_language(), "en")
        with self.csv_path.open(encoding="utf-8", newline="") as csv_file:
            self.assertEqual(list(csv.reader(csv_file)), [["Language"], ["en"]])

    def test_persists_spanish_preference(self) -> None:
        self.repository.save_language("es")

        self.assertEqual(self.repository.load_language(), "es")

    def test_translates_and_formats_dynamic_values(self) -> None:
        self.assertEqual(
            translate("es", "{student_name} added to the roster.", student_name="Ana"),
            "Ana se agregó a la lista.",
        )
        self.assertEqual(translate("es", "NS Attendance"), "Asistencia NS")
        self.assertEqual(translate("en", "NS Attendance"), "NS Attendance")


if __name__ == "__main__":
    unittest.main()
