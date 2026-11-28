# ADR 0001: Check passwords entirely in the browser, with no back-end

- Status: Accepted
- Date: 2026-11-10

## Context
The whole point of a strength checker is that people type real passwords into it. If those passwords
travel over the network or land in a log file, the tool creates the very risk it is meant to reduce.
Security (confidentiality) is the main quality attribute of this project, and the charter says no
custom back-end is required.

## Options considered
1. **Server-side analysis** (send the password to an API that scores it). Easy to update the word list,
   but the password leaves the device, and we would have to trust TLS, the server and its logs.
2. **Third-party breach API** such as Have I Been Pwned's k-anonymity range API. Only a 5-character hash
   prefix is sent, which is good, but it is still a network call per password and adds an outside dependency.
3. **Everything in the browser** with a bundled blocklist.

## Decision
Option 3. All analysis runs in JavaScript on the user's device. The blocklist ships with the app.
The page's Content-Security-Policy sets `connect-src 'none'`, so even a bug or injected script cannot open
a network connection.

## Consequences
- Good: the password never leaves the device; this can be checked by watching network traffic (see the report, S1).
- Good: works offline once loaded and is cheap to host on GitHub Pages.
- Bad: the blocklist is small (a few hundred entries) compared with real breach corpora of millions,
  so some breached passwords are not detected.
- Bad: updating the list needs a new deploy.
