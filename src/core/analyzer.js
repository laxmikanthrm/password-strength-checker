// Password analyzer: a pure module with no DOM, network or storage access.
// It only reads its input and returns a result object, which makes it easy to test.
import { BLOCKLIST, COMMON_WORDS } from "./blocklist.js";

export const MAX_LENGTH = 128; // longer input is cut off (limits work per keystroke)

// Guess rates used for the crack-time estimate
export const ONLINE_RATE = 10; // guesses per second against a rate-limited login form
export const OFFLINE_RATE = 1e10; // guesses per second against a leaked fast hash on GPUs

const LEET = { "@": "a", "4": "a", "8": "b", "3": "e", "1": "i", "!": "i", "0": "o", "$": "s", "5": "s", "7": "t", "+": "t", "2": "z" };
const KEYBOARD_ROWS = ["qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890"];
const ALPHABET = "abcdefghijklmnopqrstuvwxyz";
const DIGITS = "0123456789";

export const LEVELS = ["Very weak", "Weak", "Fair", "Strong", "Very strong"];

// Undo common letter-for-symbol swaps so "P@ssw0rd" is seen as "password"
export function normalise(pw) {
  return pw.toLowerCase().split("").map((c) => LEET[c] || c).join("");
}

export function charClasses(pw) {
  return {
    lower: /[a-z]/.test(pw),
    upper: /[A-Z]/.test(pw),
    digit: /[0-9]/.test(pw),
    symbol: /[^A-Za-z0-9\s]/.test(pw) && /[\x21-\x7e]/.test(pw),
    space: /\s/.test(pw),
    other: /[^\x00-\x7f]/.test(pw),
  };
}

export function poolSize(c) {
  let size = 0;
  if (c.lower) size += 26;
  if (c.upper) size += 26;
  if (c.digit) size += 10;
  if (c.symbol) size += 33;
  if (c.space) size += 1;
  if (c.other) size += 100;
  return size;
}

// Runs like "aaaa": every character after the second adds almost nothing
function repeatedRuns(pw) {
  let extra = 0;
  for (let i = 2; i < pw.length; i++) {
    if (pw[i] === pw[i - 1] && pw[i] === pw[i - 2]) extra++;
  }
  return extra;
}

// Sequences like "abcd", "4321" or "qwer": count characters after the first two
function sequenceChars(pw) {
  const lower = pw.toLowerCase();
  const sources = [ALPHABET, DIGITS, ...KEYBOARD_ROWS];
  let extra = 0;
  let run = 1;
  for (let i = 1; i < lower.length; i++) {
    const a = lower[i - 1];
    const b = lower[i];
    const step = sources.some((s) => {
      const ia = s.indexOf(a);
      const ib = s.indexOf(b);
      return ia !== -1 && ib !== -1 && Math.abs(ia - ib) === 1;
    });
    run = step ? run + 1 : 1;
    if (run >= 3) extra++;
  }
  return extra;
}

// Finds the longest common word inside the normalised password
function findWord(norm) {
  let best = "";
  for (const w of COMMON_WORDS) {
    if (w.length > best.length && norm.includes(w)) best = w;
  }
  return best;
}

export function crackSeconds(bits, rate) {
  // On average an attacker finds it after trying half of the possibilities
  return Math.pow(2, bits) / 2 / rate;
}

export function formatDuration(seconds) {
  if (!isFinite(seconds) || seconds > 1e15 * 31557600) return "longer than the age of the universe";
  if (seconds < 1) return "less than a second";
  const units = [
    ["century", 3155760000],
    ["year", 31557600],
    ["month", 2629800],
    ["day", 86400],
    ["hour", 3600],
    ["minute", 60],
    ["second", 1],
  ];
  for (const [name, size] of units) {
    if (seconds >= size) {
      const n = Math.floor(seconds / size);
      if (name === "century") {
        const label = n === 1 ? "century" : "centuries";
        return n >= 1e6 ? `${n.toExponential(1)} ${label}` : `${n.toLocaleString("en-US")} ${label}`;
      }
      return `${n} ${name}${n === 1 ? "" : "s"}`;
    }
  }
  return "less than a second";
}

export function analyze(input) {
  const pw = String(input ?? "").slice(0, MAX_LENGTH);
  const length = [...pw].length;
  const classes = charClasses(pw);
  const pool = poolSize(classes);
  const bitsPerChar = pool > 0 ? Math.log2(pool) : 0;
  const rawBits = length * bitsPerChar;

  const norm = normalise(pw);
  // Drop number/symbol tails before undoing swaps, so "Password123!" becomes "password"
  const stripped = normalise(pw.toLowerCase().replace(/[^a-z]+$/, "").replace(/^[^a-z]+/, ""));
  const problems = [];
  let bits = rawBits;

  const exactCommon = length > 0 && (BLOCKLIST.has(pw.toLowerCase()) || BLOCKLIST.has(norm));
  const baseCommon = !exactCommon && stripped.length >= 4 && BLOCKLIST.has(stripped);

  if (exactCommon) {
    bits = Math.min(bits, Math.log2(BLOCKLIST.size));
    problems.push("This is one of the most common passwords. Attackers try these first.");
  } else if (baseCommon) {
    // The common word costs about as much as picking it from the list, plus the extra characters
    const extra = length - stripped.length;
    bits = Math.min(bits, Math.log2(BLOCKLIST.size) + extra * Math.log2(43));
    problems.push(`It is built on the common password "${stripped}" with a few characters added.`);
  } else {
    const word = findWord(norm);
    if (word) {
      bits -= Math.max(0, word.length * bitsPerChar - 12);
      problems.push(`It contains the common word "${word}".`);
    }
  }

  // Passphrases ("river candle north seven"): count words, not letters. We assume each
  // word could come from a 7,776-word Diceware list (about 12.9 bits per word).
  const words = pw.trim().split(/[\s\-_.]+/);
  if (words.length >= 3 && words.every((w) => /^[A-Za-z]+$/.test(w))) {
    bits = Math.min(bits, words.length * Math.log2(7776) + 2);
    problems.length = 0; // a word inside a passphrase is expected, not a problem
  }

  const repeats = repeatedRuns(pw);
  if (repeats > 0) {
    bits -= repeats * bitsPerChar;
    problems.push("It repeats the same character several times in a row.");
  }
  const seq = sequenceChars(pw);
  if (seq > 0) {
    bits -= seq * bitsPerChar;
    problems.push("It contains a sequence such as abc, 123 or qwerty.");
  }
  if (/(19|20)\d\d/.test(pw)) {
    bits -= 4 * bitsPerChar - 7; // a year is roughly one of ~130 likely values
    problems.push("It contains a year, which is easy to guess.");
  }

  bits = Math.max(0, Math.round(bits * 10) / 10);
  if (length === 0) bits = 0;

  let score;
  if (bits < 28) score = 0;
  else if (bits < 36) score = 1;
  else if (bits < 60) score = 2;
  else if (bits < 80) score = 3;
  else score = 4;
  if (length < 8) score = Math.min(score, 1);
  if (exactCommon) score = 0;

  const types = ["lower", "upper", "digit", "symbol"].filter((k) => classes[k]).length;
  const checks = [
    { id: "min-length", label: "At least 8 characters (minimum)", passed: length >= 8 },
    { id: "rec-length", label: "At least 15 characters (recommended)", passed: length >= 15 },
    { id: "not-common", label: "Not a common or breached password", passed: length > 0 && !exactCommon && !baseCommon },
    { id: "no-patterns", label: "No repeats, sequences or years", passed: length > 0 && repeats === 0 && seq === 0 && !/(19|20)\d\d/.test(pw) },
    { id: "variety", label: "Uses 3 or more character types (bonus)", passed: types >= 3 },
  ];

  const tips = [];
  if (length < 15) tips.push("Make it longer. Length helps more than anything else; a few random words make a long password that is easy to remember.");
  if (exactCommon || baseCommon) tips.push("Avoid well-known passwords, even with numbers or symbols added.");
  if (repeats || seq) tips.push("Avoid keyboard patterns and repeated characters.");
  if (types < 3 && length < 20) tips.push("Mixing in capitals, digits or symbols adds a little strength, but length matters more.");
  if (length > 0 && tips.length === 0) tips.push("Looks good. Use it for one site only and keep it in a password manager.");

  return {
    length,
    truncated: String(input ?? "").length > MAX_LENGTH,
    classes,
    pool,
    rawBits: Math.round(rawBits * 10) / 10,
    bits,
    score,
    label: length === 0 ? "" : LEVELS[score],
    problems,
    checks,
    tips,
    onlineTime: formatDuration(crackSeconds(bits, ONLINE_RATE)),
    offlineTime: formatDuration(crackSeconds(bits, OFFLINE_RATE)),
  };
}
