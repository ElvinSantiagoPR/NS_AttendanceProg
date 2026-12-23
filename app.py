import calendar
import csv
from datetime import date
import tkinter.messagebox as messagebox

import customtkinter as ctk

from attendance import (
    AttendanceRecord,
    AttendanceRepository,
    AttendanceStatus,
    PaymentRecord,
    PaymentRepository,
    PaymentStatus,
    StudentRepository,
)
from localization import (
    LANGUAGE_LABELS,
    LANGUAGE_NAMES,
    LanguagePreferenceRepository,
    translate,
)


class AttendanceApp(ctk.CTk):
    """Main window for student management, daily attendance, and record editing.

    The window keeps one active page at a time. Attendance changes are held in
    ``attendance_statuses`` while the user works, then written through the
    repository only when they choose a save button.
    """

    def __init__(
        self,
        attendance_repository: AttendanceRepository,
        student_repository: StudentRepository,
        language_repository: LanguagePreferenceRepository,
        payment_repository: PaymentRepository,
    ) -> None:
        super().__init__()
        # Repositories are injected rather than constructed here so screen
        # code does not need to know where CSV files live or how they are read.
        self.attendance_repository = attendance_repository
        self.student_repository = student_repository
        self.language_repository = language_repository
        self.payment_repository = payment_repository
        try:
            self.language = self.language_repository.load_language()
        except (OSError, csv.Error, ValueError) as error:
            self.language = "en"
            messagebox.showerror(
                self._t("Language settings error"),
                self._t("Unable to load saved language settings: {error}", error=error),
                parent=self,
            )
        self.title(self._t("NS Attendance"))
        self.geometry("760x640")
        self.minsize(600, 520)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._show_menu()

    def _t(self, text: str, **values: object) -> str:
        """Translate a display string using the currently selected language."""
        return translate(self.language, text, **values)

    def _start_page(self, title: str) -> ctk.CTkFrame:
        """Replace the current screen's frame and return a fresh page frame.

        Destroying the previous frame also removes its child widgets and
        callbacks, avoiding extra windows and stale controls as users navigate.
        """
        if hasattr(self, "page"):
            self.page.destroy()

        self.page = ctk.CTkFrame(self, fg_color="transparent")
        self.page.grid(row=0, column=0, padx=24, pady=24, sticky="nsew")
        self.page.grid_columnconfigure(0, weight=1)
        self.page.grid_columnconfigure(1, weight=0)
        self.page.grid_rowconfigure(99, weight=1)
        # Split the header into equal side columns around the title. The
        # language selector stays on the right, while the title is centered
        # against the full page width rather than the remaining space.
        header = ctk.CTkFrame(self.page, fg_color="transparent")
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_columnconfigure((0, 1, 2), weight=1)
        ctk.CTkLabel(
            header,
            text=title,
            font=ctk.CTkFont(size=24, weight="bold"),
            anchor="center",
        ).grid(row=0, column=1, pady=(0, 18), sticky="ew")
        language_menu = ctk.CTkOptionMenu(
            self.page,
            values=list(LANGUAGE_LABELS),
            command=self._change_language,
            width=130,
        )
        self.language_menu = language_menu
        language_menu.set(LANGUAGE_NAMES[self.language])
        language_menu.grid(
            row=99,
            column=0,
            columnspan=2,
            padx=(12, 0),
            pady=(14, 0),
            sticky="se",
        )
        return self.page

    def _change_language(self, language_name: str) -> None:
        """Save a language choice and redraw the active screen without losing edits."""
        selected_language = LANGUAGE_LABELS[language_name]
        if selected_language == self.language:
            return

        try:
            self.language_repository.save_language(selected_language)
        except (OSError, csv.Error, ValueError) as error:
            messagebox.showerror(
                self._t("Language settings error"),
                self._t("Unable to save language settings: {error}", error=error),
                parent=self,
            )
            self.language_menu.set(LANGUAGE_NAMES[self.language])
            return

        screen = self.current_screen
        state: dict[str, object] = {}
        if screen == "add_student":
            state["student_entry"] = self.student_entry.get()
        elif screen == "take_attendance":
            state["statuses"] = self.attendance_statuses.copy()
            state["saved_statuses"] = self.daily_saved_statuses.copy()
        elif screen == "view_records":
            state["date"] = self._selected_record_date(
                self.record_month_menu,
                self.record_day_menu,
                self.record_year_menu,
            )
            state["loaded_date"] = self.attendance_date
            state["statuses"] = self.attendance_statuses.copy()
            state["saved_statuses"] = self.record_saved_statuses.copy()
            state["payment_statuses"] = self.record_payment_statuses.copy()
            state["saved_payment_statuses"] = self.record_saved_payment_statuses.copy()
            state["selected_student"] = self.record_selected_student
        elif screen == "payments":
            state["month"] = self.payment_month_entry.get()
            state["statuses"] = self.payment_statuses.copy()
            state["saved_statuses"] = self.payment_saved_statuses.copy()

        self.language = selected_language
        self.title(self._t("NS Attendance"))
        self._language_restore_state = state
        screen_renderers = {
            "menu": self._show_menu,
            "add_student": self._show_add_student,
            "take_attendance": self._show_take_attendance,
            "view_records": self._show_view_edit_records,
            "payments": self._show_monthly_payments,
        }
        screen_renderers[screen]()
        self._language_restore_state = {}

    def _show_menu(self) -> None:
        """Display the entry point for each of the app's main workflows."""
        self.current_screen = "menu"
        page = self._start_page(self._t("NS Attendance"))
        page.grid_rowconfigure(1, weight=1)
        ctk.CTkLabel(
            page,
            text=self._t("What would you like to do?"),
            font=ctk.CTkFont(size=18),
        ).grid(row=1, column=0, pady=(40, 18), sticky="s")
        actions = ctk.CTkFrame(page, fg_color="transparent")
        actions.grid(row=2, column=0, pady=(0, 80), sticky="n")
        ctk.CTkButton(
            actions,
            text=self._t("Add a Student"),
            command=self._show_add_student,
            height=48,
            width=260,
        ).grid(row=0, column=0, padx=12, pady=8)
        ctk.CTkButton(
            actions,
            text=self._t("Take Attendance"),
            command=self._show_take_attendance,
            height=48,
            width=260,
        ).grid(row=1, column=0, padx=12, pady=8)
        ctk.CTkButton(
            actions,
            text=self._t("View/Edit Records"),
            command=self._show_view_edit_records,
            height=48,
            width=260,
        ).grid(row=2, column=0, padx=12, pady=8)
        ctk.CTkButton(
            actions,
            text=self._t("Monthly Payments"),
            command=self._show_monthly_payments,
            height=48,
            width=260,
        ).grid(row=3, column=0, padx=12, pady=8)

    def _add_back_button(self, page: ctk.CTkFrame, row: int = 4) -> None:
        """Place the standard navigation button on a screen."""
        ctk.CTkButton(
            page,
            text=self._t("Back to main menu"),
            command=self._show_menu,
            width=220,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray25"),
        ).grid(row=row, column=0, padx=4, pady=(10, 0))

    def _show_add_student(self) -> None:
        """Build the roster screen for adding students and correcting names."""
        self.current_screen = "add_student"
        page = self._start_page(self._t("Add a Student"))
        page.grid_rowconfigure(2, weight=1)
        student_controls = ctk.CTkFrame(page, fg_color="transparent")
        student_controls.grid(row=1, column=0, columnspan=2, pady=(0, 10))
        entry = ctk.CTkEntry(
            student_controls,
            placeholder_text=self._t("Enter student name"),
            height=40,
        )
        self.student_entry = entry
        entry.configure(width=320)
        entry.grid(row=0, column=0, padx=(0, 8), sticky="ew")
        student_controls.grid_columnconfigure(0, weight=1)
        status_label = ctk.CTkLabel(page, text="", anchor="w")
        self.student_status_label = status_label
        status_label.grid(row=3, column=0, columnspan=2, pady=(8, 0), sticky="ew")

        students_frame = ctk.CTkScrollableFrame(
            page,
            label_text=self._t("Students"),
        )
        students_frame.grid(row=2, column=0, columnspan=2, sticky="nsew")

        def refresh_students() -> None:
            """Re-read the roster and redraw it after a successful change.

            Clearing and rebuilding these rows keeps the visible list in sync
            with the CSV instead of trying to patch one widget at a time.
            """
            for widget in students_frame.winfo_children():
                widget.destroy()
            try:
                students = self.student_repository.load_students()
            except (OSError, csv.Error, ValueError) as error:
                status_label.configure(
                    text=self._t("Unable to load students: {error}", error=error)
                )
                return

            if not students:
                ctk.CTkLabel(
                    students_frame,
                    text=self._t("No students added yet."),
                    text_color=("gray40", "gray70"),
                ).grid(row=0, column=0, padx=8, pady=8, sticky="w")
                return

            for row_number, student in enumerate(students):
                student_row = ctk.CTkFrame(students_frame, fg_color="transparent")
                student_row.grid(row=row_number, column=0, padx=8, pady=4, sticky="ew")
                student_row.grid_columnconfigure((0, 1), weight=1)
                ctk.CTkLabel(
                    student_row,
                    text=student,
                    anchor="w",
                ).grid(row=0, column=0, padx=(8, 12), pady=5, sticky="ew")
                current_month = date.today().strftime("%Y-%m")
                try:
                    payment_records = self.payment_repository.load_records()
                    payment_status = next(
                        (
                            record.status
                            for record in payment_records
                            if record.month == current_month
                            and record.student_name.casefold() == student.casefold()
                        ),
                        "Unpaid",
                    )
                except (OSError, csv.Error, ValueError):
                    payment_status = "Unpaid"
                ctk.CTkLabel(
                    student_row,
                    text=self._t(
                        "{month}: {status}",
                        month=current_month,
                        status=self._t(payment_status),
                    ),
                    text_color=(
                        ("#276749", "#22543d")
                        if payment_status == "Paid"
                        else ("#9b2c2c", "#742a2a")
                    ),
                    width=180,
                    anchor="e",
                ).grid(row=0, column=1, padx=(8, 12), pady=5, sticky="e")
                ctk.CTkButton(
                    student_row,
                    text=self._t("Edit"),
                    width=72,
                    command=lambda name=student: edit_student(name),
                ).grid(row=0, column=2, padx=6, pady=4)

        def add_student() -> None:
            """Validate the entry, persist a new roster name, and report result."""
            student_name = entry.get().strip()
            if not student_name:
                messagebox.showwarning(
                    self._t("Student name required"),
                    self._t("Enter a student name before adding the student."),
                    parent=self,
                )
                entry.focus_set()
                return

            try:
                added = self.student_repository.add_student(student_name)
                refresh_students()
            except (OSError, csv.Error, ValueError) as error:
                messagebox.showerror(
                    self._t("Unable to add student"), str(error), parent=self
                )
                status_label.configure(text=self._t("The student was not added."))
                return

            if added:
                entry.delete(0, "end")
                status_label.configure(
                    text=self._t(
                        "{student_name} added to the roster.",
                        student_name=student_name,
                    )
                )
            else:
                status_label.configure(
                    text=self._t(
                        "{student_name} is already on the roster; no changes made.",
                        student_name=student_name,
                    )
                )

        def edit_student(old_name: str) -> None:
            """Rename a roster entry and also update its attendance history.

            The roster repository rejects duplicate names. Once the roster
            rename succeeds, the attendance repository updates the historical
            rows so reports continue to use the student's new display name.
            """
            new_name = self._prompt_student_name(old_name)
            if new_name is None:
                return
            new_name = new_name.strip()
            if not new_name:
                messagebox.showwarning(
                    self._t("Student name required"),
                    self._t("Student name cannot be empty."),
                    parent=self,
                )
                return

            try:
                renamed = self.student_repository.rename_student(old_name, new_name)
                if not renamed:
                    status_label.configure(
                        text=self._t(
                            "{student_name} is already on the roster; no changes made.",
                            student_name=new_name,
                        )
                    )
                    return
                # Keep historical rows linked to the renamed roster entry.
                self.attendance_repository.rename_student_history(old_name, new_name)
                self.payment_repository.rename_student_history(old_name, new_name)
                refresh_students()
            except (OSError, csv.Error, ValueError) as error:
                messagebox.showerror(
                    self._t("Unable to edit student"), str(error), parent=self
                )
                status_label.configure(
                    text=self._t(
                        "Unable to finish renaming the student and attendance history."
                    )
                )
                return

            status_label.configure(
                text=self._t(
                    "Renamed {old_name} to {new_name}; attendance history updated.",
                    old_name=old_name,
                    new_name=new_name,
                )
            )

        ctk.CTkButton(
            student_controls,
            text=self._t("Add Student"),
            command=add_student,
            height=40,
            width=160,
        ).grid(row=0, column=1)
        self._add_back_button(page)
        page.grid_columnconfigure(1, weight=0)
        refresh_students()
        restore_state = getattr(self, "_language_restore_state", {})
        if restore_state:
            entry.insert(0, str(restore_state.get("student_entry", "")))

    def _prompt_student_name(self, old_name: str) -> str | None:
        """Show a translated modal editor and return the new name, if submitted."""
        dialog = ctk.CTkToplevel(self)
        dialog.title(self._t("Edit Student"))
        dialog.geometry("400x190")
        dialog.resizable(False, False)
        dialog.transient(self)
        dialog.grab_set()
        dialog.grid_columnconfigure((0, 1), weight=1)

        ctk.CTkLabel(
            dialog,
            text=self._t("Enter a new name for {old_name}:", old_name=old_name),
            wraplength=360,
        ).grid(row=0, column=0, columnspan=2, padx=20, pady=(22, 12), sticky="w")
        name_entry = ctk.CTkEntry(dialog, height=38)
        name_entry.insert(0, old_name)
        name_entry.grid(row=1, column=0, columnspan=2, padx=20, pady=8, sticky="ew")

        result: dict[str, str | None] = {"name": None}

        def submit() -> None:
            result["name"] = name_entry.get()
            dialog.destroy()

        ctk.CTkButton(
            dialog,
            text=self._t("Save"),
            command=submit,
        ).grid(row=2, column=0, padx=(20, 6), pady=(8, 18), sticky="ew")
        ctk.CTkButton(
            dialog,
            text=self._t("Cancel"),
            command=dialog.destroy,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray25"),
        ).grid(row=2, column=1, padx=(6, 20), pady=(8, 18), sticky="ew")
        name_entry.focus_set()
        self.wait_window(dialog)
        return result["name"]

    def _show_monthly_payments(self) -> None:
        """Show and edit one month's payment status for every roster student."""
        self.current_screen = "payments"
        page = self._start_page(self._t("Monthly Payments"))
        page.grid_rowconfigure(3, weight=1)

        controls = ctk.CTkFrame(page, fg_color="transparent")
        controls.grid(row=1, column=0, pady=(0, 10), sticky="ew")
        controls.grid_columnconfigure(0, weight=1)
        month_entry = ctk.CTkEntry(
            controls,
            placeholder_text="YYYY-MM",
            height=40,
            width=180,
        )
        month_entry.grid(row=0, column=0, padx=(0, 8), sticky="w")
        self.payment_month_entry = month_entry

        restore_state = getattr(self, "_language_restore_state", {})
        initial_month = str(restore_state.get("month", date.today().strftime("%Y-%m")))
        month_entry.insert(0, initial_month)
        load_button = ctk.CTkButton(
            controls,
            text=self._t("Load Month"),
            width=140,
            height=40,
        )
        load_button.grid(row=0, column=1)

        status_label = ctk.CTkLabel(page, text="", anchor="w")
        self.payment_status_label = status_label
        status_label.grid(row=4, column=0, pady=(8, 0), sticky="ew")

        payment_list = ctk.CTkScrollableFrame(
            page,
            label_text=self._t("Payment status"),
        )
        payment_list.grid(row=3, column=0, sticky="nsew")
        for column in range(3):
            payment_list.grid_columnconfigure(column, weight=1)
        self.payment_cards: dict[str, ctk.CTkButton] = {}

        try:
            students = self.student_repository.load_students()
        except (OSError, csv.Error, ValueError) as error:
            students = []
            status_label.configure(
                text=self._t("Unable to load students: {error}", error=error)
            )

        try:
            payment_records = self.payment_repository.load_records()
            payment_load_error = ""
        except (OSError, csv.Error, ValueError) as error:
            payment_records = []
            payment_load_error = str(error)
            status_label.configure(
                text=self._t("Unable to load payments: {error}", error=error)
            )

        def load_month() -> None:
            month = month_entry.get().strip()
            if not self.payment_repository._valid_month(month):
                messagebox.showwarning(
                    self._t("Invalid month"),
                    self._t("Enter a month as YYYY-MM."),
                    parent=self,
                )
                month_entry.focus_set()
                return

            try:
                records = self.payment_repository.load_records()
            except (OSError, csv.Error, ValueError) as error:
                status_label.configure(
                    text=self._t("Unable to load payments: {error}", error=error)
                )
                return

            statuses_by_name = {
                record.student_name.casefold(): record.status
                for record in records
                if record.month == month
            }
            self.payment_statuses = {
                student: statuses_by_name.get(student.casefold(), "Unpaid")
                for student in students
            }
            self.payment_saved_statuses = self.payment_statuses.copy()
            if isinstance(restore_state.get("statuses"), dict) and month == str(
                restore_state.get("month", "")
            ):
                self.payment_statuses.update(
                    {
                        student: status
                        for student, status in restore_state["statuses"].items()
                        if student in self.payment_statuses
                        and status in ("Paid", "Unpaid")
                    }
                )
            if isinstance(restore_state.get("saved_statuses"), dict) and month == str(
                restore_state.get("month", "")
            ):
                self.payment_saved_statuses = restore_state["saved_statuses"].copy()

            for widget in payment_list.winfo_children():
                widget.destroy()
            self.payment_cards = {}
            if not students:
                ctk.CTkLabel(
                    payment_list,
                    text=self._t("No students added yet."),
                ).grid(row=0, column=0, columnspan=3, padx=8, pady=12, sticky="w")
                return

            for index, student in enumerate(students):
                status = self.payment_statuses[student]
                is_paid = status == "Paid"
                card = ctk.CTkButton(
                    payment_list,
                    text=f"{student}\n\n{self._t(status).upper()}",
                    command=lambda name=student: toggle_payment(name),
                    height=116,
                    corner_radius=12,
                    font=ctk.CTkFont(size=15, weight="bold"),
                    fg_color=("#2f855a", "#276749") if is_paid else ("#c53030", "#9b2c2c"),
                    hover_color=("#276749", "#22543d") if is_paid else ("#9b2c2c", "#742a2a"),
                )
                card.grid(
                    row=index // 3,
                    column=index % 3,
                    padx=8,
                    pady=8,
                    sticky="ew",
                )
                self.payment_cards[student] = card

            if self.payment_statuses != self.payment_saved_statuses:
                status_label.configure(
                    text=self._t("Unsaved payment changes. Select Save Payments to keep them.")
                )
            else:
                status_label.configure(
                    text=self._t("Loaded payment status for {month}.", month=month)
                )

        def toggle_payment(student_name: str) -> None:
            status = "Unpaid" if self.payment_statuses[student_name] == "Paid" else "Paid"
            self.payment_statuses[student_name] = status
            is_paid = status == "Paid"
            self.payment_cards[student_name].configure(
                text=f"{student_name}\n\n{self._t(status).upper()}",
                fg_color=("#2f855a", "#276749") if is_paid else ("#c53030", "#9b2c2c"),
                hover_color=("#276749", "#22543d") if is_paid else ("#9b2c2c", "#742a2a"),
            )
            status_label.configure(
                text=self._t("Unsaved payment changes. Select Save Payments to keep them.")
            )

        def save_payments() -> None:
            month = month_entry.get().strip()
            if not self.payment_repository._valid_month(month):
                messagebox.showwarning(
                    self._t("Invalid month"),
                    self._t("Enter a month as YYYY-MM."),
                    parent=self,
                )
                return
            records = [
                PaymentRecord(month, student_name, status)
                for student_name, status in self.payment_statuses.items()
            ]
            try:
                self.payment_repository.save_month(month, records)
            except (OSError, csv.Error, ValueError) as error:
                messagebox.showerror(
                    self._t("Unable to save payments"),
                    str(error),
                    parent=self,
                )
                return
            self.payment_saved_statuses = self.payment_statuses.copy()
            status_label.configure(
                text=self._t("Saved payment status for {month}.", month=month)
            )

        load_button.configure(command=load_month)
        ctk.CTkButton(
            page,
            text=self._t("Save Payments"),
            command=save_payments,
            height=42,
            width=260,
            state=("disabled" if payment_load_error or not students else "normal"),
        ).grid(row=6, column=0, pady=(10, 0))
        self._add_back_button(page, row=5)
        load_month()

    def _show_take_attendance(self) -> None:
        """Create today's attendance cards using roster and saved-day data.

        Previously saved statuses for today are restored. Students without a
        row for today default to Absent, and clicking cards changes only the
        in-memory status map until the user presses the save button.
        """
        self.current_screen = "take_attendance"
        page = self._start_page(self._t("Take Attendance"))
        page.grid_rowconfigure(3, weight=1)
        self.editing_saved_records = False
        self.attendance_date = date.today()
        ctk.CTkLabel(
            page,
            text=self._t(
                "Attendance date: {date}", date=self.attendance_date.isoformat()
            ),
            text_color=("gray40", "gray70"),
        ).grid(row=1, column=0, pady=(0, 10), sticky="w")

        try:
            students = self.student_repository.load_students()
        except (OSError, csv.Error, ValueError) as error:
            students = []
            student_load_error = str(error)
        else:
            student_load_error = ""

        status_label = ctk.CTkLabel(page, text="", anchor="w")
        self.attendance_status_label = status_label
        status_label.grid(row=4, column=0, pady=(8, 0), sticky="ew")
        if student_load_error:
            status_label.configure(
                text=self._t(
                    "Unable to load students: {error}", error=student_load_error
                )
            )
        elif not students:
            status_label.configure(
                text=self._t("Add a student before taking attendance.")
            )

        try:
            existing_records = self.attendance_repository.load_records()
        except (OSError, csv.Error, ValueError) as error:
            existing_records = []
            attendance_load_error = str(error)
        else:
            attendance_load_error = ""

        if attendance_load_error:
            status_label.configure(
                text=self._t(
                    "Unable to load today's attendance: {error}",
                    error=attendance_load_error,
                )
            )

        # A case-insensitive lookup lets older CSV entries with different
        # capitalization still match the current roster. Defaults make every
        # roster student visible as Absent until explicitly toggled.
        todays_statuses = {
            record.student_name.casefold(): record.status
            for record in existing_records
            if record.date == self.attendance_date
        }
        self.attendance_statuses = {
            student: todays_statuses.get(student.casefold(), "Absent")
            for student in students
        }
        self.daily_saved_statuses = self.attendance_statuses.copy()
        restore_state = getattr(self, "_language_restore_state", {})
        if restore_state:
            saved_statuses = restore_state.get("statuses", {})
            if isinstance(saved_statuses, dict):
                self.attendance_statuses.update(
                    {
                        student: status
                        for student, status in saved_statuses.items()
                        if student in self.attendance_statuses
                        and status in ("Present", "Absent")
                    }
                )
            saved_status_snapshot = restore_state.get("saved_statuses", {})
            if isinstance(saved_status_snapshot, dict):
                self.daily_saved_statuses = saved_status_snapshot.copy()
        self.attendance_cards: dict[str, ctk.CTkButton] = {}

        self.attendance_list = ctk.CTkScrollableFrame(
            page,
            label_text=self._t("Click a card to toggle its status"),
        )
        self.attendance_list.grid(row=3, column=0, sticky="nsew")
        for column in range(3):
            self.attendance_list.grid_columnconfigure(column, weight=1)

        if students:
            for index, student in enumerate(students):
                self._add_attendance_card(index, student)
        elif not student_load_error:
            ctk.CTkLabel(
                self.attendance_list,
                text=self._t("No students added yet. Add students from the menu first."),
                text_color=("gray40", "gray70"),
            ).grid(row=0, column=0, columnspan=3, padx=8, pady=12, sticky="w")

        self.save_attendance_button = ctk.CTkButton(
            page,
            text=self._t("Save Today's Attendance"),
            command=lambda: self._save_attendance_day(status_label),
            height=42,
            width=260,
            state=(
                "disabled"
                if attendance_load_error or student_load_error or not students
                else "normal"
            ),
        )
        self.save_attendance_button.grid(row=6, column=0, pady=(10, 0))
        self._add_back_button(page, row=5)
        if restore_state and self.attendance_statuses != self.daily_saved_statuses:
            status_label.configure(
                text=self._t("Unsaved changes. Select Save Today's Attendance to keep them.")
            )

    def _show_view_edit_records(self) -> None:
        """Build the date-based editor for one student's saved records.

        The year dropdown is limited to years with records plus the current
        year. This keeps the selector practical while still making historical
        dates available. Attendance and payment edits share one save action.
        """
        self.current_screen = "view_records"
        restore_state = getattr(self, "_language_restore_state", {})
        selected_date = restore_state.get("date", date.today())
        if not isinstance(selected_date, date):
            selected_date = date.today()
        loaded_date = restore_state.get("loaded_date", selected_date)
        if not isinstance(loaded_date, date):
            loaded_date = selected_date
        page = self._start_page(self._t("View/Edit Attendance Records"))
        page.grid_rowconfigure(2, weight=1)
        self.editing_saved_records = True
        self.attendance_date = loaded_date
        self.attendance_statuses = {}
        self.record_saved_statuses = {}
        self.record_payment_statuses: dict[str, PaymentStatus] = {}
        self.record_saved_payment_statuses: dict[str, PaymentStatus] = {}
        self.record_selected_student: str | None = None
        self.attendance_cards = {}

        try:
            records = self.attendance_repository.load_records()
        except (OSError, csv.Error, ValueError) as error:
            # Keep the date selector usable even if stored data cannot be read;
            # report the error and let the user retry after correcting the CSV.
            available_years = [self.attendance_date.year]
            initial_load_error = str(error)
        else:
            available_years = sorted(
                {record.date.year for record in records}
                | {self.attendance_date.year}
            )
            initial_load_error = ""

        try:
            payment_years = {
                int(record.month[:4])
                for record in self.payment_repository.load_records()
            }
        except (OSError, csv.Error, ValueError) as error:
            initial_load_error = str(error)
        else:
            available_years = sorted(set(available_years) | payment_years)

        # Month/day/year are separate controls so a date can be selected
        # without typing. The month and year callbacks adjust valid day values.
        date_controls = ctk.CTkFrame(page, fg_color="transparent")
        date_controls.grid(row=1, column=0, pady=(0, 10))
        for column in range(4):
            date_controls.grid_columnconfigure(column, weight=1)

        month_values = tuple(
            self._t(calendar.month_name[month]) for month in range(1, 13)
        )
        month_menu = ctk.CTkOptionMenu(
            date_controls,
            values=month_values,
            # The callback receives the newly selected month; read the current
            # year from its dropdown before recalculating valid day choices.
            command=lambda month_name: self._update_day_menu(
                month_name, year_menu.get(), day_menu
            ),
        )
        month_menu.set(month_values[selected_date.month - 1])
        month_menu.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        day_menu = ctk.CTkOptionMenu(date_controls, values=["1"])
        day_menu.set(str(selected_date.day))
        day_menu.grid(row=0, column=1, padx=6, sticky="ew")

        year_menu = ctk.CTkOptionMenu(
            date_controls,
            values=[str(year) for year in available_years],
            # A different year may change February's length in leap years.
            command=lambda year: self._update_day_menu(
                month_menu.get(), year, day_menu
            ),
        )
        year_menu.set(str(selected_date.year))
        year_menu.grid(row=0, column=2, padx=6, sticky="ew")
        self._update_day_menu(month_menu.get(), year_menu.get(), day_menu)
        self.record_month_menu = month_menu
        self.record_day_menu = day_menu
        self.record_year_menu = year_menu

        self.record_cards_frame = ctk.CTkScrollableFrame(
            page,
            label_text=self._t("Students"),
        )
        self.record_cards_frame.grid(row=2, column=0, sticky="nsew")
        for column in range(3):
            self.record_cards_frame.grid_columnconfigure(column, weight=1)

        editor_frame = ctk.CTkFrame(page, fg_color="transparent")
        editor_frame.grid(row=3, column=0, pady=(8, 0), sticky="ew")
        editor_frame.grid_columnconfigure((0, 1), weight=1)
        self.record_editor_label = ctk.CTkLabel(
            editor_frame, text=self._t("Select a student to edit."), anchor="w"
        )
        self.record_editor_label.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.record_attendance_button = ctk.CTkButton(
            editor_frame, text=self._t("Attendance"), state="disabled",
            command=self._toggle_record_attendance,
        )
        self.record_attendance_button.grid(row=1, column=0, padx=(0, 5), pady=4, sticky="ew")
        self.record_payment_button = ctk.CTkButton(
            editor_frame, text=self._t("Payment"), state="disabled",
            command=self._toggle_record_payment,
        )
        self.record_payment_button.grid(row=1, column=1, padx=(5, 0), pady=4, sticky="ew")

        status_label = ctk.CTkLabel(page, text="", anchor="w")
        status_label.grid(row=4, column=0, pady=(8, 0), sticky="ew")
        self.attendance_status_label = status_label
        if initial_load_error:
            status_label.configure(
                text=self._t(
                    "Unable to load attendance records: {error}",
                    error=initial_load_error,
                )
            )

        self.record_save_button = ctk.CTkButton(
            page,
            text=self._t("Save Edits"),
            command=lambda: self._save_record_edits(status_label),
            height=42,
            state="disabled",
        )
        ctk.CTkButton(
            page,
            text=self._t("Back to main menu"),
            command=self._leave_record_editor,
            width=220,
            fg_color=("gray70", "gray30"),
            hover_color=("gray60", "gray25"),
        ).grid(row=5, column=0, padx=4, pady=(10, 0))
        self.record_save_button.configure(width=260)
        self.record_save_button.grid(row=6, column=0, pady=(10, 0))

        ctk.CTkButton(
            date_controls,
            text=self._t("Load Date"),
            command=lambda: self._load_records_for_date(
                self._selected_record_date(month_menu, day_menu, year_menu),
                status_label,
            ),
            height=40,
        ).grid(row=0, column=3, padx=(6, 0), sticky="ew")

        self._load_records_for_date(loaded_date, status_label)
        if restore_state:
            restored_statuses = restore_state.get("statuses", {})
            saved_statuses = restore_state.get("saved_statuses", {})
            if isinstance(restored_statuses, dict) and isinstance(saved_statuses, dict):
                self.attendance_statuses = restored_statuses.copy()
                self.record_saved_statuses = saved_statuses.copy()
            restored_payments = restore_state.get("payment_statuses", {})
            saved_payments = restore_state.get("saved_payment_statuses", {})
            if isinstance(restored_payments, dict) and isinstance(saved_payments, dict):
                self.record_payment_statuses = restored_payments.copy()
                self.record_saved_payment_statuses = saved_payments.copy()
            restored_student = restore_state.get("selected_student")
            if isinstance(restored_student, str) and restored_student in self.record_payment_statuses:
                self.record_selected_student = restored_student
                self._update_record_editor()
            if self._record_editor_dirty():
                status_label.configure(
                    text=self._t("Unsaved changes. Select Save Edits to keep them.")
                )

    def _update_day_menu(
        self,
        month_name: str,
        year_text: str,
        day_menu: ctk.CTkOptionMenu,
    ) -> None:
        """Refresh day options and retain the selected day when it is valid.

        For example, changing January 31 to February selects February 28 (or
        29 in a leap year) because day 31 is not valid in the new month.
        """
        month = tuple(
            self._t(calendar.month_name[index]) for index in range(1, 13)
        ).index(month_name) + 1
        year = int(year_text)
        day_count = calendar.monthrange(year, month)[1]
        day_values = [str(day) for day in range(1, day_count + 1)]
        selected_day = day_menu.get()
        day_menu.configure(values=day_values)
        if selected_day in day_values:
            day_menu.set(selected_day)
        else:
            day_menu.set(day_values[-1])

    def _selected_record_date(
        self,
        month_menu: ctk.CTkOptionMenu,
        day_menu: ctk.CTkOptionMenu,
        year_menu: ctk.CTkOptionMenu,
    ) -> date:
        """Convert the three dropdown selections into a validated date value."""
        month = tuple(
            self._t(calendar.month_name[index]) for index in range(1, 13)
        ).index(month_menu.get()) + 1
        return date(int(year_menu.get()), month, int(day_menu.get()))

    def _record_editor_dirty(self) -> bool:
        return (
            self.attendance_statuses != self.record_saved_statuses
            or self.record_payment_statuses != self.record_saved_payment_statuses
        )

    def _leave_record_editor(self) -> None:
        """Return to the menu, asking first if the current day has unsaved edits.

        Comparing the current status map with its saved snapshot catches
        changes even if the user toggles a card more than once.
        """
        if (
            self._record_editor_dirty()
            and not messagebox.askyesno(
                self._t("Discard unsaved changes?"),
                self._t("Attendance or payment changes have not been saved. Leave this screen?"),
                parent=self,
            )
        ):
            return
        self._show_menu()

    def _load_records_for_date(
        self,
        selected_date: date,
        status_label: ctk.CTkLabel,
    ) -> None:
        """Load saved attendance and the selected month's roster payments."""
        if (
            self._record_editor_dirty()
            and not messagebox.askyesno(
                self._t("Discard unsaved changes?"),
                self._t("Attendance or payment changes have not been saved. Load another date?"),
                parent=self,
            )
        ):
            return

        try:
            records = self.attendance_repository.load_records()
            students = self.student_repository.load_students()
            payments = self.payment_repository.load_records()
        except (OSError, csv.Error, ValueError) as error:
            messagebox.showerror(
                self._t("Unable to load records"), str(error), parent=self
            )
            status_label.configure(
                text=self._t("Records could not be loaded.")
            )
            return

        selected_records = [record for record in records if record.date == selected_date]
        month = selected_date.strftime("%Y-%m")
        selected_payments = [record for record in payments if record.month == month]
        names = {student.casefold(): student for student in students}
        for record in selected_records:
            names.setdefault(record.student_name.casefold(), record.student_name)
        for record in selected_payments:
            names.setdefault(record.student_name.casefold(), record.student_name)
        self.attendance_date = selected_date
        self.attendance_statuses = {
            names[record.student_name.casefold()]: record.status
            for record in selected_records
        }
        self.record_saved_statuses = self.attendance_statuses.copy()
        payments_by_name = {
            record.student_name.casefold(): record.status
            for record in selected_payments
        }
        self.record_payment_statuses = {
            name: payments_by_name.get(key, "Unpaid")
            for key, name in names.items()
        }
        self.record_saved_payment_statuses = self.record_payment_statuses.copy()
        self.record_selected_student = None

        for widget in self.record_cards_frame.winfo_children():
            widget.destroy()

        if not names:
            ctk.CTkLabel(
                self.record_cards_frame,
                text=self._t("No students added yet."),
            ).grid(row=0, column=0, columnspan=3, padx=8, pady=8, sticky="w")
        for index, student in enumerate(names.values()):
            row = ctk.CTkFrame(self.record_cards_frame, fg_color="transparent")
            row.grid(row=index, column=0, columnspan=3, padx=8, pady=4, sticky="ew")
            row.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(row, text=student, anchor="w").grid(
                row=0, column=0, padx=(8, 12), sticky="ew"
            )
            button = ctk.CTkButton(
                row,
                text=self._t("Edit"),
                width=72,
                command=lambda name=student: self._select_record_student(name),
            )
            button.grid(row=0, column=1, padx=6, pady=4)

        self._update_record_editor()
        status_label.configure(
            text=self._t(
                "Loaded {count} record(s) for {date}.",
                count=len(selected_records),
                date=selected_date.isoformat(),
            )
        )

    def _select_record_student(self, student_name: str) -> None:
        if student_name != self.record_selected_student and self._record_editor_dirty():
            if not messagebox.askyesno(
                self._t("Discard unsaved changes?"),
                self._t("Attendance or payment changes have not been saved. Select another student?"),
                parent=self,
            ):
                return
            self.attendance_statuses = self.record_saved_statuses.copy()
            self.record_payment_statuses = self.record_saved_payment_statuses.copy()
        self.record_selected_student = student_name
        self.attendance_status_label.configure(text="")
        self._update_record_editor()

    def _toggle_record_attendance(self) -> None:
        student = self.record_selected_student
        if student is None or student not in self.attendance_statuses:
            return
        self.attendance_statuses[student] = (
            "Absent" if self.attendance_statuses[student] == "Present" else "Present"
        )
        self._update_record_editor()

    def _toggle_record_payment(self) -> None:
        student = self.record_selected_student
        if student is None:
            return
        self.record_payment_statuses[student] = (
            "Unpaid" if self.record_payment_statuses[student] == "Paid" else "Paid"
        )
        self._update_record_editor()

    def _update_record_editor(self) -> None:
        student = self.record_selected_student
        if student is None:
            self.record_editor_label.configure(text=self._t("Select a student to edit."))
            self.record_attendance_button.configure(text=self._t("Attendance"), state="disabled")
            self.record_payment_button.configure(text=self._t("Payment"), state="disabled")
        else:
            self.record_editor_label.configure(
                text=self._t(
                    "Editing {student_name} - {date} / {month}",
                    student_name=student,
                    date=self.attendance_date.isoformat(),
                    month=self.attendance_date.strftime("%Y-%m"),
                )
            )
            if student in self.attendance_statuses:
                self.record_attendance_button.configure(
                    text=self._t(
                        "Attendance: {status}", status=self._t(self.attendance_statuses[student])
                    ),
                    state="normal",
                )
            else:
                self.record_attendance_button.configure(
                    text=self._t("No attendance record for this date."), state="disabled"
                )
            self.record_payment_button.configure(
                text=self._t(
                    "Payment: {status}", status=self._t(self.record_payment_statuses[student])
                ),
                state="normal",
            )
        self.record_save_button.configure(
            state="normal" if student is not None and self._record_editor_dirty() else "disabled"
        )

    def _save_record_edits(self, status_label: ctk.CTkLabel) -> None:
        student = self.record_selected_student
        if student is None or not self._record_editor_dirty():
            return
        attendance_changed = (
            student in self.attendance_statuses
            and self.attendance_statuses[student] != self.record_saved_statuses[student]
        )
        payment_changed = (
            self.record_payment_statuses[student] != self.record_saved_payment_statuses[student]
        )
        attendance_saved = False
        if attendance_changed:
            try:
                self.attendance_repository.mark_attendance(
                    student, self.attendance_statuses[student], self.attendance_date
                )
            except (OSError, csv.Error, ValueError) as error:
                messagebox.showerror(self._t("Unable to save edits"), str(error), parent=self)
                status_label.configure(text=self._t("Edits were not saved."))
                return
            self.record_saved_statuses[student] = self.attendance_statuses[student]
            attendance_saved = True
        if payment_changed:
            month = self.attendance_date.strftime("%Y-%m")
            try:
                self.payment_repository.save_payment_changes(
                    month, [PaymentRecord(month, student, self.record_payment_statuses[student])]
                )
            except (OSError, csv.Error, ValueError) as error:
                message = (
                    self._t("Attendance was saved, but payment was not: {error}", error=error)
                    if attendance_saved
                    else self._t("Payment was not saved: {error}", error=error)
                )
                messagebox.showerror(self._t("Unable to save edits"), message, parent=self)
                status_label.configure(text=message)
                self._update_record_editor()
                return
            self.record_saved_payment_statuses[student] = self.record_payment_statuses[student]
        self._update_record_editor()
        status_label.configure(text=self._t("Saved edits for {student_name}.", student_name=student))

    def _add_attendance_card(
        self,
        index: int,
        student_name: str,
        parent: ctk.CTkFrame | ctk.CTkScrollableFrame | None = None,
    ) -> None:
        """Create one color-coded, clickable status card.

        ``parent`` allows the same card layout to be reused on both the daily
        attendance page and the historical record editor.
        """
        status = self.attendance_statuses[student_name]
        is_present = status == "Present"
        card_parent = self.attendance_list if parent is None else parent
        card = ctk.CTkButton(
            card_parent,
            text=f"{student_name}\n\n{self._t(status).upper()}",
            command=lambda name=student_name: self._toggle_attendance(name),
            height=116,
            corner_radius=12,
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color=("#2f855a", "#276749") if is_present else ("#c53030", "#9b2c2c"),
            hover_color=("#276749", "#22543d") if is_present else ("#9b2c2c", "#742a2a"),
        )
        card.grid(
            row=index // 3,
            column=index % 3,
            padx=8,
            pady=8,
            sticky="ew",
        )
        self.attendance_cards[student_name] = card

    def _toggle_attendance(self, student_name: str) -> None:
        """Switch one student's current status and update its visual card.

        This deliberately does not write to disk: the explicit save action
        writes the whole day's status set together, preventing partial updates.
        """
        status: AttendanceStatus = (
            "Absent"
            if self.attendance_statuses[student_name] == "Present"
            else "Present"
        )
        self.attendance_statuses[student_name] = status
        self._update_attendance_card(student_name, status)
        if self.editing_saved_records:
            self.attendance_status_label.configure(
                text=self._t(
                    "Unsaved attendance changes. Select Save Attendance to keep them."
                )
            )
        else:
            self.attendance_status_label.configure(
                text=self._t(
                    "Unsaved changes. Select Save Today's Attendance to keep them."
                )
            )

    def _update_attendance_card(
        self,
        student_name: str,
        status: AttendanceStatus,
    ) -> None:
        """Refresh one card's translated label and matching status colors."""
        is_present = status == "Present"
        self.attendance_cards[student_name].configure(
            text=f"{student_name}\n\n{self._t(status).upper()}",
            fg_color=("#2f855a", "#276749") if is_present else ("#c53030", "#9b2c2c"),
            hover_color=("#276749", "#22543d") if is_present else ("#9b2c2c", "#742a2a"),
        )

    def _save_attendance_day(self, status_label: ctk.CTkLabel) -> None:
        """Persist the current page's statuses for its selected date.

        The repository merges records by date and student, so rows belonging
        to other dates are retained. On the history screen, update the saved
        snapshot after success so the discard prompt knows edits are committed.
        """
        records = [
            AttendanceRecord(self.attendance_date, student_name, status)
            for student_name, status in self.attendance_statuses.items()
        ]
        try:
            self.attendance_repository.save_attendance(records)
        except (OSError, csv.Error, ValueError) as error:
            messagebox.showerror(
                self._t("Unable to save attendance"), str(error), parent=self
            )
            status_label.configure(text=self._t("Today's attendance was not saved."))
            return

        status_label.configure(
            text=self._t(
                "Saved attendance for {count} student(s) on {date}.",
                count=len(records),
                date=self.attendance_date.isoformat(),
            )
        )
        if self.editing_saved_records:
            self.record_saved_statuses = self.attendance_statuses.copy()
        else:
            self.daily_saved_statuses = self.attendance_statuses.copy()
