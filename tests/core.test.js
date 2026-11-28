// Unit tests for the core modules. Run with: npm test  (Node 20+, no packages needed)
import { test } from "node:test";
import assert from "node:assert/strict";
import { analyze, normalise, formatDuration, MAX_LENGTH } from "../src/core/analyzer.js";
import { generatePassword, randomInt, SETS } from "../src/core/generator.js";
import { BLOCKLIST } from "../src/core/blocklist.js";

test("empty input gives an empty result", () => {
  const r = analyze("");
  assert.equal(r.length, 0);
  assert.equal(r.bits, 0);
  assert.equal(r.label, "");
});

test("every blocklisted password is rated Very weak", () => {
  for (const pw of BLOCKLIST) assert.equal(analyze(pw).score, 0, pw);
});

test("leetspeak versions of common passwords are caught", () => {
  assert.equal(normalise("P@ssw0rd"), "password");
  for (const pw of ["P@ssw0rd", "Pa$$word", "Passw0rd", "Qwerty", "L3tm31n"]) {
    assert.equal(analyze(pw).score, 0, pw);
  }
});

test("common password with digits added stays weak", () => {
  for (const pw of ["Password123!", "monkey2024", "Dragon!!7"]) {
    assert.ok(analyze(pw).score <= 1, pw);
    assert.equal(analyze(pw).checks.find((c) => c.id === "not-common").passed, false, pw);
  }
});

test("short passwords never score above Weak", () => {
  assert.ok(analyze("x7#Kq!").score <= 1);
});

test("patterns lower the estimate", () => {
  assert.ok(analyze("aaaaaaaaaaaa").bits < analyze("aqzmwpxnrtvb").bits);
  assert.ok(analyze("abcdefgh1234").bits < analyze("hqzwbmtk7392").bits);
  assert.ok(analyze("Tq9x1987").bits < analyze("Tq9x8z4m").bits);
});

test("long random passwords are Very strong", () => {
  assert.equal(analyze("v7#Qm2!xLp9@wR4z").score, 4);
});

test("passphrases are scored by word count", () => {
  assert.equal(analyze("tangerine marble oxygen kettle").score, 2); // ~54 bits
  assert.ok(analyze("tangerine marble oxygen kettle violin harbor").score >= 3); // ~80 bits
  assert.ok(analyze("tangerine marble oxygen kettle violin harbor").checks.every((c) => c.id === "variety" || c.passed));
});

test("input longer than the limit is cut off and flagged", () => {
  const r = analyze("a".repeat(10000));
  assert.equal(r.length, MAX_LENGTH);
  assert.equal(r.truncated, true);
});

test("HTML-looking input is treated as plain text", () => {
  const r = analyze('<img src=x onerror="alert(1)">');
  assert.ok(r.length > 0);
  // the result holds only strings and numbers; nothing is evaluated
  assert.equal(typeof r.label, "string");
});

test("formatDuration gives readable text", () => {
  assert.equal(formatDuration(0.5), "less than a second");
  assert.equal(formatDuration(90), "1 minute");
  assert.equal(formatDuration(7200), "2 hours");
  assert.match(formatDuration(1e12), /centuries/);
  assert.equal(formatDuration(Infinity), "longer than the age of the universe");
});

test("generator respects length and uses every chosen character type", () => {
  for (let i = 0; i < 500; i++) {
    const pw = generatePassword(16);
    assert.equal(pw.length, 16);
    for (const set of Object.values(SETS)) assert.ok([...pw].some((c) => set.includes(c)));
  }
  assert.equal(generatePassword(4, { upper: false, symbol: false }).length, 4);
  assert.ok(/^[a-z]+$/.test(generatePassword(20, { upper: false, digit: false, symbol: false }).replace(/[^a-z]/g, "")));
});

test("generator rejects an empty character choice", () => {
  assert.throws(() => generatePassword(16, { lower: false, upper: false, digit: false, symbol: false }));
});

test("generated passwords are rated Strong or better", () => {
  for (let i = 0; i < 2000; i++) assert.ok(analyze(generatePassword(16)).score >= 3);
});

test("randomInt is unbiased (chi-square over 60,000 draws)", () => {
  const k = 10;
  const n = 60000;
  const counts = new Array(k).fill(0);
  for (let i = 0; i < n; i++) counts[randomInt(k)]++;
  const expected = n / k;
  const chi = counts.reduce((s, c) => s + (c - expected) ** 2 / expected, 0);
  assert.ok(chi < 27.88, `chi-square ${chi}`); // 99.9% critical value for 9 degrees of freedom
});

test("randomInt validates its argument", () => {
  assert.throws(() => randomInt(0));
  assert.throws(() => randomInt(1.5));
});

test("generator source never uses Math.random", async () => {
  const { readFile } = await import("node:fs/promises");
  const src = await readFile(new URL("../src/core/generator.js", import.meta.url), "utf8");
  assert.ok(!/Math\.random\s*\(/.test(src));
});
