# ADR 0003: Generate passwords with the Web Crypto random source and rejection sampling

- Status: Accepted
- Date: 2026-11-17

## Context
The app suggests new passwords. If the random numbers behind them are predictable, the passwords are too,
no matter how long they look.

## Options considered
1. **`Math.random()`**. Simple, but not designed for secrets; its internal state can be recovered
   from a few outputs in some engines.
2. **`crypto.getRandomValues()` with `value % n`**. Secure source, but the modulo step slightly favours
   some characters (modulo bias).
3. **`crypto.getRandomValues()` with rejection sampling**: throw away values above the largest multiple
   of `n` and draw again, then shuffle with Fisher–Yates using the same source.

## Decision
Option 3. Look-alike characters (l, 1, I, O, 0) are left out so a generated password can be typed by hand.

## Consequences
- Good: each character is uniformly random; a chi-square test over 60,000 draws passes (see report, S4).
- Good: a unit test fails the build if `Math.random(` ever appears in the generator.
- Bad: leaving out look-alike characters shrinks the alphabet a little (about 0.1 bits per character),
  which we accept for usability.
