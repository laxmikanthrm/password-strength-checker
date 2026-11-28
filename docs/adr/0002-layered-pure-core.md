# ADR 0002: Split the code into a pure core, a view layer and a controller

- Status: Accepted
- Date: 2026-11-14

## Context
Security claims need evidence, and evidence is easier to get when the risky logic is small and testable.
We also want one clear place where the page is changed, so we can be sure user input is never turned into HTML.

## Options considered
1. **One script file** (like many small demos). Fast to write, but DOM code, scoring and timers get mixed,
   and the scoring can only be tested through the browser.
2. **A framework (React)**. Escapes output by default, but adds a build step and many dependencies
   for a single-screen tool.
3. **Plain ES modules in three layers**: `core/` (pure functions, no DOM, network or storage),
   `ui/view.js` (the only module that writes to the page, using `textContent`), and `main.js` (wires events
   and timers).

## Decision
Option 3.

## Consequences
- Good: `core/` runs unchanged in Node, so `node --test` covers it (98% line coverage, 17 tests).
- Good: a reviewer only needs to read `view.js` to confirm there is no `innerHTML` with user data.
- Good: zero runtime dependencies means zero supply-chain risk from npm packages.
- Bad: ES modules do not load from `file://`, so running locally needs a tiny static server
  (`python3 -m http.server`).
