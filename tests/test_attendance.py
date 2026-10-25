import csv
from datetime import date
from pathlib import Path
import tempfile
import unittest

from attendance import AttendanceRepository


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


if __name__ == "__main__":
    unittest.main()
