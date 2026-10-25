import sys
from pathlib import Path

import customtkinter as ctk

from app import AttendanceApp
from attendance import AttendanceRepository


def get_data_directory() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def main() -> None:
    ctk.set_appearance_mode("system")
    ctk.set_default_color_theme("blue")

    repository = AttendanceRepository(get_data_directory() / "attendance.csv")
    app = AttendanceApp(repository)
    app.mainloop()


if __name__ == "__main__":
    main()