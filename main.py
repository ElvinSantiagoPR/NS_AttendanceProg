import sys
from pathlib import Path

import customtkinter as ctk

from app import AttendanceApp
from attendance import AttendanceRepository, PaymentRepository, StudentRepository
from localization import LanguagePreferenceRepository


def get_data_directory() -> Path:
    """Return the writable folder where this installation keeps its CSV files.

    In a PyInstaller build, ``__file__`` points inside the bundled application
    rather than to a user-writable folder. Use the executable's folder in that
    case so the CSV files remain beside ``NS_Attendance.exe`` and can be stored
    in a OneDrive folder. During development, keep them beside ``main.py``.
    """
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def main() -> None:
    """Configure CustomTkinter, connect CSV repositories, and start the UI."""
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")

    # The repositories isolate CSV file handling from window behavior. Passing
    # them into AttendanceApp makes the UI use the same storage location for
    # student and attendance data, whether running from source or as an EXE.
    data_directory = get_data_directory()
    attendance_repository = AttendanceRepository(data_directory / "attendance.csv")
    student_repository = StudentRepository(data_directory / "students.csv")
    payment_repository = PaymentRepository(data_directory / "payments.csv")
    language_repository = LanguagePreferenceRepository(
        data_directory / "language.csv"
    )
    app = AttendanceApp(
        attendance_repository,
        student_repository,
        language_repository,
        payment_repository,
    )
    app.mainloop()


if __name__ == "__main__":
    main()