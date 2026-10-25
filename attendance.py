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
    date: date
    student_name: str
    status: AttendanceStatus


class AttendanceRepository:
    def __init__(self, csv_path: Path) -> None:
        self.csv_path = csv_path

    def load_records(self) -> list[AttendanceRecord]:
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

    def _ensure_file(self) -> None:
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.csv_path.exists() or self.csv_path.stat().st_size == 0:
            with self.csv_path.open("w", encoding="utf-8", newline="") as csv_file:
                csv.writer(csv_file).writerow(CSV_HEADERS)

    def _save_records(self, records: list[AttendanceRecord]) -> None:
        with self.csv_path.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(CSV_HEADERS)
            for record in records:
                writer.writerow(
                    (record.date.isoformat(), record.student_name, record.status)
                )
