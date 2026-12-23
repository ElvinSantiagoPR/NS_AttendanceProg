import assert from "node:assert/strict";
import test from "node:test";
import JSZip from "jszip";

globalThis.document = { querySelector: () => null };
globalThis.window = { localStorage: { getItem: () => null } };

const { createBackupZip, parseBackupFiles } = await import("../app.mjs");

const data = {
  students: ['Ana "A", Lopez'],
  records: [{ date: "2026-12-23", studentName: 'Ana "A", Lopez', status: "Present" }],
  payments: [{ month: "2026-12", studentName: 'Ana "A", Lopez', status: "Paid" }],
  language: "es",
};

test("ZIP excludes language and restores data without changing the current language", async () => {
  const blob = await createBackupZip(JSZip, data);
  const zip = await JSZip.loadAsync(await blob.arrayBuffer());
  assert.deepEqual(Object.keys(zip.files).sort(), [
    "attendance.csv", "payments.csv", "students.csv",
  ]);
  const files = [new File([blob], "backup.zip")];
  const parsed = await parseBackupFiles(JSZip, files);
  const restored = parsed.reduce(
    (result, item) => item.definition.replace(result, item.value),
    { language: "en" },
  );
  assert.deepEqual(restored, { ...data, language: "en" });

  const englishBackup = await createBackupZip(JSZip, { ...data, language: "en" });
  const spanishRestore = (await parseBackupFiles(JSZip, [new File([englishBackup], "backup.zip")]))
    .reduce((result, item) => item.definition.replace(result, item.value), { language: "es" });
  assert.deepEqual(spanishRestore, data);
});

test("imports old ZIP backups containing language without changing the current language", async () => {
  const zip = await JSZip.loadAsync(await (await createBackupZip(JSZip, data)).arrayBuffer());
  zip.file("language.csv", "Language\r\nes\r\n");
  const legacyZip = new File([await zip.generateAsync({ type: "uint8array" })], "backup.zip");
  const parsed = await parseBackupFiles(JSZip, [legacyZip]);
  const restored = parsed.reduce(
    (result, item) => item.definition.replace(result, item.value),
    { language: "en" },
  );
  assert.deepEqual(restored, { ...data, language: "en" });
});

test("imports old CSV files together or individually", async () => {
  const files = [
    new File(["StudentName\r\nAna\r\n"], "students.csv"),
    new File(["Language\r\nes\r\n"], "language.csv"),
  ];
  const parsed = await parseBackupFiles(JSZip, files);
  assert.deepEqual(parsed.map((item) => item.name), ["students.csv", "language.csv"]);
  assert.deepEqual(parsed[0].value, ["Ana"]);
  assert.equal(parsed[1].value, "es");
  assert.equal((await parseBackupFiles(JSZip, [files[0]])).length, 1);
  assert.equal(parsed[1].definition.replace({ language: "en" }, parsed[1].value).language, "es");
});

test("rejects incomplete or invalid backups before any import", async () => {
  const zip = new JSZip();
  zip.file("students.csv", "StudentName\r\nAna\r\n");
  const incomplete = await zip.generateAsync({ type: "uint8array" });
  await assert.rejects(
    parseBackupFiles(JSZip, [new File([incomplete], "backup.zip")]),
    /must contain students.csv/,
  );
  zip.file("attendance.csv", "Date,StudentName,Status\r\n");
  zip.file("payments.csv", "Month,StudentName,Status\r\n");
  zip.file("language.csv", "Language\r\ninvalid\r\n");
  await assert.rejects(
    parseBackupFiles(JSZip, [
      new File([await zip.generateAsync({ type: "uint8array" })], "backup.zip"),
    ]),
    /language CSV/,
  );
  await assert.rejects(
    parseBackupFiles(JSZip, [
      new File(["StudentName\r\nAna\r\n"], "students.csv"),
      new File(["Language\r\ninvalid\r\n"], "language.csv"),
    ]),
    /language CSV/,
  );
  await assert.rejects(
    parseBackupFiles(JSZip, [
      new File(["StudentName\r\nAna\r\n"], "students.csv"),
      new File(["StudentName\r\nBob\r\n"], "students.csv"),
    ]),
    /Duplicate backup file/,
  );
});
