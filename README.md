# NS Attendance

An attendance app with a Windows desktop version and an iPad-friendly browser
version. Both use the same CSV formats.

## Architecture

- `main.py` is the application entry point and chooses the data-file location.
- `app.py` contains the CustomTkinter menu, student-entry screen, attendance
  screen, and user interactions.
- `attendance.py` defines the attendance record and separate CSV repositories
  for attendance and the student roster.
- `localization.py` contains English/Spanish interface text and persists the
  selected language in `language.csv`.
- `index.html`, `app.mjs`, and `styles.css` make up the standalone iPad browser
  app. It stores working data in the browser and imports/exports the CSV files
  on demand.
- `tests/` contains standard-library tests for CSV persistence.

The app stores the student roster in `students.csv` with the `StudentName`
column. Duplicate names are ignored, comparing names case-insensitively after
trimming whitespace. Students can be renamed from the roster screen; the
rename also updates all matching historical attendance names. Attendance is
stored separately in `attendance.csv` with
the columns `Date,StudentName,Status`. Dates use `YYYY-MM-DD`; statuses are
`Present` or `Absent`. Marking the same student again on the same date updates
that day's record rather than adding a duplicate.

Monthly payment status is stored in `payments.csv` with
`Month,StudentName,Status`, using `YYYY-MM` months and `Paid` or `Unpaid`
statuses. Choose **Monthly Payments**, select a month, and click each student
card to mark whether the payment is paid. The Add a Student roster shows a
badge for the current month. Payment changes are also included in the browser
app's CSV import/export tools.

On the attendance screen, each student appears on a status card. New students
start as Absent unless they already have a status saved for the current date.
Click a card to toggle its status, then choose **Save Today's Attendance** to
save the complete roster for that date. Saving updates that day's records and
leaves records for other dates unchanged.

Choose **View/Edit Records**, select a date, and load it. The desktop year list
includes the current year and years with saved attendance or payments. Select
**Edit** beside a student, change their attendance and/or payment status for
that month, and choose **Save Edits**. If the student has no attendance record
for that date, only their payment can be edited. Unsaved edits require
confirmation before selecting another student, changing dates, or leaving.
On Windows, attendance and payments are stored in separate files; if either
write fails, the app reports what was saved and retains any unsaved change.

Use the language selector in the top-right corner of any screen to switch
between English and Spanish. The app switches immediately, preserves current
form/attendance edits, and remembers the selection in `language.csv` on Windows
or browser storage on the iPad.

## Use on an iPad

The iPad version is a static web app, not an iOS `.ipa`. It can be added to the
iPad Home Screen from Safari and works offline after its first successful load.
It needs no app backend or subscription, and attendance data is not sent to the
site that hosts the app. The app's browser storage is only a working copy;
export the CSV files to keep backups.

To publish it at no cost, host the repository's static files over HTTPS (for
example, GitHub Pages; on GitHub Free, Pages is available for public
repositories). Enable Pages in the repository's **Settings > Pages** and serve
the repository root. The site's files are public when using a public
repository, but the CSV data remains on the iPad.

1. On the iPad, open the published HTTPS address in Safari, tap **Share**, then
   **Add to Home Screen**. Launch it from the new Home Screen icon.
2. In iPad **Settings > Apps > Safari > Downloads**, choose **On My iPad**.
3. In the app, use **CSV Files & Backup** next to the language selector, then
   choose **Download all CSV files (ZIP)**. The ZIP contains `students.csv`,
   `attendance.csv`, and `payments.csv` and will be in
   **Files > On My iPad > Downloads**. Keep it there and make sure **iCloud Backup** is
   enabled for the iPad and has available storage. iCloud Backup includes
   on-device data that is not already synced; check that Safari/Files data is
   included in the device's backup settings.
4. To restore or move data into the app, choose **Import ZIP or CSV files** and
   select the ZIP. Existing individual CSV backups can also be selected together
   (or individually). Importing replaces the corresponding data in the browser
   app after confirmation; if any selected file is invalid, none are imported.
   ZIP imports keep the app's current language. Older ZIP backups containing
   `language.csv` can still be imported.
   To use the CSV files in the Windows app, extract them from the ZIP first.

There is no automatic cloud sync: downloading the ZIP to **On My iPad** is a
manual backup step. The browser app keeps the attendance and roster CSV schemas
compatible with the Windows app. The Windows app itself cannot run as a native
iPad app; building an installable iOS package requires Apple's iOS build tools
on a Mac.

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

Browser backup tests require Node.js and the packages in `package-lock.json`:

```powershell
npm ci
npm test
```

The browser uses the vendored JSZip distribution in `vendor\` so backups also
work offline; its license is included in that directory.
