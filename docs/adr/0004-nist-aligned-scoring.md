# ADR 0004: Score by estimated guesses, following NIST SP 800-63B Rev. 4, not by "rule ticking"

- Status: Accepted
- Date: 2026-11-19

## Context
Many meters give full marks once a password has an upper-case letter, a digit and a symbol. That rates
`P@ssw0rd1` as strong even though it is near the top of every cracking list. NIST SP 800-63B Rev. 4
(2025) says length matters most, that composition rules should not be imposed, and that passwords
must be screened against a blocklist.

## Options considered
1. **Rule counting** (one point per character type). Easy to explain, but misleading.
2. **zxcvbn library**. Excellent estimates, but about 800 KB and an outside dependency.
3. **Own estimator**: start from length × log2(alphabet size), then subtract for blocklisted bases,
   leetspeak, dictionary words, repeats, sequences and years; score passphrases per word.

## Decision
Option 3, with character variety shown only as a "bonus" item, and 15 characters as the recommended length.

## Consequences
- Good: `Password123!` scores Very weak (23 bits) instead of Strong.
- Good: small and fully tested.
- Bad: it is a heuristic. It over-rates some clever-looking passwords that are not in its small word list
  (for example `Tr0ub4dor&3` scores Strong). This is stated honestly in the report.
