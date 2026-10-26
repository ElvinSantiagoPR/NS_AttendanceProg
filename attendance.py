import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Literal


AttendanceStatus = Literal["Present", "Absent"]
CSV_HEADERS = ("Date", "StudentName", "Status")
VALID_STATUSES = ("Present", "Absent")


@dataclass(frozen=True, slots=True)
class AttendanceRecord:
    """One student's status on one calendar date."""

    date: date
    student_name: str
    status: AttendanceStatus


class AttendanceRepository:
    """Read and write validated attendance rows in the CSV file.

    This repository owns the ``Date,StudentName,Status`` format and enforces
    valid dates, non-empty names, and the two supported status values before
    data is returned to the UI.
    """

    def __init__(self, csv_path: Path) -> None:
        self.csv_path = csv_path

    def load_records(self) -> list[AttendanceRecord]:
        """Return every CSV row as a typed record, creating an empty CSV first.

        The explicit header and row validation prevents malformed files from
        silently producing incorrect attendance on screen.
        """
        self._ensure_file()

        records: list[AttendanceRecord] = []
        with self.csv_path.open("r", encoding="utf-8", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            if tuple(reader.fieldnames or ()) != CSV_HEADERS:
                raise ValueError(
                    "The attendance CSV must have the columns "
                    "Date,StudentName,Status."
                )

            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ValueError(f"Unexpected extra data on CSV row {row_number}.")

                student_name = (row.get("StudentName") or "").strip()
                status = row.get("Status")
                date_text = row.get("Date") or ""
                if not student_name:
                    raise ValueError(f"Student name is missing on CSV row {row_number}.")
                if status == "Present":
                    validated_status: AttendanceStatus = "Present"
                elif status == "Absent":
                    validated_status = "Absent"
                else:
                    raise ValueError(f"Invalid attendance status on CSV row {row_number}.")

                try:
                    record_date = date.fromisoformat(date_text)
                except ValueError as error:
                    raise ValueError(
                        f"Invalid date on CSV row {row_number}: {date_text!r}."
                    ) from error

                records.append(
                    AttendanceRecord(record_date, student_name, validated_status)
                )
        return records

    def mark_attendance(
        self,
        student_name: str,
        status: AttendanceStatus,
        attendance_date: date | None = None,
    ) -> AttendanceRecord:
        """Save one status, replacing that student's entry for the same day.

        Student matching ignores capitalization so one person cannot receive
        duplicate rows for a date just because their name was entered with
        different letter casing. If no date is supplied, today's date is used.
        """
        normalized_name = student_name.strip()
        if not normalized_name:
            raise ValueError("Student name cannot be empty.")
        if status not in VALID_STATUSES:
            raise ValueError(f"Attendance status must be Present or Absent: {status!r}.")

        record = AttendanceRecord(
            attendance_date or date.today(),
            normalized_name,
            status,
        )
        records = self.load_records()

        for index, existing in enumerate(records):
            same_student = existing.student_name.casefold() == normalized_name.casefold()
            if existing.date == record.date and same_student:
                records[index] = record
                break
        else:
            records.append(record)

        self._save_records(records)
        return record

    def save_attendance(self, new_records: list[AttendanceRecord]) -> None:
        """Merge a complete screen's statuses into the existing attendance.

        Incoming rows are validated first, including duplicate date/name keys.
        The merge updates matching rows and appends new ones without deleting
        rows for other dates, which allows this same method to save today's
        roster or edits to one historical date.
        """
        validated_records: list[AttendanceRecord] = []
        new_keys: set[tuple[date, str]] = set()
        for record in new_records:
            student_name = record.student_name.strip()
            if not student_name:
                raise ValueError("Student name cannot be empty.")
            if record.status not in VALID_STATUSES:
                raise ValueError(
                    f"Attendance status must be Present or Absent: {record.status!r}."
                )

            key = (record.date, student_name.casefold())
            if key in new_keys:
                raise ValueError(
                    f"Duplicate attendance entry for {student_name!r} on "
                    f"{record.date.isoformat()}."
                )
            new_keys.add(key)
            validated_records.append(
                AttendanceRecord(record.date, student_name, record.status)
            )

        records = self.load_records()
        record_indexes = {
            (record.date, record.student_name.casefold()): index
            for index, record in enumerate(records)
        }
        for record in validated_records:
            key = (record.date, record.student_name.casefold())
            existing_index = record_indexes.get(key)
            if existing_index is None:
                record_indexes[key] = len(records)
                records.append(record)
            else:
                records[existing_index] = record

        self._save_records(records)

    def rename_student_history(self, old_name: str, new_name: str) -> None:
        """Replace a student's name in every matching historical row."""
        normalized_old_name = old_name.strip()
        normalized_new_name = new_name.strip()
        if not normalized_old_name or not normalized_new_name:
            raise ValueError("Student name cannot be empty.")

        # Match without case sensitivity because earlier attendance entries
        # might use a capitalization that differs from the current roster.
        records = self.load_records()
        updated_records = [
            AttendanceRecord(record.date, normalized_new_name, record.status)
            if record.student_name.casefold() == normalized_old_name.casefold()
            else record
            for record in records
        ]
        if updated_records != records:
            self._save_records(updated_records)

    def _ensure_file(self) -> None:
        """Create parent folders and a header-only attendance file if needed."""
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.csv_path.exists() or self.csv_path.stat().st_size == 0:
            with self.csv_path.open("w", encoding="utf-8", newline="") as csv_file:
                csv.writer(csv_file).writerow(CSV_HEADERS)

    def _save_records(self, records: list[AttendanceRecord]) -> None:
        """Rewrite the CSV with its header and the repository's full record set."""
        with self.csv_path.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(CSV_HEADERS)
            for record in records:
                writer.writerow(
                    (record.date.isoformat(), record.student_name, record.status)
                )


class StudentRepository:
    """Manage the unique student roster stored in its own CSV file.

    Roster identity is based on trimmed, case-insensitive names. The original
    capitalization chosen by the user is preserved for display and export.
    """

    def __init__(self, csv_path: Path) -> None:
        self.csv_path = csv_path

    def load_students(self) -> list[str]:
        """Load and validate the roster, creating the CSV header when needed."""
        self._ensure_file()

        students: list[str] = []
        with self.csv_path.open("r", encoding="utf-8", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            if tuple(reader.fieldnames or ()) != ("StudentName",):
                raise ValueError("The student CSV must have the column StudentName.")

            for row_number, row in enumerate(reader, start=2):
                if None in row:
                    raise ValueError(f"Unexpected extra data on CSV row {row_number}.")

                student_name = (row.get("StudentName") or "").strip()
                if not student_name:
                    raise ValueError(f"Student name is missing on CSV row {row_number}.")
                students.append(student_name)
        return students

    def add_student(self, student_name: str) -> bool:
        """Add a new name; return False without changing data for a duplicate."""
        normalized_name = student_name.strip()
        if not normalized_name:
            raise ValueError("Student name cannot be empty.")

        # Normalize only for comparison. Keeping normalized_name for storage
        # preserves the user's intended capitalization in the visible roster.
        students = self.load_students()
        if any(name.casefold() == normalized_name.casefold() for name in students):
            return False

        students.append(normalized_name)
        with self.csv_path.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(("StudentName",))
            writer.writerows((name,) for name in students)
        return True

    def rename_student(self, old_name: str, new_name: str) -> bool:
        """Rename a roster member; return False if the target name is taken."""
        normalized_old_name = old_name.strip()
        normalized_new_name = new_name.strip()
        if not normalized_old_name or not normalized_new_name:
            raise ValueError("Student name cannot be empty.")

        students = self.load_students()
        old_index = next(
            (
                index
                for index, name in enumerate(students)
                if name.casefold() == normalized_old_name.casefold()
            ),
            None,
        )
        if old_index is None:
            raise ValueError(f"Student {normalized_old_name!r} is not on the roster.")

        duplicate_exists = any(
            index != old_index and name.casefold() == normalized_new_name.casefold()
            for index, name in enumerate(students)
        )
        if duplicate_exists:
            return False

        students[old_index] = normalized_new_name
        with self.csv_path.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(("StudentName",))
            writer.writerows((name,) for name in students)
        return True

    def _ensure_file(self) -> None:
        """Create parent folders and a header-only roster file if needed."""
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.csv_path.exists() or self.csv_path.stat().st_size == 0:
            with self.csv_path.open("w", encoding="utf-8", newline="") as csv_file:
                csv.writer(csv_file).writerow(("StudentName",))
