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

test("ZIP backup contains four CSV files and restores their values", async () => {
  const blob = await createBackupZip(JSZip, data);
  const zip = await JSZip.loadAsync(await blob.arrayBuffer());
  assert.deepEqual(Object.keys(zip.files).sort(), [
    "attendance.csv", "language.csv", "payments.csv", "students.csv",
  ]);
  const files = [new File([blob], "backup.zip")];
  const parsed = await parseBackupFiles(JSZip, files);
  const restored = parsed.reduce(
    (result, item) => item.definition.replace(result, item.value),
    {},
  );
  assert.deepEqual(restored, data);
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
});

test("rejects incomplete or invalid backups before any import", async () => {
  const zip = new JSZip();
  zip.file("students.csv", "StudentName\r\nAna\r\n");
  const incomplete = await zip.generateAsync({ type: "uint8array" });
  await assert.rejects(
    parseBackupFiles(JSZip, [new File([incomplete], "backup.zip")]),
    /must contain exactly/,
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
