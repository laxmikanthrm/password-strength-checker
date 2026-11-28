"""Builds the 2-page report docs/report_short.docx. Run from the repo root: python3 docs/build_short.py"""
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches, RGBColor

LIVE = "https://laxmikanthrm.github.io/password-strength-checker/"
REPO = "https://github.com/laxmikanthrm/password-strength-checker"
BLUE = RGBColor(0x1E, 0x3A, 0x8A)

doc = Document()
doc.core_properties.author = "Laxmikanth Malreddy"
doc.core_properties.title = "Password Strength Checker"
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
sec.left_margin = sec.right_margin = Inches(0.7)
sec.top_margin = sec.bottom_margin = Inches(0.6)
TEXT_W = 7.1

st = doc.styles["Normal"]
st.font.name = "Calibri"; st.font.size = Pt(10.5)
st.paragraph_format.space_after = Pt(3); st.paragraph_format.line_spacing = 1.0
for name, size in (("Title", 18), ("Heading 1", 12)):
    h = doc.styles[name]
    h.font.name = "Calibri"; h.font.size = Pt(size); h.font.bold = True; h.font.color.rgb = BLUE
    h.paragraph_format.space_before = Pt(6 if name != "Title" else 0); h.paragraph_format.space_after = Pt(2)
    h.paragraph_format.keep_with_next = True


def link(p, text, url, size=None):
    rid = p.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    hl = OxmlElement("w:hyperlink"); hl.set(qn("r:id"), rid)
    r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "1D4ED8"); rpr.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    if size:
        s = OxmlElement("w:sz"); s.set(qn("w:val"), str(int(size * 2))); rpr.append(s)
    r.append(rpr); t = OxmlElement("w:t"); t.text = text; r.append(t); hl.append(r); p._p.append(hl)


def para(parts, align=None, size=None, after=None):
    """parts: list of str | ('b', str) | ('i', str) | ('link', text, url)"""
    p = doc.add_paragraph()
    if align: p.alignment = align
    if after is not None: p.paragraph_format.space_after = Pt(after)
    for part in parts:
        if isinstance(part, str):
            r = p.add_run(part)
        elif part[0] == "link":
            link(p, part[1], part[2], size); continue
        else:
            r = p.add_run(part[1]); r.bold = part[0] == "b"; r.italic = part[0] == "i"
        if size: r.font.size = Pt(size)
    return p


def shade(cell, fill):
    pr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), fill); pr.append(s)


def table(rows, widths, size=8.5):
    t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER; t.autofit = False
    k = TEXT_W / sum(widths)
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w * k)
    for i, row in enumerate(rows):
        tr = t.rows[i]._tr.get_or_add_trPr(); tr.append(OxmlElement("w:cantSplit"))
        for j, val in enumerate(row):
            c = t.cell(i, j); c.width = Inches(widths[j] * k)
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            r = p.add_run(val); r.font.size = Pt(size); r.bold = i == 0
            if i == 0: shade(c, "DBEAFE")
    return t


def cap(text):
    para([("i", text)], align=WD_ALIGN_PARAGRAPH.CENTER, size=9, after=2)


# ---------------------------------------------------------------- content
doc.add_paragraph("Password Strength Checker", style="Title").alignment = WD_ALIGN_PARAGRAPH.CENTER
para(["CMPS 570 Software Architecture · Laxmikanth Malreddy · November 28, 2026 · Main quality attribute: ", ("b", "Security")],
     align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5, after=0)
para(["Live app: ", ("link", "laxmikanthrm.github.io/password-strength-checker", LIVE), "   ·   Code and ADRs: ",
      ("link", "github.com/laxmikanthrm/password-strength-checker", REPO)], align=WD_ALIGN_PARAGRAPH.CENTER, size=9.5, after=4)

doc.add_heading("1. Overview", level=1)
para(["The app checks a password as you type, explains what is weak about it and can generate a strong one. Because people type "
      "real passwords into it, a leak would make the tool harmful, so ", ("b", "security"), " drives every decision. Scoring follows "
      "NIST SP 800-63B Rev. 4 (2025): length over complexity, a blocklist of common passwords, and leetspeak, sequences and years "
      "counted as weaknesses. So Password123! scores Very weak (23 bits) even though it has all four character types."])

doc.add_heading("2. Quality-attribute scenarios", level=1)
table([
    ["#", "Source", "Stimulus", "Environment", "Artifact", "Response", "Response measure"],
    ["S1", "Network attacker", "User types real passwords", "Deployed, online", "Whole app", "Nothing sent or stored", "0 requests, 0 storage entries after 20 passwords"],
    ["S2", "Malicious paste", "HTML/JS payload in the field", "Normal use", "view.js, CSP", "Shown as text; no code runs", "0 of 5 payloads execute"],
    ["S3", "Attacker guessing output", "User presses Generate", "Normal use", "generator.js", "Web Crypto, rejection sampling", "Chi-square < 27.88 (99.9%); no Math.random"],
    ["S4", "Weak user choice", "Common password or variant", "Normal use", "analyzer.js", "Rated Weak or lower, reason shown", "100% of blocklist; ≥95% of 20 variants"],
    ["S5", "Bystander / huge paste", "Walks away; 10,000 chars", "Shared PC", "main.js, analyzer", "Auto-clear; length cap 128", "Cleared in 2 min; check < 16 ms"],
], [0.3, 1.0, 1.25, 0.85, 0.85, 1.2, 1.65])

doc.add_heading("3. Architecture views", level=1)
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
p.add_run().add_picture("docs/img/context.png", width=Inches(3.3)); p.add_run("  ")
p.add_run().add_picture("docs/img/deployment.png", width=Inches(3.3))
cap("Figure 1. Context view (left): no back end, no API, no database.  Deployment view (right): git push → GitHub Pages → runs in the browser.")
p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
p.add_run().add_picture("docs/img/component.png", width=Inches(4.6))
cap("Figure 2. Component view. Folders in the repository match the boxes.")
para(["The ", ("b", "core"), " (analyzer, blocklist, generator) is pure functions with no access to the page, network or storage, "
      "so it runs and is tested in Node. ", ("b", "ui/view.js"), " is the only module that writes to the page and only uses textContent. ",
      ("b", "main.js"), " wires events and the security timers."])

doc.add_heading("4. Tactics and decisions (ADRs)", level=1)
table([
    ["Threat", "Tactic (Bass et al., 2021)", "Decision record"],
    ["Password sent or logged", "Limit exposure: no back end; CSP connect-src 'none'", "ADR 0001 Browser only, bundled blocklist"],
    ["XSS through typed text", "Resist attacks: textContent only; CSP script-src 'self'", "ADR 0002 Pure core + view + controller, no dependencies"],
    ["Predictable generated passwords", "Resist attacks: crypto.getRandomValues + rejection sampling", "ADR 0003 Secure random generator"],
    ["Bad advice, weak real passwords", "Validate input: blocklist, leetspeak undo, patterns", "ADR 0004 NIST-aligned guess-based scoring"],
    ["Shared computer, huge input", "Limit exposure: hidden by default, 2-min auto-clear, 128-char cap", "Part of ADR 0002 (controller timers)"],
], [1.6, 3.0, 2.5])
para([("i", "Each ADR in docs/adr/ lists the context, the options compared, the decision and its consequences (Nygard, 2011).")], size=9)

doc.add_heading("5. Evidence", level=1)
para(["17 unit tests pass (99% line coverage). A Playwright script drives real Chromium and writes ",
      ("link", "tests/evidence.json", REPO + "/blob/main/tests/evidence.json"), "."], after=2)
table([
    ["Scenario", "Measured", "Met?"],
    ["S1", "0 requests in 268 keystrokes over 20 passwords; localStorage, sessionStorage, IndexedDB, cookies all 0", "Yes"],
    ["S2", "0 of 5 payloads ran; 0 elements injected; CSP blocked a forced inline script", "Yes"],
    ["S3", "Chi-square 15.97 over 60,000 draws; 99,997 of 100,000 generated passwords Very strong", "Yes"],
    ["S4", "228 of 228 blocklist entries Very weak; 20 of 20 variants (P@ssw0rd, Welcome1, …) Weak or lower", "Yes"],
    ["S5", "Field empty after 2 min; 19 µs per check at 128 chars; 10,000-char paste handled in 4 ms", "Yes"],
], [0.7, 5.8, 0.6])

doc.add_heading("6. Limitations and conclusion", level=1)
para(["The estimate is a heuristic: Tr0ub4dor&3 still scores Strong because \"troubador\" is not in the small word list, and the "
      "blocklist has 228 entries rather than millions. GitHub Pages cannot send headers, so the CSP is a meta tag without "
      "frame-ancestors. Even so, every scenario met its target. Most of the security comes from what the app leaves out: "
      "no server, no storage, no dependencies and no network access."])
para([("b", "References: "), "NIST SP 800-63B-4 (2025); Bass, Clements, Kazman, ", ("i", "Software Architecture in Practice"),
      ", 4th ed. (2021); Wheeler, \"zxcvbn\", USENIX Security (2016); Nygard, \"Documenting Architecture Decisions\" (2011)."], size=9)

doc.save("docs/report_short.docx")
print("saved")
