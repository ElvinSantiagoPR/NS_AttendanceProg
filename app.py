import csv
from datetime import date
import tkinter.messagebox as messagebox

import customtkinter as ctk

from attendance import AttendanceRecord, AttendanceRepository, AttendanceStatus


class AttendanceApp(ctk.CTk):
    def __init__(self, repository: AttendanceRepository) -> None:
        super().__init__()
        self.repository = repository
        self.title("NS Attendance")
        self.geometry("700x560")
        self.minsize(560, 440)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(2, weight=1)

        self._build_input_section()
        self._build_records_section()
        self._build_status_section()
        self._refresh_records()

    def _build_input_section(self) -> None:
        input_frame = ctk.CTkFrame(self, corner_radius=12)
        input_frame.grid(row=0, column=0, padx=24, pady=(24, 12), sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            input_frame,
            text="Mark student attendance",
            font=ctk.CTkFont(size=20, weight="bold"),
        ).grid(row=0, column=0, columnspan=2, padx=18, pady=(16, 4), sticky="w")
        ctk.CTkLabel(
            input_frame,
            text=f"Attendance date: {date.today().isoformat()}",
            text_color=("gray40", "gray70"),
        ).grid(row=1, column=0, columnspan=2, padx=18, pady=(0, 12), sticky="w")

        self.name_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Enter student name",
            height=38,
        )
        self.name_entry.grid(
            row=2, column=0, columnspan=2, padx=18, pady=(0, 12), sticky="ew"
        )

        ctk.CTkButton(
            input_frame,
            text="Present",
            command=lambda: self._mark_attendance("Present"),
            height=38,
        ).grid(row=3, column=0, padx=(18, 6), pady=(0, 18), sticky="ew")
        ctk.CTkButton(
            input_frame,
            text="Absent",
            command=lambda: self._mark_attendance("Absent"),
            height=38,
            fg_color=("gray55", "gray35"),
            hover_color=("gray45", "gray25"),
        ).grid(row=3, column=1, padx=(6, 18), pady=(0, 18), sticky="ew")
        input_frame.grid_columnconfigure((0, 1), weight=1)

    def _build_records_section(self) -> None:
        records_frame = ctk.CTkFrame(self, corner_radius=12)
        records_frame.grid(row=2, column=0, padx=24, pady=12, sticky="nsew")
        records_frame.grid_columnconfigure(0, weight=1)
        records_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(
            records_frame,
            text="Attendance records",
            font=ctk.CTkFont(size=18, weight="bold"),
        ).grid(row=0, column=0, padx=18, pady=(16, 10), sticky="w")

        self.record_list = ctk.CTkScrollableFrame(
            records_frame,
            fg_color="transparent",
            label_text="",
        )
        self.record_list.grid(row=1, column=0, padx=12, pady=(0, 12), sticky="nsew")
        self.record_list.grid_columnconfigure(1, weight=1)
        for column, heading in enumerate(("Date", "Student", "Status")):
            ctk.CTkLabel(
                self.record_list,
                text=heading,
                font=ctk.CTkFont(weight="bold"),
                anchor="w",
            ).grid(row=0, column=column, padx=8, pady=(4, 8), sticky="ew")

    def _build_status_section(self) -> None:
        self.status_label = ctk.CTkLabel(self, text="", anchor="w")
        self.status_label.grid(row=3, column=0, padx=28, pady=(0, 14), sticky="ew")

    def _mark_attendance(self, status: AttendanceStatus) -> None:
        student_name = self.name_entry.get().strip()
        if not student_name:
            messagebox.showwarning(
                "Student name required",
                "Enter a student name before marking attendance.",
                parent=self,
            )
            self.name_entry.focus_set()
            return

        try:
            record = self.repository.mark_attendance(student_name, status)
            self._refresh_records()
        except (OSError, csv.Error, ValueError) as error:
            messagebox.showerror("Unable to save attendance", str(error), parent=self)
            self.status_label.configure(text="Attendance was not saved.")
            return

        self.name_entry.delete(0, "end")
        self.name_entry.focus_set()
        self.status_label.configure(
            text=f"{record.student_name} marked {record.status} for {record.date.isoformat()}."
        )

    def _refresh_records(self) -> None:
        try:
            records = self.repository.load_records()
        except (OSError, csv.Error, ValueError) as error:
            self.status_label.configure(text=f"Unable to load attendance records: {error}")
            return

        for widget in self.record_list.winfo_children():
            if int(widget.grid_info().get("row", 0)) > 0:
                widget.destroy()

        ordered_records = sorted(
            records,
            key=lambda record: (record.date, record.student_name.casefold()),
            reverse=True,
        )
        if not ordered_records:
            ctk.CTkLabel(
                self.record_list,
                text="No attendance records yet.",
                text_color=("gray40", "gray70"),
            ).grid(row=1, column=0, columnspan=3, padx=8, pady=12, sticky="w")
            return

        for row_number, record in enumerate(ordered_records, start=1):
            self._add_record_row(row_number, record)

    def _add_record_row(self, row_number: int, record: AttendanceRecord) -> None:
        values = (record.date.isoformat(), record.student_name, record.status)
        for column, value in enumerate(values):
            ctk.CTkLabel(
                self.record_list,
                text=value,
                anchor="w",
            ).grid(row=row_number, column=column, padx=8, pady=5, sticky="ew")
