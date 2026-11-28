// Password generator using the browser's cryptographically secure random numbers.
// The ordinary JavaScript random function is never used here: it is predictable and not meant for secrets.

export const SETS = {
  lower: "abcdefghijkmnopqrstuvwxyz", // no "l" to avoid mixing up l / 1
  upper: "ABCDEFGHJKLMNPQRSTUVWXYZ", // no "I" or "O"
  digit: "23456789", // no 0 or 1
  symbol: "!@#$%^&*-_=+?",
};

// Uniform random integer in [0, max) using rejection sampling to avoid modulo bias
export function randomInt(max, cryptoObj = globalThis.crypto) {
  if (!Number.isInteger(max) || max <= 0 || max > 2 ** 32) throw new RangeError("bad max");
  const limit = Math.floor(2 ** 32 / max) * max;
  const buf = new Uint32Array(1);
  for (;;) {
    cryptoObj.getRandomValues(buf);
    if (buf[0] < limit) return buf[0] % max;
  }
}

export function generatePassword(length = 16, options = {}, cryptoObj = globalThis.crypto) {
  const use = { lower: true, upper: true, digit: true, symbol: true, ...options };
  const groups = Object.keys(SETS).filter((k) => use[k]).map((k) => SETS[k]);
  if (groups.length === 0) throw new Error("Choose at least one character type");
  const len = Math.max(groups.length, Math.min(64, Math.floor(length)));
  const all = groups.join("");

  // One character from each chosen group, then fill the rest from all of them
  const chars = groups.map((g) => g[randomInt(g.length, cryptoObj)]);
  while (chars.length < len) chars.push(all[randomInt(all.length, cryptoObj)]);

  // Fisher-Yates shuffle so the guaranteed characters are not always at the start
  for (let i = chars.length - 1; i > 0; i--) {
    const j = randomInt(i + 1, cryptoObj);
    [chars[i], chars[j]] = [chars[j], chars[i]];
  }
  return chars.join("");
}
