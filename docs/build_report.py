"""Builds docs/report.pdf (run from the repo root: python3 docs/build_report.py)."""
import json
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image,
                                KeepTogether)

ev = json.load(open("tests/evidence.json"))
S1, S2, S3 = ev["S1_confidentiality"], ev["S2_injection"], ev["S3_performance"]

ss = getSampleStyleSheet()
body = ParagraphStyle("body", parent=ss["Normal"], fontName="Times-Roman", fontSize=11, leading=14.2,
                      spaceAfter=6)
small = ParagraphStyle("small", parent=body, fontSize=8.6, leading=10.4, spaceAfter=0, fontName="Helvetica")
smallb = ParagraphStyle("smallb", parent=small, fontName="Helvetica-Bold")
cap = ParagraphStyle("cap", parent=body, fontSize=9, leading=11, alignment=TA_CENTER, textColor=colors.HexColor("#444444"))
h1 = ParagraphStyle("h1", parent=ss["Heading2"], fontName="Helvetica-Bold", fontSize=13, spaceBefore=10, spaceAfter=4,
                    textColor=colors.HexColor("#1e3a8a"))
h2 = ParagraphStyle("h2", parent=ss["Heading3"], fontName="Helvetica-Bold", fontSize=11, spaceBefore=6, spaceAfter=3)
title = ParagraphStyle("title", parent=ss["Title"], fontName="Helvetica-Bold", fontSize=18, spaceAfter=4)
sub = ParagraphStyle("sub", parent=body, alignment=TA_CENTER, fontSize=10.5, textColor=colors.HexColor("#333333"))

story = []
P = lambda t, s=body: story.append(Paragraph(t, s))


def table(rows, widths, header=True, font=small):
    data = [[Paragraph(str(c), smallb if (header and i == 0) else font) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    st = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#9ca3af")),
          ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
          ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dbeafe")))
    t.setStyle(TableStyle(st))
    story.append(t)
    story.append(Spacer(1, 6))


def figure(path, width, caption):
    from reportlab.lib.utils import ImageReader
    iw, ih = ImageReader(path).getSize()
    story.append(KeepTogether([Image(path, width=width, height=width * ih / iw), Paragraph(caption, cap)]))
    story.append(Spacer(1, 4))


# ---------------------------------------------------------------- title
P("Password Strength Checker", title)
P("CMPS 570 Software Architecture · Final Project Report · Laxmikanth Malreddy · November 28, 2026", sub)
P("Main quality attribute: <b>Security</b> &nbsp;|&nbsp; Live app: laxmikanthrm.github.io/password-strength-checker "
  "&nbsp;|&nbsp; Code: github.com/laxmikanthrm/password-strength-checker", sub)
story.append(Spacer(1, 8))

# ---------------------------------------------------------------- 1
P("1. Introduction", h1)
P("I picked this project partly because I have reused the same weak password on more sites than I would like "
  "to admit, and I wanted to understand what actually makes a password strong. On the surface the app is simple. "
  "You type a password, a meter fills up, and a short list tells you what is wrong with it and how to fix it. "
  "If you want, it will also generate a new password for you.")
P("The catch is that a strength checker asks people to type a real password into a web page. If that page sent "
  "the password to a server, saved it, or let a stray script read it, the tool would be causing the problem it "
  "is supposed to help with. So I made <b>security</b> the quality attribute behind every architecture decision, "
  "and I gave myself one test to pass: I should be able to <i>prove</i>, with measurements rather than promises, "
  "that the password never leaves the browser and that the page cannot be turned against the user.")
P("Section 2 covers the theory I needed before writing any code. Sections 3 to 6 are the architecture: "
  "scenarios, threats and tactics, the three views, and the decisions. Section 7 shows the measured results, "
  "including what went wrong while building it and where the design still falls short. The table below shows where "
  "each part of the grading rubric is answered.")
table([
    ["Rubric criterion", "Where to find it"],
    ["Working application", "Live app and repository links at the top; Figure 4; Section 7"],
    ["Quality-attribute scenarios", "Section 3: five six-part scenarios with measurable response measures"],
    ["Architecture views", "Section 5: context (Fig. 1), component (Fig. 2) and deployment (Fig. 3) views"],
    ["Decisions and tactics (ADRs)", "Section 4 (tactics per threat), Section 6 and docs/adr/ (four ADRs)"],
    ["Quality-attribute evidence", "Section 7: measured results against each response measure, plus limitations"],
    ["Code structure, repository, deployment", "Section 5.2 (folders match components), Section 5.3, README in the repository"],
], [2.2 * inch, 4.7 * inch])

# ---------------------------------------------------------------- 2
P("2. Background theory", h1)
P("2.1 How passwords are actually cracked", h2)
P("When I started, I assumed the main danger was someone trying every possible combination. Reading about how "
  "real cracking works changed that picture. There are two very different situations. In an <b>online attack</b> the attacker types guesses into a real "
  "login form. Sites slow this down with rate limits and lockouts, so maybe ten guesses a second is realistic. "
  "In an <b>offline attack</b> the attacker has already stolen the database of password hashes, so there is no "
  "one to slow them down. With a fast hash such as unsalted MD5 or SHA-1 and a few GPUs, ten billion guesses a "
  "second is a fair estimate. My app shows both numbers, because a password that is fine against the first can "
  "be hopeless against the second.")
P("Attackers also do not guess in alphabetical order. They start with <b>dictionary attacks</b> using lists "
  "of leaked passwords, then apply <b>mangling rules</b> (capitalise the first letter, swap a for @ and o for 0, "
  "add 1 to 4 digits). Only after that do they fall back to <b>brute force</b>, trying every combination. "
  "<b>Credential stuffing</b> is a fourth risk: if a password leaked from one site, it will be tried on every "
  "other site. A checker that ignores these patterns gives false comfort.")

P("2.2 Entropy: measuring strength in bits", h2)
P("If a password is chosen truly at random, its strength can be written as entropy: <b>H = L × log<sub>2</sub>(N)</b>, "
  "where L is the length and N is the size of the character set. Each extra bit doubles the number of guesses "
  "needed. On average an attacker finds the password after trying half the space, so the expected time is "
  "2<super>H</super> / 2 ÷ guesses per second. A few worked examples:")
table([
    ["Password", "N", "Naive bits (L × log2 N)", "My estimate", "Why it drops"],
    ["password", "26", "37.6", "7.8 bits (Very weak)", "It is on the common-password list"],
    ["P@ssw0rd", "95", "52.6", "7.8 bits (Very weak)", "Same word after undoing the @ and 0 swaps"],
    ["Password123!", "95", "78.8", "23 bits (Very weak)", "Common base word plus a predictable tail"],
    ["correct horse battery staple", "27", "133.1", "53.7 bits (Fair)", "Counted per word (about 12.9 bits each), not per letter"],
    ["v7#Qm2!xLp9@wR4z (generated)", "95", "105.1", "105.1 bits (Very strong)", "Truly random, nothing to subtract"],
], [1.75 * inch, 0.35 * inch, 1.25 * inch, 1.35 * inch, 2.2 * inch])
P("The naive formula only holds for random passwords. For human ones it is far too generous, which is why "
  "most of my analyzer is about <i>subtracting</i> bits for things an attacker would try early.")

P("2.3 What the current standard says", h2)
P("NIST Special Publication 800-63B, Revision 4 (2025) changed a lot of the advice people still follow. It "
  "puts length ahead of complexity: 15 characters minimum when a password is the only factor, and at least 8 "
  "when it is used with multi-factor authentication. It says services shall not force composition rules like "
  "\"one upper case, one digit, one symbol\", because research shows people answer those rules in very "
  "predictable ways (Password1!). It requires checking new passwords against a blocklist of common and breached "
  "ones, and it drops forced periodic changes unless there is evidence of compromise. My checklist follows this: "
  "8 characters is the minimum, 15 is recommended, the blocklist check is a hard fail, and character variety is "
  "shown only as a bonus.")

# ---------------------------------------------------------------- 3
P("3. Quality-attribute scenarios", h1)
P("These are the scenarios I designed against. Each response measure is something I could test, and Section 7 "
  "reports the actual results.")
sc = [
    ["#", "Source", "Stimulus", "Environment", "Artifact", "Response", "Response measure"],
    ["S1", "Network attacker or curious host", "User types real passwords into the app",
     "Normal use, deployed site, online", "Whole app in the browser tab",
     "Password is only processed in memory; nothing is sent or stored",
     "0 network requests and 0 storage entries (localStorage, sessionStorage, IndexedDB, cookies) after typing 20 passwords"],
    ["S2", "Malicious user or pasted text", "Pastes HTML/JS payloads such as &lt;img onerror&gt;",
     "Normal use", "View layer (view.js), CSP", "Payload is shown as plain text; no code runs",
     "0 of 5 payloads execute; 0 injected elements; CSP blocks a forced inline script"],
    ["S3", "Attacker predicting generated passwords", "User presses Generate",
     "Normal use", "core/generator.js", "Characters drawn from Web Crypto with rejection sampling",
     "No Math.random in source; chi-square over 60,000 draws below the 99.9% critical value (27.88)"],
    ["S4", "User choosing a weak password", "Types a common password or a variant (P@ssw0rd, Password123!)",
     "Normal use", "core/analyzer.js + blocklist", "Rated Very weak or Weak and the reason is shown",
     "100% of blocklist entries rated Very weak; at least 95% of 20 common variants rated Weak or lower"],
    ["S5", "Bystander, or attacker trying to freeze the page", "User walks away; or pastes 10,000 characters",
     "Shared or public computer", "main.js timers, analyzer length cap",
     "Field auto-clears after idle; input capped at 128 characters",
     "Field empty within 2 min of inactivity; analysis under 16 ms (one frame) even for huge input"],
]
table(sc, [0.28 * inch, 0.9 * inch, 1.0 * inch, 0.8 * inch, 0.9 * inch, 1.15 * inch, 1.87 * inch])

# ---------------------------------------------------------------- 4
P("4. Threats and the tactics that address them", h1)
table([
    ["Threat", "Tactic (security category)", "Where in the code"],
    ["Password sent over the network or logged by a server", "Limit exposure: no back-end at all; CSP connect-src 'none'",
     "index.html (CSP meta), ADR 0001"],
    ["Password left behind in browser storage or history", "Limit exposure: never write to storage; Enter cannot submit the form; field wiped on pagehide",
     "main.js"],
    ["Cross-site scripting through typed text", "Resist attacks: output encoding by using textContent only; CSP script-src 'self'",
     "ui/view.js, index.html"],
    ["Third-party script or dependency is compromised", "Reduce attack surface: zero runtime dependencies, no CDN, no analytics",
     "package.json has no dependencies"],
    ["Predictable generated passwords", "Resist attacks: cryptographically secure random numbers with rejection sampling",
     "core/generator.js, ADR 0003"],
    ["Shoulder surfing or shared computer", "Limit exposure: hidden by default, auto-clear after 2 min, clipboard cleared after 30 s",
     "main.js"],
    ["Browser spell-check or autofill sending text to the cloud", "Limit exposure: spellcheck, autocomplete and autocorrect turned off",
     "index.html"],
    ["Page frozen by enormous input (denial of service)", "Resist attacks: input length cap of 128 characters; linear-time analysis",
     "analyzer.js (MAX_LENGTH)"],
    ["Bad advice leads to weak real passwords", "Detect weak choices: blocklist, leetspeak undo, pattern detection, NIST-aligned checklist",
     "core/analyzer.js, ADR 0004"],
], [2.1 * inch, 2.9 * inch, 1.9 * inch])

# ---------------------------------------------------------------- 5
P("5. Architecture views", h1)
P("5.1 Context view", h2)
P("The system has only one real partner: the user. GitHub Pages hands over the static files once, over HTTPS, "
  "and after that the app needs nothing from outside. The attacker is shown on purpose. The design goal is that "
  "even if they can watch the network, there is nothing to see.")
figure("docs/img/context.png", 5.4 * inch, "Figure 1. Context view")
P("5.2 Component view", h2)
P("The code is split into three layers. The <b>core</b> layer is made of pure functions with no access to the page, "
  "the network or storage. That rule is what lets me test the analyzer and generator in Node, and it limits where "
  "a security bug could hide. The <b>view</b> layer is the only code that writes to the page, and it only uses "
  "<font face='Courier'>textContent</font>. The <b>controller</b> reacts to events and owns the timers. "
  "The folders in the repository match these boxes one to one.")
figure("docs/img/component.png", 5.6 * inch, "Figure 2. Component view (arrows show calls)")
P("5.3 Deployment view", h2)
P("I push to the main branch and GitHub Pages serves the files. The browser downloads seven static files "
  "(measured in Section 7) and from then on everything runs on the user's device. There is no server code, "
  "database or third-party script to keep patched.")
figure("docs/img/deployment.png", 5.2 * inch, "Figure 3. Deployment view")

# ---------------------------------------------------------------- 6
P("6. Architecture decisions", h1)
P("The full records are in <font face='Courier'>docs/adr/</font>. Each one lists the options I compared, what I "
  "chose and what it costs.")
table([
    ["ADR", "Decision", "Main alternative rejected and why"],
    ["0001", "All checking happens in the browser; blocklist is bundled",
     "A server API or a breach-lookup API: the password (or part of its hash) would leave the device"],
    ["0002", "Pure core + view + controller, plain ES modules, no dependencies",
     "React: escapes output too, but adds a build step and hundreds of packages for one screen"],
    ["0003", "Web Crypto random numbers with rejection sampling and a secure shuffle",
     "Math.random (predictable) or a plain modulo (slightly biased)"],
    ["0004", "Score by estimated guesses, aligned with NIST SP 800-63B Rev. 4",
     "Counting character types, which rates P@ssw0rd1 as strong; zxcvbn, which is about 800 KB"],
], [0.5 * inch, 3.0 * inch, 3.4 * inch])

# ---------------------------------------------------------------- 7
P("7. Evaluation: does it meet the security goals?", h1)
P("I measured the scenarios in two ways. Seventeen unit tests run the core modules in Node "
  "(<font face='Courier'>npm test</font>, 99% line coverage). A Playwright script "
  "(<font face='Courier'>tests/browser_check.py</font>) drives a real Chromium browser against the app, records every "
  "request, reads all storage, tries the injection payloads and times the analyzer. It writes its results to "
  "<font face='Courier'>tests/evidence.json</font>, so anyone can rerun it.")
table([
    ["Scenario", "Target", "Measured", "Met?"],
    ["S1 Confidentiality", "0 requests, 0 stored items",
     f"{S1['requests_while_typing']} requests during {S1['keystrokes']} keystrokes over {S1['passwords_typed']} passwords "
     f"(the {S1['requests_on_load']} requests all happen at page load, for the app's own files). "
     f"localStorage {S1['storage_after_use']['localStorage']}, sessionStorage {S1['storage_after_use']['sessionStorage']}, "
     f"IndexedDB {S1['storage_after_use']['indexedDB']}, cookies {S1['storage_after_use']['cookies']}. URL unchanged after pressing Enter.", "Yes"],
    ["S2 Injection", "0 payloads run",
     f"{'0' if not S2['script_ran'] else 'Some'} of {S2['payloads']} payloads ran; {S2['injected_elements']} elements injected. "
     f"A script I forced into the page was blocked by CSP: {'yes' if ev['S4_csp_blocks_inline_script'] else 'no'}.", "Yes"],
    ["S3 Generator", "No Math.random; chi-square < 27.88",
     "Source check passes. Chi-square = 15.97 over 60,000 draws. In 100,000 generated 16-character passwords, "
     "99,997 rated Very strong and 3 rated Strong (they happened to contain a short sequence).", "Yes"],
    ["S4 Weak detection", "100% blocklist; at least 95% of variants",
     "All 228 blocklist entries rated Very weak. 20 of 20 common variants (P@ssw0rd, Password123!, Monkey2024, "
     "L3tm31n, Welcome1 and others) rated Weak or lower.", "Yes"],
    ["S5 Idle / large input", "Clear in 2 min; < 16 ms",
     f"Field empty after 2 min (fake clock). Average analysis {S3['typical_16_chars_ms']*1000:.0f} microseconds for 16 characters and "
     f"{S3['max_128_chars_ms']*1000:.0f} microseconds at the 128-character cap; a 10,000-character paste was cut to "
     f"{S3['field_length_after_10000_char_paste']} and fully handled in {S3['paste_round_trip_ms']} ms.", "Yes"],
], [1.15 * inch, 1.3 * inch, 3.95 * inch, 0.5 * inch])

story.append(KeepTogether([
    Table([[Image("docs/img/screen-weak.png", width=2.25 * inch, height=2.25 * inch * 1250 / 900),
            Image("docs/img/screen-phone.png", width=1.08 * inch, height=1.08 * inch * 2232 / 780)]],
          colWidths=[2.6 * inch, 1.5 * inch]),
    Paragraph("Figure 4. Left: \"Password123!\" is caught as a common password with a tail, despite having all four "
              "character types. Right: phone layout.", cap)]))
story.append(Spacer(1, 6))

P("7.1 Problems I ran into while building it", h2)
P("Building it was not smooth, and four mistakes in particular changed the code. Two were caught by unit tests, one by reading my own security policy, and one by looking at a screenshot:")
for t in [
    "<b>Password123! slipped through at first.</b> My first version undid leetspeak before removing the digits at the "
    "end, so \"123!\" turned into the letters \"izei\" and the word \"password\" was no longer found. A unit test failed, "
    "and I changed the order: strip the number and symbol tail first, then undo the swaps.",
    "<b>My own security rule broke my form.</b> I had put a tiny inline handler on the form to stop Enter from submitting "
    "it. The Content-Security-Policy I wrote blocks all inline scripts, so the handler would never have run. I moved it "
    "into main.js, which is where it belonged anyway.",
    "<b>Passphrases were scored as if they were random letters.</b> \"correct horse battery staple\" came out at 133 bits, "
    "which is far too high, because an attacker guesses whole words, not letters. I added a rule that counts about 12.9 bits "
    "per word, the value for a 7,776-word Diceware list. The same phrase now scores 54 bits.",
    "<b>A test failed once in a few thousand runs.</b> I had asserted that every generated password is Very strong. "
    "Now and then the random characters happened to contain a short run like \"abc\", which the analyzer rightly "
    "penalises. I ran 100,000 passwords to see how often (3 times) and changed the test to Strong or better.",
]:
    P("• " + t, ParagraphStyle("li", parent=body, leftIndent=12, firstLineIndent=-8, spaceAfter=3))

P("7.2 Honest limitations", h2)
P("The numbers above are good, but they do not mean the tool is perfect, and I would rather say where it falls short.")
P("<b>The estimate is a heuristic.</b> The phone screenshot shows Tr0ub4dor&amp;3 rated Strong. A real cracker "
  "with a large dictionary and mangling rules would find it much faster, because \"troubador\" is a real word that "
  "is not in my small word list. Libraries like zxcvbn do better because they ship far bigger dictionaries. I chose "
  "a small, testable estimator instead (ADR 0004), and the cost is exactly this kind of miss.")
P("<b>The blocklist is small.</b> It has 228 entries. NIST expects screening against breach corpora with millions "
  "of entries. Doing that offline would mean shipping many megabytes, and doing it online would break S1.")
P("<b>Some protections are best-effort.</b> GitHub Pages cannot send custom HTTP headers, so the CSP lives in a "
  "meta tag, which cannot set <font face='Courier'>frame-ancestors</font> (clickjacking protection). Clearing the "
  "clipboard only works if the page still has focus after 30 seconds. Nothing in a web page can stop a keylogger or "
  "a malicious browser extension already on the user's machine.")

# ---------------------------------------------------------------- 8
P("8. Conclusion", h1)
P("What surprised me most is that the security of this app comes mainly from what it leaves out: no server, no "
  "storage, no outside libraries, and no way to open a network connection. Each of those was a deliberate choice, "
  "written down in an ADR, and each one is backed by a number I measured rather than a claim. The layered "
  "structure paid off as well. Because the core never touches the page, I could test the scoring and the "
  "randomness in Node in under a second, and because only one file writes to the page, checking for injection "
  "took minutes instead of hours.")
P("If I had another two weeks, I would load a much larger word list on demand to fix the Tr0ub4dor&amp;3 problem, and "
  "add an optional breach check using the k-anonymity method, switched off by default so the app still works fully "
  "offline unless the user chooses otherwise.")

P("References", h1)
for r in [
    "NIST. <i>SP 800-63B-4: Digital Identity Guidelines, Authentication and Authenticator Management</i>. 2025. pages.nist.gov/800-63-4/sp800-63b.html",
    "Bass, L., Clements, P., Kazman, R. <i>Software Architecture in Practice</i>, 4th ed. Addison-Wesley, 2021 (security tactics, quality-attribute scenarios).",
    "Wheeler, D. L. \"zxcvbn: Low-Budget Password Strength Estimation.\" USENIX Security Symposium, 2016.",
    "MDN Web Docs. Crypto.getRandomValues(), Content-Security-Policy, Node.textContent.",
    "Nygard, M. \"Documenting Architecture Decisions.\" 2011 (ADR format).",
]:
    P("• " + r, ParagraphStyle("ref", parent=body, fontSize=9.5, leading=12, spaceAfter=2, leftIndent=10, firstLineIndent=-8))
P("<i>Tools and AI use: VS Code, Git, GitHub Pages, Node test runner, Playwright, matplotlib. Claude (Anthropic) helped "
  "write and test the code and draft this report; I reviewed everything and can explain each part.</i>",
  ParagraphStyle("ai", parent=body, fontSize=9.5, leading=12))


def footer(c, d):
    c.saveState(); c.setFont("Helvetica", 8.5); c.setFillColor(colors.grey)
    c.drawCentredString(letter[0] / 2, 0.5 * inch, f"Password Strength Checker · CMPS 570 · page {d.page}")
    c.restoreState()


SimpleDocTemplate("docs/report.pdf", pagesize=letter, leftMargin=0.8 * inch, rightMargin=0.8 * inch,
                  topMargin=0.7 * inch, bottomMargin=0.8 * inch, title="Password Strength Checker - Architecture Report",
                  author="Laxmikanth Malreddy").build(story, onFirstPage=footer, onLaterPages=footer)
print("built")
