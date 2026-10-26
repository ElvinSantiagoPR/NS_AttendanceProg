# NS Attendance

A Windows desktop attendance app built with CustomTkinter and CSV storage.

## Architecture

- `main.py` is the application entry point and chooses the data-file location.
- `app.py` contains the CustomTkinter menu, student-entry screen, attendance
  screen, and user interactions.
- `attendance.py` defines the attendance record and separate CSV repositories
  for attendance and the student roster.
- `localization.py` contains English/Spanish interface text and persists the
  selected language in `language.csv`.
- `tests/` contains standard-library tests for CSV persistence.

The app stores the student roster in `students.csv` with the `StudentName`
column. Duplicate names are ignored, comparing names case-insensitively after
trimming whitespace. Students can be renamed from the roster screen; the
rename also updates all matching historical attendance names. Attendance is
stored separately in `attendance.csv` with
the columns `Date,StudentName,Status`. Dates use `YYYY-MM-DD`; statuses are
`Present` or `Absent`. Marking the same student again on the same date updates
that day's record rather than adding a duplicate.

On the attendance screen, each student appears on a status card. New students
start as Absent unless they already have a status saved for the current date.
Click a card to toggle its status, then choose **Save Today's Attendance** to
save the complete roster for that date. Saving updates that day's records and
leaves records for other dates unchanged.

Choose **View/Edit Records** from the menu and select a month, day, and year
from the dropdowns. The year list includes the current year and any year with
saved attendance; the day list adjusts to the selected month and year,
including leap years. Click a student's card to toggle their saved status,
then choose **Save Changes**. Unsaved edits are confirmed before changing
dates or leaving the screen.

Use the language selector in the top-right corner of any screen to switch
between English and Spanish. The app switches immediately, preserves current
form/attendance edits, and remembers the selection in `language.csv`.

## Run from source

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

The application creates `attendance.csv`, `students.csv`, and `language.csv`
next to `main.py` as needed. The opening menu lets you add a student, take
attendance, or view and edit records by date.

## Build the Windows executable

Install development dependencies and build from the project root:

```powershell
python -m pip install -r requirements-dev.txt
python -m PyInstaller --onefile --windowed --name NS_Attendance --collect-all customtkinter main.py
```

The standalone executable is `dist\NS_Attendance.exe`. Launching it creates or
loads `attendance.csv`, `students.csv`, and `language.csv` in the same folder as
the executable. Distribute the executable and keep the CSV files together;
users do not need Python installed. Users can put these files in a OneDrive-synced folder for
OneDrive-managed backup and synchronization.

Run the repository tests with:

```powershell
python -m unittest discover -s tests -v
```
