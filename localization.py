import csv
from pathlib import Path
from typing import Literal


Language = Literal["en", "es"]

LANGUAGE_LABELS: dict[str, Language] = {"English": "en", "Español": "es"}
LANGUAGE_NAMES: dict[Language, str] = {"en": "English", "es": "Español"}

SPANISH_TRANSLATIONS = {
    "NS Attendance": "Asistencia NS",
    "What would you like to do?": "¿Qué te gustaría hacer?",
    "Add a Student": "Agregar estudiante",
    "Take Attendance": "Tomar asistencia",
    "View/Edit Records": "Ver/Editar Registros",
    "Monthly Payments": "Pagos mensuales",
    "Back to main menu": "Volver al menú principal",
    "Enter student name": "Escribe el nombre del estudiante",
    "Students": "Estudiantes",
    "No students added yet.": "Todavía no hay estudiantes.",
    "Unable to load students: {error}": "No se pudieron cargar los estudiantes: {error}",
    "Edit": "Editar",
    "Student name required": "Se requiere el nombre del estudiante",
    "Enter a student name before adding the student.": (
        "Escribe el nombre del estudiante antes de agregarlo."
    ),
    "Unable to add student": "No se pudo agregar al estudiante",
    "The student was not added.": "No se agregó al estudiante.",
    "{student_name} added to the roster.": "{student_name} se agregó a la lista.",
    "{student_name} is already on the roster; no changes made.": (
        "{student_name} ya está en la lista; no se hicieron cambios."
    ),
    "Edit Student": "Editar estudiante",
    "Enter a new name for {old_name}:": "Escribe un nuevo nombre para {old_name}:",
    "Student name cannot be empty.": "El nombre del estudiante no puede estar vacío.",
    "Unable to edit student": "No se pudo editar al estudiante",
    "Unable to finish renaming the student and attendance history.": (
        "No se pudo completar el cambio de nombre y actualizar el historial."
    ),
    "Renamed {old_name} to {new_name}; attendance history updated.": (
        "Se cambió {old_name} a {new_name} y se actualizó el historial."
    ),
    "Attendance date: {date}": "Fecha de asistencia: {date}",
    "Unable to load today's attendance: {error}": (
        "No se pudo cargar la asistencia de hoy: {error}"
    ),
    "No students added yet. Add students from the menu first.": (
        "Todavía no hay estudiantes. Primero agrégalos desde el menú."
    ),
    "Save Today's Attendance": "Guardar asistencia de hoy",
    "Click a card to toggle its status": "Haz clic en una tarjeta para cambiar el estado",
    "Present": "Presente",
    "Absent": "Ausente",
    "Attendance was not saved.": "No se guardó la asistencia.",
    "Unsaved changes. Select Save Today's Attendance to keep them.": (
        "Hay cambios sin guardar. Selecciona Guardar asistencia de hoy para conservarlos."
    ),
    "Saved attendance for {count} student(s) on {date}.": (
        "Se guardó la asistencia de {count} estudiante(s) para el {date}."
    ),
    "View/Edit Attendance Records": "Ver/editar registros de asistencia",
    "Attendance for selected date": "Asistencia de la fecha seleccionada",
    "Unable to load attendance records: {error}": (
        "No se pudieron cargar los registros de asistencia: {error}"
    ),
    "Save Changes": "Guardar cambios",
    "Save Attendance": "Guardar asistencia",
    "Save Edits": "Guardar cambios",
    "Select a student to edit.": "Selecciona un estudiante para editar.",
    "Attendance": "Asistencia",
    "Payment": "Pago",
    "Editing {student_name} - {date} / {month}": (
        "Editando {student_name} - {date} / {month}"
    ),
    "Attendance: {status}": "Asistencia: {status}",
    "Payment: {status}": "Pago: {status}",
    "No attendance record for this date.": "No hay registro de asistencia para esta fecha.",
    "Unsaved changes. Select Save Edits to keep them.": (
        "Hay cambios sin guardar. Selecciona Guardar cambios para conservarlos."
    ),
    "Saved edits for {student_name}.": "Se guardaron los cambios de {student_name}.",
    "Unable to save edits": "No se pudieron guardar los cambios",
    "Edits were not saved.": "No se guardaron los cambios.",
    "Attendance was saved, but payment was not: {error}": (
        "Se guardó la asistencia, pero no el pago: {error}"
    ),
    "Payment was not saved: {error}": "No se guardó el pago: {error}",
    "Attendance or payment changes have not been saved. Select another student?": (
        "Hay cambios de asistencia o pagos sin guardar. ¿Seleccionar otro estudiante?"
    ),
    "Load Date": "Cargar fecha",
    "Discard unsaved changes?": "¿Descartar los cambios sin guardar?",
    "Attendance changes have not been saved. Leave this screen?": (
        "Los cambios de asistencia no se han guardado. ¿Quieres salir de esta pantalla?"
    ),
    "Attendance changes have not been saved. Load another date?": (
        "Los cambios de asistencia no se han guardado. ¿Quieres cargar otra fecha?"
    ),
    "Unable to load attendance records": "No se pudieron cargar los registros de asistencia",
    "Attendance records could not be loaded.": "No se pudieron cargar los registros.",
    "No attendance records found for {date}.": (
        "No se encontraron registros de asistencia para el {date}."
    ),
    "Loaded {count} record(s) for {date}.": (
        "Se cargaron {count} registro(s) para el {date}."
    ),
    "Today's attendance was not saved.": "No se guardó la asistencia de hoy.",
    "Unable to save attendance": "No se pudo guardar la asistencia",
    "Language settings error": "Error en la configuración del idioma",
    "Unable to load saved language settings: {error}": (
        "No se pudo cargar la configuración de idioma: {error}"
    ),
    "Unable to save language settings: {error}": (
        "No se pudo guardar la configuración de idioma: {error}"
    ),
    "Add a student before taking attendance.": (
        "Agrega un estudiante antes de tomar asistencia."
    ),
    "Add Student": "Agregar estudiante",
    "Unsaved record changes. Select Save Changes to keep them.": (
        "Hay cambios sin guardar. Selecciona Guardar cambios para conservarlos."
    ),
    "Unsaved attendance changes. Select Save Attendance to keep them.": (
        "Hay cambios de asistencia sin guardar. Selecciona Guardar asistencia para conservarlos."
    ),
    "Save": "Guardar",
    "Cancel": "Cancelar",
    "Language": "Idioma",
    "January": "Enero",
    "February": "Febrero",
    "March": "Marzo",
    "April": "Abril",
    "May": "Mayo",
    "June": "Junio",
    "July": "Julio",
    "August": "Agosto",
    "September": "Septiembre",
    "October": "Octubre",
    "November": "Noviembre",
    "December": "Diciembre",
    "Load Month": "Cargar mes",
    "Payment status": "Estado de pago",
    "Payments for {month}": "Pagos de {month}",
    "Paid": "Pagado",
    "Unpaid": "No pagado",
    "Save Payments": "Guardar pagos",
    "Invalid month": "Mes inválido",
    "Enter a month as YYYY-MM.": "Escribe el mes como AAAA-MM.",
    "Unable to load payments: {error}": "No se pudieron cargar los pagos: {error}",
    "Unable to save payments": "No se pudieron guardar los pagos",
    "Unsaved payment changes. Select Save Payments to keep them.": (
        "Hay cambios de pago sin guardar. Selecciona Guardar pagos para conservarlos."
    ),
    "Loaded payment status for {month}.": "Se cargó el estado de pago de {month}.",
    "Saved payment status for {month}.": "Se guardó el estado de pago de {month}.",
    "Unable to load records": "No se pudieron cargar los registros",
    "Records could not be loaded.": "No se pudieron cargar los registros.",
    "Unsaved changes. Save attendance and payments separately.": (
        "Hay cambios sin guardar. Guarda la asistencia y los pagos por separado."
    ),
    "Attendance or payment changes have not been saved. Leave this screen?": (
        "Hay cambios de asistencia o pagos sin guardar. ¿Quieres salir de esta pantalla?"
    ),
    "Attendance or payment changes have not been saved. Load another date?": (
        "Hay cambios de asistencia o pagos sin guardar. ¿Quieres cargar otra fecha?"
    ),
    "{month}: {status}": "{month}: {status}",
}


def translate(language: Language, text: str, **values: object) -> str:
    """Translate a UI string and insert any dynamic values it contains."""
    translated = SPANISH_TRANSLATIONS.get(text, text) if language == "es" else text
    return translated.format(**values) if values else translated


class LanguagePreferenceRepository:
    """Persist the selected UI language in a small CSV settings file."""

    def __init__(self, csv_path: Path) -> None:
        self.csv_path = csv_path

    def load_language(self) -> Language:
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        if not self.csv_path.exists() or self.csv_path.stat().st_size == 0:
            self.save_language("en")
            return "en"

        with self.csv_path.open("r", encoding="utf-8", newline="") as csv_file:
            reader = csv.DictReader(csv_file)
            if tuple(reader.fieldnames or ()) != ("Language",):
                raise ValueError(
                    "The language settings CSV must have the column Language."
                )
            rows = list(reader)

        if len(rows) != 1 or None in rows[0]:
            raise ValueError(
                "The language settings CSV must contain exactly one language."
            )
        language = rows[0].get("Language")
        if language not in ("en", "es"):
            raise ValueError(f"Unsupported saved language: {language!r}.")
        return language

    def save_language(self, language: Language) -> None:
        if language not in ("en", "es"):
            raise ValueError(f"Unsupported language: {language!r}.")

        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        with self.csv_path.open("w", encoding="utf-8", newline="") as csv_file:
            writer = csv.writer(csv_file)
            writer.writerow(("Language",))
            writer.writerow((language,))
