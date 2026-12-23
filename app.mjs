const STORAGE_KEY = "ns-attendance-web-v1";
const STATUS_VALUES = ["Present", "Absent"];
const PAYMENT_STATUS_VALUES = ["Paid", "Unpaid"];
const appRoot = document.querySelector("#app");

const translations = {
  "NS Attendance": "Asistencia NS",
  "What would you like to do?": "¿Qué te gustaría hacer?",
  "Add a Student": "Agregar estudiante",
  "Take Attendance": "Tomar asistencia",
  "View/Edit Records": "Ver/Editar registros",
  "Monthly Payments": "Pagos mensuales",
  "CSV Files & Backup": "Archivos CSV y backup",
  "Back to main menu": "Volver al menú principal",
  Students: "Estudiantes",
  "Enter student name": "Escribe el nombre del estudiante",
  "Add Student": "Agregar estudiante",
  Edit: "Editar",
  "No students added yet.": "Todavía no hay estudiantes.",
  Present: "Presente",
  Absent: "Ausente",
  Paid: "Pagado",
  Unpaid: "No pagado",
  "Payment month": "Mes de pago",
  "Load Month": "Cargar mes",
  "Save Payments": "Guardar pagos",
  "Enter a month as YYYY-MM.": "Escribe el mes como AAAA-MM.",
  "Payment changes have not been saved. Discard them?":
    "Hay cambios de pago sin guardar. ¿Descartarlos?",
  "Saved payment status for": "Se guardó el estado de pago de",
  "Save Today's Attendance": "Guardar asistencia de hoy",
  "Attendance for selected date": "Asistencia de la fecha seleccionada",
  "Payments for": "Pagos de",
  "Load Date": "Cargar fecha",
  "Save Attendance": "Guardar asistencia",
  Language: "Idioma",
  English: "English",
  Español: "Español",
  Save: "Guardar",
  Cancel: "Cancelar",
  "Download all CSV files (ZIP)": "Descargar todos los archivos CSV (ZIP)",
  "Import ZIP or CSV files": "Importar archivo ZIP o archivos CSV",
  "Attendance changes have not been saved. Discard them?":
    "Hay cambios de asistencia sin guardar. ¿Descartarlos?",
  "Attendance changes have not been saved. Load another date?":
    "Hay cambios de asistencia sin guardar. ¿Cargar otra fecha?",
  "Attendance or payment changes have not been saved. Discard them?":
    "Hay cambios de asistencia o pagos sin guardar. ¿Descartarlos?",
  "Attendance or payment changes have not been saved. Load another date?":
    "Hay cambios de asistencia o pagos sin guardar. ¿Cargar otra fecha?",
  "Attendance or payment changes have not been saved. Select another student?":
    "Hay cambios de asistencia o pagos sin guardar. ¿Seleccionar otro estudiante?",
  "Select a student to edit.": "Selecciona un estudiante para editar.",
  "Attendance": "Asistencia",
  "Payment": "Pago",
  "No attendance record for this date.": "No hay registro de asistencia para esta fecha.",
  "Save Edits": "Guardar cambios",
  "Saved edits for": "Se guardaron los cambios de",
  "Enter a student name before adding the student.":
    "Escribe el nombre del estudiante antes de agregarlo.",
  "Student name cannot be empty.":
    "El nombre del estudiante no puede estar vacío.",
  "is already on the roster; no changes made.":
    "ya está en la lista; no se hicieron cambios.",
  "added to the roster.": "se agregó a la lista.",
  "Enter a new name for": "Escribe un nuevo nombre para",
  Renamed: "Se cambió el nombre de",
  to: "a",
  "attendance history updated.": "y se actualizó el historial de asistencia.",
  "Attendance date": "Fecha de asistencia",
  "No students added yet. Add students from the menu first.":
    "Todavía no hay estudiantes. Primero agrégalos desde el menú.",
  "No attendance records found for this date.":
    "No se encontraron registros de asistencia para esta fecha.",
  "Saved attendance for": "Se guardó la asistencia de",
  "student(s) on": "estudiante(s) el",
  "Choose a valid date.": "Selecciona una fecha válida.",
  "Important:": "Importante:",
  "The browser copy is not a backup. Download the ZIP and keep it in Files under On My iPad. Make sure iCloud Backup is enabled.":
    "La copia del navegador no es un respaldo. Descarga el archivo ZIP y guárdalo en Archivos, dentro de En mi iPad. Asegúrate de que el respaldo de iCloud esté activado.",
  "The ZIP contains students.csv, attendance.csv, and payments.csv. You can also import previously exported CSV files together.":
    "El ZIP contiene students.csv, attendance.csv y payments.csv. También puedes importar juntos los archivos CSV exportados anteriormente.",
  "Importing a ZIP keeps the current language.":
    "Al importar un ZIP se conserva el idioma actual.",
  "Importing replaces the corresponding data in this app. No data is sent to a server.":
    "La importación reemplaza los datos correspondientes en esta app. No se envían datos a ningún servidor.",
  "Import will replace data for these files:":
    "La importación reemplazará los datos de estos archivos:",
  "Continue?": "¿Continuar?",
  "Backup imported successfully.": "El respaldo se importó correctamente.",
  "Could not import backup:": "No se pudo importar el respaldo:",
  "Could not create backup:": "No se pudo crear el respaldo:",
  "Backup download started. Save it in On My iPad.":
    "Se inició la descarga del respaldo. Guárdalo en En mi iPad.",
  "CSV files stay on this device unless you choose to export them. Keep exported files in On My iPad and include them in iCloud Backup.":
    "Los datos de asistencia permanecen en este navegador. Exporta los CSV y guárdalos en En mi iPad para incluirlos en el respaldo de iCloud.",
};

function t(english) {
  return state.language === "es" ? translations[english] || english : english;
}

function localDateString(date = new Date()) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function localMonthString(date = new Date()) {
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}`;
}

function defaultState() {
  return { students: [], records: [], payments: [], language: "en" };
}

function validateStoredState(value) {
  if (
    !value ||
    !Array.isArray(value.students) ||
    !Array.isArray(value.records) ||
    !["en", "es"].includes(value.language)
  ) {
    throw new Error("Saved browser data has an unsupported format.");
  }
  for (const name of value.students) {
    if (typeof name !== "string" || !name.trim()) {
      throw new Error("Saved browser data contains an invalid student name.");
    }
  }
  for (const record of value.records) {
    if (
      !record ||
      !isValidDate(record.date) ||
      typeof record.studentName !== "string" ||
      !record.studentName.trim() ||
      !STATUS_VALUES.includes(record.status)
    ) {
      throw new Error(
        "Saved browser data contains an invalid attendance record.",
      );
    }
  }
  for (const record of Array.isArray(value.payments) ? value.payments : []) {
    if (
      !record ||
      !isValidMonth(record.month) ||
      typeof record.studentName !== "string" ||
      !record.studentName.trim() ||
      !PAYMENT_STATUS_VALUES.includes(record.status)
    ) {
      throw new Error("Saved browser data contains an invalid payment record.");
    }
  }
  return {
    students: value.students.map((name) => name.trim()),
    records: value.records.map((record) => ({
      date: record.date,
      studentName: record.studentName.trim(),
      status: record.status,
    })),
    payments: (Array.isArray(value.payments) ? value.payments : []).map(
      (record) => ({
        month: record.month,
        studentName: record.studentName.trim(),
        status: record.status,
      }),
    ),
    language: value.language,
  };
}

let state = defaultState();
let initialStorageError = "";
try {
  const stored = window.localStorage.getItem(STORAGE_KEY);
  if (stored !== null) state = validateStoredState(JSON.parse(stored));
} catch (error) {
  initialStorageError = `Unable to load saved browser data: ${error.message}`;
}

let screen = "menu";
let notice = initialStorageError;
let noticeIsError = Boolean(initialStorageError);
let dailyDraft = null;
let historyDraft = null;
let paymentDraft = null;

export function parseCsv(text) {
  text = text.replace(/^\uFEFF/, "");
  const rows = [];
  let row = [];
  let field = "";
  let quoted = false;

  for (let index = 0; index < text.length; index += 1) {
    const character = text[index];
    if (quoted) {
      if (character === '"') {
        if (text[index + 1] === '"') {
          field += '"';
          index += 1;
        } else {
          quoted = false;
        }
      } else {
        field += character;
      }
    } else if (character === '"' && field.length === 0) {
      quoted = true;
    } else if (character === ",") {
      row.push(field);
      field = "";
    } else if (character === "\r" || character === "\n") {
      row.push(field);
      rows.push(row);
      row = [];
      field = "";
      if (character === "\r" && text[index + 1] === "\n") index += 1;
    } else if (character === '"') {
      throw new Error("CSV contains a quote in an unquoted field.");
    } else {
      field += character;
    }
  }

  if (quoted) throw new Error("CSV contains an unclosed quoted field.");
  if (field.length || row.length) {
    row.push(field);
    rows.push(row);
  }
  return rows;
}

export function encodeCsv(rows) {
  return `${rows
    .map((row) =>
      row
        .map((value) => {
          const text = String(value);
          return /[",\r\n]/.test(text)
            ? `"${text.replaceAll('"', '""')}"`
            : text;
        })
        .join(","),
    )
    .join("\r\n")}\r\n`;
}

function isValidMonth(value) {
  if (typeof value !== "string" || !/^\d{4}-\d{2}$/.test(value)) return false;
  const [year, month] = value.split("-").map(Number);
  return year >= 1 && month >= 1 && month <= 12;
}

function isValidDate(value) {
  if (typeof value !== "string" || !/^\d{4}-\d{2}-\d{2}$/.test(value))
    return false;
  const [year, month, day] = value.split("-").map(Number);
  const parsed = new Date(0);
  parsed.setUTCFullYear(year, month - 1, day);
  return (
    parsed.getUTCFullYear() === year &&
    parsed.getUTCMonth() === month - 1 &&
    parsed.getUTCDate() === day
  );
}

function studentKey(name) {
  return name.trim().toLowerCase();
}

export function parseStudentsCsv(text) {
  const rows = parseCsv(text);
  if (!rows.length || rows[0].length !== 1 || rows[0][0] !== "StudentName") {
    throw new Error("The student CSV must have the column StudentName.");
  }
  const students = [];
  const seen = new Set();
  for (const [index, row] of rows.slice(1).entries()) {
    if (row.length !== 1)
      throw new Error(`Unexpected data on CSV row ${index + 2}.`);
    const name = row[0].trim();
    if (!name)
      throw new Error(`Student name is missing on CSV row ${index + 2}.`);
    const key = studentKey(name);
    if (seen.has(key))
      throw new Error(`Duplicate student on CSV row ${index + 2}.`);
    seen.add(key);
    students.push(name);
  }
  return students;
}

export function parsePaymentsCsv(text) {
  const rows = parseCsv(text);
  if (
    !rows.length ||
    rows[0].length !== 3 ||
    rows[0][0] !== "Month" ||
    rows[0][1] !== "StudentName" ||
    rows[0][2] !== "Status"
  ) {
    throw new Error(
      "The payment CSV must have the columns Month,StudentName,Status.",
    );
  }
  const records = [];
  const seen = new Set();
  for (const [index, row] of rows.slice(1).entries()) {
    const rowNumber = index + 2;
    if (row.length !== 3)
      throw new Error(`Unexpected data on CSV row ${rowNumber}.`);
    const [month, rawName, status] = row;
    const studentName = rawName.trim();
    if (!isValidMonth(month))
      throw new Error(`Invalid month on CSV row ${rowNumber}: ${month}.`);
    if (!studentName)
      throw new Error(`Student name is missing on CSV row ${rowNumber}.`);
    if (!PAYMENT_STATUS_VALUES.includes(status)) {
      throw new Error(`Invalid payment status on CSV row ${rowNumber}.`);
    }
    const key = `${month}\u0000${studentKey(studentName)}`;
    if (seen.has(key))
      throw new Error(`Duplicate payment entry on CSV row ${rowNumber}.`);
    seen.add(key);
    records.push({ month, studentName, status });
  }
  return records;
}

export function parseAttendanceCsv(text) {
  const rows = parseCsv(text);
  if (
    !rows.length ||
    rows[0].length !== 3 ||
    rows[0][0] !== "Date" ||
    rows[0][1] !== "StudentName" ||
    rows[0][2] !== "Status"
  ) {
    throw new Error(
      "The attendance CSV must have the columns Date,StudentName,Status.",
    );
  }
  const records = [];
  const seen = new Set();
  for (const [index, row] of rows.slice(1).entries()) {
    const rowNumber = index + 2;
    if (row.length !== 3)
      throw new Error(`Unexpected data on CSV row ${rowNumber}.`);
    const [date, rawName, status] = row;
    const studentName = rawName.trim();
    if (!studentName)
      throw new Error(`Student name is missing on CSV row ${rowNumber}.`);
    if (!isValidDate(date))
      throw new Error(`Invalid date on CSV row ${rowNumber}: ${date}.`);
    if (!STATUS_VALUES.includes(status)) {
      throw new Error(`Invalid attendance status on CSV row ${rowNumber}.`);
    }
    const key = `${date}\u0000${studentKey(studentName)}`;
    if (seen.has(key))
      throw new Error(`Duplicate attendance entry on CSV row ${rowNumber}.`);
    seen.add(key);
    records.push({ date, studentName, status });
  }
  return records;
}

function translateStatus(status) {
  return t(status);
}

function escapeHtml(value) {
  return String(value).replace(
    /[&<>"']/g,
    (character) =>
      ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
      })[character],
  );
}

function setNotice(message, isError = false) {
  notice = message;
  noticeIsError = isError;
  render();
}

function commit(nextState, successMessage = "") {
  try {
    window.localStorage.setItem(STORAGE_KEY, JSON.stringify(nextState));
  } catch (error) {
    setNotice(`Unable to save browser data: ${error.message}`, true);
    return false;
  }
  state = nextState;
  if (successMessage) {
    notice = successMessage;
    noticeIsError = false;
  }
  render();
  return true;
}

function isDirty(draft) {
  return (
    draft &&
    JSON.stringify(draft.statuses) !== JSON.stringify(draft.savedStatuses)
  );
}

function historyPaymentsDirty(draft) {
  return draft && JSON.stringify(draft.paymentStatuses) !==
    JSON.stringify(draft.savedPaymentStatuses);
}

function confirmLeavingDraft() {
  if (!isDirty(dailyDraft) && !isDirty(historyDraft) &&
      !historyPaymentsDirty(historyDraft) && !isDirty(paymentDraft))
    return true;
  if (historyPaymentsDirty(historyDraft)) {
    return window.confirm(
      t("Attendance or payment changes have not been saved. Discard them?"),
    );
  }
  if (isDirty(paymentDraft)) {
    return window.confirm(
      t("Payment changes have not been saved. Discard them?"),
    );
  }
  return window.confirm(
    t("Attendance changes have not been saved. Discard them?"),
  );
}

function navigate(nextScreen) {
  if (nextScreen !== screen && !confirmLeavingDraft()) return;
  if (screen === "daily" && nextScreen !== "daily") dailyDraft = null;
  if (screen === "history" && nextScreen !== "history") historyDraft = null;
  if (screen === "payments" && nextScreen !== "payments") paymentDraft = null;
  screen = nextScreen;
  notice = "";
  noticeIsError = false;
  if (screen === "daily") openDailyDraft();
  if (screen === "history") openHistoryDraft(localDateString());
  if (screen === "payments") openPaymentDraft(localMonthString());
  render();
}

function cloneStatuses(statuses) {
  return Object.fromEntries(Object.entries(statuses));
}

function openDailyDraft() {
  const date = localDateString();
  const savedStatuses = {};
  for (const record of state.records) {
    if (record.date === date)
      savedStatuses[studentKey(record.studentName)] = record.status;
  }
  const statuses = Object.fromEntries(
    state.students.map((name) => [
      name,
      savedStatuses[studentKey(name)] || "Absent",
    ]),
  );
  dailyDraft = { date, statuses, savedStatuses: cloneStatuses(statuses) };
}

function openHistoryDraft(date) {
  const month = date.slice(0, 7);
  const attendanceRecords = state.records.filter((record) => record.date === date);
  const paymentRecords = state.payments.filter((record) => record.month === month);
  const names = new Map();
  for (const name of [
    ...state.students,
    ...attendanceRecords.map((record) => record.studentName),
    ...paymentRecords.map((record) => record.studentName),
  ]) {
    if (!names.has(studentKey(name))) names.set(studentKey(name), name);
  }
  const statuses = Object.fromEntries(
    attendanceRecords.map((record) => [
      names.get(studentKey(record.studentName)),
      record.status,
    ]),
  );
  const savedPayments = new Map(
    paymentRecords.map((record) => [studentKey(record.studentName), record.status]),
  );
  const paymentStatuses = Object.fromEntries(
    [...names.values()].map((name) => [name, savedPayments.get(studentKey(name)) || "Unpaid"]),
  );
  historyDraft = {
    date,
    students: [...names.values()],
    selectedStudent: null,
    statuses,
    savedStatuses: cloneStatuses(statuses),
    paymentStatuses,
    savedPaymentStatuses: cloneStatuses(paymentStatuses),
  };
}

function paymentStatusesForMonth(month) {
  const savedStatuses = {};
  for (const record of state.payments) {
    if (record.month === month) {
      savedStatuses[studentKey(record.studentName)] = record.status;
    }
  }
  return Object.fromEntries(
    state.students.map((name) => [
      name,
      savedStatuses[studentKey(name)] || "Unpaid",
    ]),
  );
}

function openPaymentDraft(month) {
  const statuses = paymentStatusesForMonth(month);
  paymentDraft = { month, statuses, savedStatuses: cloneStatuses(statuses) };
}

function mergeDay(records, date, statuses) {
  const next = records.map((record) => ({ ...record }));
  const indices = new Map(
    next.map((record, index) => [
      `${record.date}\u0000${studentKey(record.studentName)}`,
      index,
    ]),
  );
  for (const [studentName, status] of Object.entries(statuses)) {
    const key = `${date}\u0000${studentKey(studentName)}`;
    const record = { date, studentName, status };
    if (indices.has(key)) next[indices.get(key)] = record;
    else {
      indices.set(key, next.length);
      next.push(record);
    }
  }
  return next;
}

function header(title, showFiles = true) {
  return `
    <header class="topbar">
      <a class="brand" href="./" data-screen="menu">
        <img src="./icon.svg" alt="">
        <span>${t("NS Attendance")}</span>
      </a>
      <div class="top-actions">
        ${showFiles ? `<button class="secondary small" data-screen="files">${t("CSV Files & Backup")}</button>` : ""}
        <label class="muted" for="language-select">${t("Language")}</label>
        <select id="language-select" aria-label="${t("Language")}">
          <option value="en" ${state.language === "en" ? "selected" : ""}>English</option>
          <option value="es" ${state.language === "es" ? "selected" : ""}>Español</option>
        </select>
      </div>
    </header>
    <main>
      <h1>${title}</h1>
      ${notice ? `<p class="notice ${noticeIsError ? "error" : ""}" role="status">${escapeHtml(notice)}</p>` : ""}
      <div id="screen-content"></div>
    </main>
    <footer class="footer">${t("CSV files stay on this device unless you choose to export them. Keep exported files in On My iPad and include them in iCloud Backup.")}</footer>`;
}

function currentMonthPaymentStatus(studentName) {
  const month = localMonthString();
  const record = state.payments.find(
    (item) =>
      item.month === month &&
      studentKey(item.studentName) === studentKey(studentName),
  );
  return record ? record.status : "Unpaid";
}

function renderMenu(content) {
  content.innerHTML = `
    <section class="panel">
      <p class="intro">${t("What would you like to do?")}</p>
      <nav class="menu-grid" aria-label="${t("NS Attendance")}">
        <button data-screen="students">${t("Add a Student")}</button>
        <button data-screen="daily">${t("Take Attendance")}</button>
        <button class="secondary" data-screen="history">${t("View/Edit Records")}</button>
        <button class="secondary" data-screen="payments">${t("Monthly Payments")}</button>
      </nav>
    </section>`;
}

function renderStudents(content) {
  content.innerHTML = `
    <section class="panel">
      <form id="add-student-form" class="add-form">
        <input id="student-name" name="student" autocomplete="off" placeholder="${t("Enter student name")}" required>
        <button type="submit">${t("Add Student")}</button>
      </form>
      <h2>${t("Students")} (${state.students.length})</h2>
      <div class="students-list">
        ${
          state.students.length
            ? state.students
                .map(
                  (name, index) => `
            <div class="student-row">
              <span class="student-name">${escapeHtml(name)}</span>
                  <span class="payment-badge ${currentMonthPaymentStatus(name) === "Paid" ? "paid" : "unpaid"}">
                    ${escapeHtml(localMonthString())}: ${t(currentMonthPaymentStatus(name))}
                  </span>
              <button class="secondary small" data-edit-student="${index}">${t("Edit")}</button>
            </div>`,
                )
                .join("")
            : `<p class="empty">${t("No students added yet.")}</p>`
        }
      </div>
      <div class="button-row"><button class="subtle" data-screen="menu">${t("Back to main menu")}</button></div>
    </section>`;

  content
    .querySelector("#add-student-form")
    .addEventListener("submit", (event) => {
      event.preventDefault();
      const input = content.querySelector("#student-name");
      const name = input.value.trim();
      if (!name) {
        setNotice(t("Enter a student name before adding the student."), true);
        return;
      }
      if (
        state.students.some(
          (existing) => studentKey(existing) === studentKey(name),
        )
      ) {
        setNotice(`${name} ${t("is already on the roster; no changes made.")}`);
        return;
      }
      const next = { ...state, students: [...state.students, name] };
      commit(next, `${name} ${t("added to the roster.")}`);
    });
  content.querySelectorAll("[data-edit-student]").forEach((button) => {
    button.addEventListener("click", () => {
      const index = Number(button.dataset.editStudent);
      const oldName = state.students[index];
      const prompted = window.prompt(
        `${t("Enter a new name for")} ${oldName}:`,
        oldName,
      );
      if (prompted === null) return;
      const newName = prompted.trim();
      if (!newName) {
        setNotice(t("Student name cannot be empty."), true);
        return;
      }
      if (
        state.students.some(
          (name, studentIndex) =>
            studentIndex !== index && studentKey(name) === studentKey(newName),
        )
      ) {
        setNotice(
          `${newName} ${t("is already on the roster; no changes made.")}`,
          true,
        );
        return;
      }
      const next = {
        ...state,
        students: state.students.map((name, studentIndex) =>
          studentIndex === index ? newName : name,
        ),
        records: state.records.map((record) =>
          studentKey(record.studentName) === studentKey(oldName)
            ? { ...record, studentName: newName }
            : record,
        ),
        payments: state.payments.map((record) =>
          studentKey(record.studentName) === studentKey(oldName)
            ? { ...record, studentName: newName }
            : record,
        ),
      };
      commit(
        next,
        `${t("Renamed")} ${oldName} ${t("to")} ${newName}; ${t("attendance history updated.")}`,
      );
    });
  });
}

function statusCards(statuses) {
  const names = Object.keys(statuses).sort((left, right) =>
    left.localeCompare(right),
  );
  if (!names.length)
    return `<p class="empty">${t("No attendance records found for this date.")}</p>`;
  return `<div class="attendance-list">${names
    .map((name) => {
      const present = statuses[name] === "Present";
      return `
      <button class="attendance-card ${present ? "present" : ""}" data-student="${escapeHtml(name)}" aria-pressed="${present}">
        <span class="card-name">${escapeHtml(name)}</span>
        <span class="card-status">${translateStatus(statuses[name]).toLocaleUpperCase()}</span>
      </button>`;
    })
    .join("")}</div>`;
}

function bindStatusCards(content, statuses, onToggle) {
  content.querySelectorAll("[data-student]").forEach((button) => {
    button.addEventListener("click", () => {
      const name = button.dataset.student;
      statuses[name] = statuses[name] === "Present" ? "Absent" : "Present";
      onToggle();
    });
  });
}

function renderDaily(content) {
  if (!dailyDraft) openDailyDraft();
  const draft = dailyDraft;
  const disabled = state.students.length === 0;
  content.innerHTML = `
    <section class="panel">
      <p class="intro">${t("Attendance date")}: <strong>${draft.date}</strong></p>
      ${
        state.students.length
          ? statusCards(draft.statuses)
          : `<p class="empty">${t("No students added yet. Add students from the menu first.")}</p>`
      }
      <div class="button-row">
        <button id="save-daily" ${disabled ? "disabled" : ""}>${t("Save Today's Attendance")}</button>
        <button class="subtle" data-screen="menu">${t("Back to main menu")}</button>
      </div>
    </section>`;
  bindStatusCards(content, draft.statuses, render);
  content.querySelector("#save-daily").addEventListener("click", () => {
    const next = {
      ...state,
      records: mergeDay(state.records, draft.date, draft.statuses),
    };
    if (
      commit(
        next,
        `${t("Saved attendance for")} ${Object.keys(draft.statuses).length} ${t("student(s) on")} ${draft.date}.`,
      )
    ) {
      dailyDraft = {
        ...draft,
        savedStatuses: cloneStatuses(draft.statuses),
      };
      render();
    }
  });
}

function renderHistory(content) {
  if (!historyDraft) openHistoryDraft(localDateString());
  const draft = historyDraft;
  const selected = draft.selectedStudent;
  const hasAttendance = selected !== null &&
    Object.prototype.hasOwnProperty.call(draft.statuses, selected);
  const dirty = isDirty(draft) || historyPaymentsDirty(draft);
  content.innerHTML = `
    <section class="panel">
      <div class="date-row">
        <div class="date-control">
          <label for="history-date">${t("Attendance date")}</label>
          <input id="history-date" type="date" value="${draft.date}">
        </div>
        <button id="load-history" class="secondary">${t("Load Date")}</button>
      </div>
      <h2 class="history-students-heading">${t("Students")}</h2>
      <div class="students-list">
        ${draft.students.length
          ? draft.students.map((name) => `
            <div class="student-row">
              <span class="student-name">${escapeHtml(name)}</span>
              <button class="secondary small" data-edit-history="${escapeHtml(name)}"
                aria-label="${t("Edit")} ${escapeHtml(name)}"
                aria-pressed="${name === selected}">${t("Edit")}</button>
            </div>`).join("")
          : `<p class="empty">${t("No students added yet.")}</p>`}
      </div>
      ${selected === null ? `<p class="intro">${t("Select a student to edit.")}</p>` : `
        <div class="history-editor">
          <h2>${t("Edit")}: ${escapeHtml(selected)}</h2>
          <p>${t("Attendance date")}: ${draft.date}</p>
          ${hasAttendance ? `
            <button id="edit-history-attendance" class="secondary"
              aria-pressed="${draft.statuses[selected] === "Present"}">
              ${t("Attendance")}: ${t(draft.statuses[selected])}
            </button>` : `<p>${t("No attendance record for this date.")}</p>`}
          <p>${t("Payment month")}: ${draft.date.slice(0, 7)}</p>
          <button id="edit-history-payment" class="secondary"
            aria-pressed="${draft.paymentStatuses[selected] === "Paid"}">
            ${t("Payment")}: ${t(draft.paymentStatuses[selected])}
          </button>
        </div>`}
      <div class="button-row">
        <button id="save-history" ${selected !== null && dirty ? "" : "disabled"}>${t("Save Edits")}</button>
        <button class="subtle" data-screen="menu">${t("Back to main menu")}</button>
      </div>
    </section>`;
  content.querySelectorAll("[data-edit-history]").forEach((button) => {
    button.addEventListener("click", () => {
      const name = button.dataset.editHistory;
      if (name !== selected && dirty && !window.confirm(
        t("Attendance or payment changes have not been saved. Select another student?"),
      )) return;
      if (name !== selected) {
        draft.statuses = cloneStatuses(draft.savedStatuses);
        draft.paymentStatuses = cloneStatuses(draft.savedPaymentStatuses);
      }
      draft.selectedStudent = name;
      render();
    });
  });
  if (selected !== null) {
    if (hasAttendance) {
      content.querySelector("#edit-history-attendance").addEventListener("click", () => {
        draft.statuses[selected] = draft.statuses[selected] === "Present" ? "Absent" : "Present";
        render();
      });
    }
    content.querySelector("#edit-history-payment").addEventListener("click", () => {
      draft.paymentStatuses[selected] =
        draft.paymentStatuses[selected] === "Paid" ? "Unpaid" : "Paid";
      render();
    });
  }
  content.querySelector("#load-history").addEventListener("click", () => {
    if (
      (isDirty(draft) || historyPaymentsDirty(draft)) &&
      !window.confirm(
        t("Attendance or payment changes have not been saved. Load another date?"),
      )
    ) {
      return;
    }
    const selectedDate = content.querySelector("#history-date").value;
    if (!isValidDate(selectedDate)) {
      setNotice(t("Choose a valid date."), true);
      return;
    }
    openHistoryDraft(selectedDate);
    notice = "";
    render();
  });
  content.querySelector("#save-history").addEventListener("click", () => {
    if (selected === null || !dirty) return;
    const attendanceChanged = hasAttendance &&
      draft.statuses[selected] !== draft.savedStatuses[selected];
    const paymentChanged = draft.paymentStatuses[selected] !== draft.savedPaymentStatuses[selected];
    const next = {
      ...state,
      records: attendanceChanged
        ? mergeDay(state.records, draft.date, { [selected]: draft.statuses[selected] })
        : state.records,
      payments: paymentChanged
        ? mergePaymentChanges(state.payments, draft.date.slice(0, 7), {
          [selected]: draft.paymentStatuses[selected],
        })
        : state.payments,
    };
    if (commit(next, `${t("Saved edits for")} ${selected}.`)) {
      historyDraft = {
        ...draft,
        savedStatuses: cloneStatuses(draft.statuses),
        savedPaymentStatuses: cloneStatuses(draft.paymentStatuses),
      };
      render();
    }
  });
}

export function mergePaymentChanges(records, month, statuses) {
  const changedNames = new Set(Object.keys(statuses).map(studentKey));
  const next = records.filter(
    (record) => record.month !== month || !changedNames.has(studentKey(record.studentName)),
  );
  for (const [studentName, status] of Object.entries(statuses)) {
    next.push({ month, studentName, status });
  }
  return next;
}

function mergePayments(records, month, statuses) {
  const next = records
    .filter((record) => record.month !== month)
    .map((record) => ({ ...record }));
  for (const [studentName, status] of Object.entries(statuses)) {
    next.push({ month, studentName, status });
  }
  return next;
}

function renderPayments(content) {
  if (!paymentDraft) openPaymentDraft(localMonthString());
  content.innerHTML = `
    <section class="panel">
      <div class="date-row payment-date-row">
        <label class="date-control">
          <span>${t("Payment month")}</span>
          <input id="payment-month" type="month" value="${escapeHtml(paymentDraft.month)}">
        </label>
        <button id="load-payment-month" class="secondary">${t("Load Month")}</button>
      </div>
      <div class="attendance-list">
        ${
          state.students
            .map((name) => {
              const paid = paymentDraft.statuses[name] === "Paid";
              return `
            <button class="attendance-card ${paid ? "present" : ""}" data-payment-student="${escapeHtml(name)}" aria-pressed="${paid}">
              <span class="card-name">${escapeHtml(name)}</span>
              <span class="card-status">${t(paymentDraft.statuses[name]).toLocaleUpperCase()}</span>
            </button>`;
            })
            .join("") || `<p class="empty">${t("No students added yet.")}</p>`
        }
      </div>
      <div class="button-row">
        <button id="save-payments">${t("Save Payments")}</button>
        <button class="subtle" data-screen="menu">${t("Back to main menu")}</button>
      </div>
    </section>`;

  content.querySelector("#load-payment-month").addEventListener("click", () => {
    const month = content.querySelector("#payment-month").value;
    if (!isValidMonth(month)) {
      setNotice(t("Enter a month as YYYY-MM."), true);
      return;
    }
    openPaymentDraft(month);
    render();
  });
  content.querySelectorAll("[data-payment-student]").forEach((button) => {
    button.addEventListener("click", () => {
      const name = button.dataset.paymentStudent;
      paymentDraft.statuses[name] =
        paymentDraft.statuses[name] === "Paid" ? "Unpaid" : "Paid";
      render();
    });
  });
  content.querySelector("#save-payments").addEventListener("click", () => {
    const month = content.querySelector("#payment-month").value;
    if (!isValidMonth(month)) {
      setNotice(t("Enter a month as YYYY-MM."), true);
      return;
    }
    paymentDraft.month = month;
    const next = {
      ...state,
      payments: mergePayments(state.payments, month, paymentDraft.statuses),
    };
    if (commit(next, `${t("Saved payment status for")} ${month}.`)) {
      paymentDraft.savedStatuses = cloneStatuses(paymentDraft.statuses);
      render();
    }
  });
}

const csvDefinitions = [
  {
    filename: "students.csv",
    serialize: (data) =>
      encodeCsv([["StudentName"], ...data.students.map((name) => [name])]),
    parse: parseStudentsCsv,
    replace: (next, value) => ({ ...next, students: value }),
  },
  {
    filename: "attendance.csv",
    serialize: (data) =>
      encodeCsv([
        ["Date", "StudentName", "Status"],
        ...data.records.map((record) => [
          record.date,
          record.studentName,
          record.status,
        ]),
      ]),
    parse: parseAttendanceCsv,
    replace: (next, value) => ({ ...next, records: value }),
  },
  {
    filename: "payments.csv",
    serialize: (data) =>
      encodeCsv([
        ["Month", "StudentName", "Status"],
        ...data.payments.map((record) => [
          record.month,
          record.studentName,
          record.status,
        ]),
      ]),
    parse: parsePaymentsCsv,
    replace: (next, value) => ({ ...next, payments: value }),
  },
  {
    filename: "language.csv",
    parse: (text) => {
      const rows = parseCsv(text);
      if (
        rows.length !== 2 ||
        rows[0].length !== 1 ||
        rows[0][0] !== "Language" ||
        rows[1].length !== 1 ||
        !["en", "es"].includes(rows[1][0])
      ) {
        throw new Error(
          "The language CSV must contain one Language value: en or es.",
        );
      }
      return rows[1][0];
    },
    replace: (next, value) => ({ ...next, language: value }),
  },
];

const backupDefinitions = csvDefinitions.filter(
  (definition) => definition.filename !== "language.csv",
);

export async function createBackupZip(Zip, data) {
  const zip = new Zip();
  for (const definition of backupDefinitions) {
    zip.file(definition.filename, definition.serialize(data));
  }
  return zip.generateAsync({ type: "blob", compression: "DEFLATE" });
}

export async function parseBackupFiles(Zip, files) {
  if (!files.length) throw new Error("No backup files were selected.");

  const isZip = files.length === 1 && files[0].name.toLowerCase().endsWith(".zip");
  let contents;
  if (isZip) {
    const zip = await Zip.loadAsync(await files[0].arrayBuffer(), {
      checkCRC32: true,
    });
    const entries = Object.values(zip.files).filter((entry) => !entry.dir);
    if (
      backupDefinitions.some(
        (definition) => !entries.some((entry) => entry.name === definition.filename),
      ) ||
      entries.some(
        (entry) =>
          !csvDefinitions.some(
            (definition) =>
              definition.filename === entry.name &&
              entry.unsafeOriginalName === entry.name,
          ),
      )
    ) {
      throw new Error(
        "The ZIP must contain students.csv, attendance.csv, and payments.csv at its root, with only an optional language.csv.",
      );
    }
    contents = await Promise.all(
      entries.map(async (entry) => ({
        name: entry.name,
        text: await entry.async("string"),
      })),
    );
  } else {
    contents = await Promise.all(
      files.map(async (file) => ({
        name: file.name,
        text: await file.text(),
      })),
    );
  }

  const seen = new Set();
  const parsed = contents.map(({ name, text }) => {
    const definition = csvDefinitions.find((item) => item.filename === name);
    if (!definition) throw new Error(`Unexpected backup file: ${name}.`);
    if (seen.has(name)) throw new Error(`Duplicate backup file: ${name}.`);
    seen.add(name);
    return { name, definition, value: definition.parse(text) };
  });
  return isZip ? parsed.filter((item) => item.name !== "language.csv") : parsed;
}

function renderFiles(content) {
  content.innerHTML = `
    <section class="panel">
      <div class="backup-callout">
        <strong>${t("Important:")}</strong>
        ${t("The browser copy is not a backup. Download the ZIP and keep it in Files under On My iPad. Make sure iCloud Backup is enabled.")}
      </div>
      <p>${t("The ZIP contains students.csv, attendance.csv, and payments.csv. You can also import previously exported CSV files together.")}</p>
      <p>${t("Importing a ZIP keeps the current language.")}</p>
      <p class="intro">${t("Importing replaces the corresponding data in this app. No data is sent to a server.")}</p>
      <div class="file-actions">
        <button id="download-backup">${t("Download all CSV files (ZIP)")}</button>
        <label class="import-label">
          ${t("Import ZIP or CSV files")}
          <input type="file" accept=".zip,application/zip,.csv,text/csv" multiple>
        </label>
      </div>
      <button class="subtle" data-screen="menu">${t("Back to main menu")}</button>
    </section>`;

  content
    .querySelector("#download-backup")
    .addEventListener("click", async () => {
      try {
        if (initialStorageError) throw new Error(initialStorageError);
        if (!globalThis.JSZip)
          throw new Error("ZIP library could not be loaded.");
        const blob = await createBackupZip(globalThis.JSZip, state);
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = `ns-attendance-backup-${localDateString()}.zip`;
        link.hidden = true;
        document.body.append(link);
        link.click();
        link.remove();
        window.setTimeout(() => URL.revokeObjectURL(url), 1000);
        setNotice(t("Backup download started. Save it in On My iPad."));
      } catch (error) {
        setNotice(`${t("Could not create backup:")} ${error.message}`, true);
      }
    });

  const input = content.querySelector('input[type="file"]');
  input.addEventListener("change", async () => {
    const files = Array.from(input.files || []);
    if (!files.length) return;
    try {
      if (
        !globalThis.JSZip &&
        files.some((file) => file.name.toLowerCase().endsWith(".zip"))
      ) {
        throw new Error("ZIP library could not be loaded.");
      }
      const parsed = await parseBackupFiles(globalThis.JSZip, files);
      if (
        !window.confirm(
          `${t("Import will replace data for these files:")}\n${parsed.map((item) => item.name).join(", ")}\n${t("Continue?")}`,
        )
      ) {
        return;
      }
      const next = parsed.reduce(
        (result, item) => item.definition.replace(result, item.value),
        state,
      );
      if (commit(next)) {
        initialStorageError = "";
        dailyDraft = null;
        historyDraft = null;
        paymentDraft = null;
        setNotice(t("Backup imported successfully."));
      }
    } catch (error) {
      setNotice(`${t("Could not import backup:")} ${error.message}`, true);
    } finally {
      input.value = "";
    }
  });
}

function render() {
  if (!appRoot) return;
  const title = {
    menu: t("NS Attendance"),
    students: t("Add a Student"),
    daily: t("Take Attendance"),
    history: t("View/Edit Records"),
    payments: t("Monthly Payments"),
    files: t("CSV Files & Backup"),
  }[screen];
  appRoot.innerHTML = `<div class="app-shell">${header(title, screen !== "files")}</div>`;
  const content = appRoot.querySelector("#screen-content");
  if (screen === "menu") renderMenu(content);
  else if (screen === "students") renderStudents(content);
  else if (screen === "daily") renderDaily(content);
  else if (screen === "history") renderHistory(content);
  else if (screen === "payments") renderPayments(content);
  else renderFiles(content);

  appRoot.querySelectorAll("[data-screen]").forEach((button) => {
    button.addEventListener("click", (event) => {
      event.preventDefault();
      navigate(button.dataset.screen);
    });
  });
  appRoot
    .querySelector("#language-select")
    .addEventListener("change", (event) => {
      commit({ ...state, language: event.target.value });
    });
}

if (appRoot) {
  render();
  if ("serviceWorker" in navigator && window.location.protocol !== "file:") {
    navigator.serviceWorker.register("./service-worker.js").catch((error) => {
      setNotice(`Offline app setup failed: ${error.message}`, true);
    });
  }
}
