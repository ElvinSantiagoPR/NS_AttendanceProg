# NS Attendance

A Windows desktop attendance app built with CustomTkinter and CSV storage.

## Architecture

- `main.py` is the application entry point and chooses the data-file location.
- `app.py` contains the CustomTkinter window and user interactions.
- `attendance.py` defines the attendance record and CSV repository. The UI can
  later be extended without coupling data handling to widgets.
- `tests/` contains standard-library tests for CSV persistence.

The CSV columns are `Date,StudentName,Status`. Dates use `YYYY-MM-DD`; statuses
are `Present` or `Absent`. Marking the same student again on the same date
(case-insensitive name match) updates that day's record rather than adding a
duplicate.

## Run from source

```powershell
.\.venv\Scripts\Activate.ps1
python main.py
```

The application creates `attendance.csv` next to `main.py` if it does not
exist. On launch, it displays all records, newest dates first.

## Build the Windows executable

Install development dependencies and build from the project root:

```powershell
python -m pip install -r requirements-dev.txt
python -m PyInstaller --onefile --windowed --name NS_Attendance --collect-all customtkinter main.py
```

The standalone executable is `dist\NS_Attendance.exe`. Launching it creates or
loads `attendance.csv` in the same folder as the executable. Distribute both
files together; users do not need Python installed. Users can put both files
in a OneDrive-synced folder for OneDrive-managed backup and synchronization.

Run the repository tests with:

```powershell
python -m unittest discover -s tests -v
```
