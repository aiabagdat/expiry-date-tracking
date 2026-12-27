import assert from "node:assert/strict";
import { test } from "node:test";
import { REQUIRED, median, summarise } from "./summary.mjs";

function frames(change = () => ({})) {
  const rows = [];
  for (const condition of [...REQUIRED, "combined", "covered"]) {
    for (let number = 0; number < 20; number++) {
      const row = { library: "x", condition, code: `c${number}`, ms: 10,
        read: condition === "covered" ? "" : `c${number}` };
      rows.push({ ...row, ...change(condition, number) });
    }
  }
  return rows;
}

test("median of an even number of values is the middle average", () => {
  assert.equal(median([4, 1, 3, 2]), 2.5);
});

test("18 of 20 passes and 17 of 20 fails", () => {
  const missing = (count) => frames((c, n) => (c === "blur" && n < count ? { read: "" } : {}));
  assert.equal(summarise(missing(2))[0].passed, true);
  assert.equal(summarise(missing(3))[0].passed, false);
});

test("one wrong code fails the library", () => {
  const rows = frames((c, n) => (c === "normal" && n === 0 ? { read: "other" } : {}));
  assert.equal(summarise(rows)[0].wrong, 1);
  assert.equal(summarise(rows)[0].passed, false);
});

test("text returned for a covered code is counted as wrong", () => {
  const rows = frames((c, n) => (c === "covered" && n === 0 ? { read: "c0" } : {}));
  assert.equal(summarise(rows)[0].wrong, 1);
});

test("a median above 300 ms fails", () => {
  assert.equal(summarise(frames(() => ({ ms: 300 })))[0].passed, true);
  assert.equal(summarise(frames(() => ({ ms: 301 })))[0].passed, false);
});
