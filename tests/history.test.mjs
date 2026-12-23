import assert from "node:assert/strict";
import test from "node:test";

globalThis.document = { querySelector: () => null };
globalThis.window = { localStorage: { getItem: () => null } };

const { mergePaymentChanges } = await import("../app.mjs");

test("editing historical payments preserves other students and months", () => {
  const records = [
    { month: "2025-12", studentName: "Ana", status: "Unpaid" },
    { month: "2025-12", studentName: "Former Student", status: "Paid" },
    { month: "2025-11", studentName: "Ana", status: "Paid" },
  ];
  assert.deepEqual(mergePaymentChanges(records, "2025-12", { ana: "Paid" }), [
    { month: "2025-12", studentName: "Former Student", status: "Paid" },
    { month: "2025-11", studentName: "Ana", status: "Paid" },
    { month: "2025-12", studentName: "ana", status: "Paid" },
  ]);
  assert.equal(records[0].status, "Unpaid");
});
