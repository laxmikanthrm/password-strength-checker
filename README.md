# Password Strength Checker

A small web app that tells you how strong a password is, explains why, and can generate a strong one.
Everything happens in your browser. The password is never sent anywhere and never saved.

Built for the **CMPS 570 Software Architecture** final project. Main quality attribute: **Security**.

- **Live app:** https://laxmikanthrm.github.io/password-strength-checker/
- **Report (PDF):** submitted separately on the course site
- **Decisions:** [`docs/adr/`](docs/adr/)

![Screenshot](screenshot.png)

## What it does

- Live strength meter (Very weak → Very strong) as you type
- Estimated strength in bits and time to guess, both online (rate-limited) and offline (leaked hash)
- Checklist based on NIST SP 800-63B Rev. 4: minimum 8 characters, 15 recommended, not a common
  password, no obvious patterns
- Catches common passwords even with leetspeak or numbers added (`P@ssw0rd`, `Password123!`)
- Plain-language problems and tips
- Show / hide button
- Generator using `crypto.getRandomValues` (length 8–64, choose character types), plus Copy and Clear
- Security extras: clipboard wiped 30 s after copying, field cleared after 2 minutes idle,
  input capped at 128 characters
- Works on desktop and phone, and with the keyboard and screen readers

## How to run it

The live link above needs nothing installed. To run it on your own computer:

```bash
git clone https://github.com/laxmikanthrm/password-strength-checker.git
cd password-strength-checker
python3 -m http.server 8000      # or: npx serve
# open http://localhost:8000
```

(Opening `index.html` straight from the file system will not work, because browsers block
ES modules loaded from `file://`.)

### Tests

```bash
npm test                 # 17 unit tests for the core modules (Node 20+, no installs)
npm run coverage         # with a coverage report (about 98% of lines)
pip install playwright && playwright install chromium
python3 tests/browser_check.py http://localhost:8000/   # browser security checks -> tests/evidence.json
```

## Architecture in one paragraph

It is a static single-page app with no back-end, made of plain ES modules in three layers. The
**core** (`src/core/`) holds pure functions: `analyzer.js` estimates guessing entropy and builds the
checklist, `blocklist.js` holds the bundled list of common passwords, and `generator.js` makes random
passwords with the Web Crypto API. The core has no access to the page, the network or storage, so it
can be tested in Node. The **view** (`src/ui/view.js`) is the only module that changes the page, and it
only uses `textContent`, so typed text can never become HTML. The **controller** (`src/main.js`) wires
events and the security timers together. A strict Content-Security-Policy (`connect-src 'none'`,
scripts from the same origin only) backs this up at the browser level. The site is deployed as static
files on GitHub Pages.

```
index.html, style.css
src/
  main.js            controller: events, timers
  ui/view.js         view: the only DOM writer
  core/analyzer.js   entropy, patterns, score
  core/blocklist.js  common passwords (bundled)
  core/generator.js  secure random generator
tests/               unit tests + browser evidence script
docs/adr/            architecture decision records
docs/img/            diagrams and screenshots
```

## Tools and AI assistants used

- Visual Studio Code, Git, GitHub and GitHub Pages
- Node.js built-in test runner, Playwright (browser checks), Python matplotlib (diagrams)
- NIST SP 800-63B Rev. 4 for the password rules
- Claude (Anthropic) helped write and test the code and draft the documentation.
  I reviewed all of it and can explain how each part works.
