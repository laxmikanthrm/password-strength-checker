"""Builds docs/report.docx (for Google Docs) from the same content as build_report.py.
Run from the repo root: python3 docs/build_docx.py"""
import builtins, html, re
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Inches, RGBColor
from reportlab.platypus import Paragraph, Table, Image, KeepTogether

# Run build_report.py but capture its story instead of writing a PDF
captured = {}
class Capture:
    def __init__(self, *a, **k): pass
    def build(self, story, **k): captured["story"] = story
builtins._Capture = Capture
src = open("docs/build_report.py").read().replace('SimpleDocTemplate("docs/report.pdf"', '__import__("builtins")._Capture("x"')
exec(src, {"__name__": "report"})
story = captured["story"]

LIVE = "https://laxmikanthrm.github.io/password-strength-checker/"
REPO = "https://github.com/laxmikanthrm/password-strength-checker"
LINKS = [
    ("laxmikanthrm.github.io/password-strength-checker", LIVE),
    ("github.com/laxmikanthrm/password-strength-checker", REPO),
    ("pages.nist.gov/800-63-4/sp800-63b.html", "https://pages.nist.gov/800-63-4/sp800-63b.html"),
    ("docs/adr/", REPO + "/tree/main/docs/adr"),
    ("tests/browser_check.py", REPO + "/blob/main/tests/browser_check.py"),
    ("tests/evidence.json", REPO + "/blob/main/tests/evidence.json"),
]
BLUE = RGBColor(0x1E, 0x3A, 0x8A)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ("left_margin", "right_margin"):
    setattr(sec, side, Inches(0.9))
sec.top_margin = sec.bottom_margin = Inches(0.8)
normal = doc.styles["Normal"]
normal.font.name = "Calibri"
normal.font.size = Pt(11)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.1
for name, size in (("Title", 22), ("Heading 1", 15), ("Heading 2", 12)):
    st = doc.styles[name]
    st.font.name = "Calibri"
    st.font.size = Pt(size)
    st.font.color.rgb = BLUE
    st.font.bold = True
    st.paragraph_format.keep_with_next = True
    st.paragraph_format.space_before = Pt(12 if name != "Title" else 0)
    st.paragraph_format.space_after = Pt(4)


def add_link(par, text, url, size=None, bold=False, italic=False):
    rid = par.part.relate_to(url, "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink", is_external=True)
    h = OxmlElement("w:hyperlink"); h.set(qn("r:id"), rid)
    r = OxmlElement("w:r"); rpr = OxmlElement("w:rPr")
    c = OxmlElement("w:color"); c.set(qn("w:val"), "1D4ED8"); rpr.append(c)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single"); rpr.append(u)
    if bold: rpr.append(OxmlElement("w:b"))
    if italic: rpr.append(OxmlElement("w:i"))
    if size:
        s = OxmlElement("w:sz"); s.set(qn("w:val"), str(int(size * 2))); rpr.append(s)
    r.append(rpr); t = OxmlElement("w:t"); t.text = text; t.set(qn("xml:space"), "preserve"); r.append(t)
    h.append(r); par._p.append(h)


def add_text(par, text, fmt, size=None):
    # split out link targets
    pattern = "|".join(re.escape(k) for k, _ in LINKS)
    for piece in re.split(f"({pattern})", text):
        if not piece:
            continue
        url = dict(LINKS).get(piece)
        if url:
            add_link(par, piece, url, size, "b" in fmt, "i" in fmt)
            continue
        run = par.add_run(piece)
        run.bold = "b" in fmt or None
        run.italic = "i" in fmt or None
        if "code" in fmt:
            run.font.name = "Consolas"
        if "sup" in fmt: run.font.superscript = True
        if "sub" in fmt: run.font.subscript = True
        if size: run.font.size = Pt(size)


def fill(par, markup, size=None, base=()):
    markup = re.sub(r"<font face='Courier'>(.*?)</font>", r"<code>\1</code>", markup)
    markup = markup.replace("<super>", "<sup>").replace("</super>", "</sup>").replace("&nbsp;", " ")
    fmt = list(base)
    for tok in re.split(r"(<[^>]+>)", markup):
        m = re.fullmatch(r"<(/?)(b|i|code|sup|sub)>", tok)
        if m:
            if m.group(1): fmt.remove(m.group(2))
            else: fmt.append(m.group(2))
        elif tok and not tok.startswith("<"):
            add_text(par, html.unescape(tok), tuple(fmt), size)


def shade(cell, hex_fill):
    tcpr = cell._tc.get_or_add_tcPr()
    s = OxmlElement("w:shd"); s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), hex_fill)
    tcpr.append(s)


def no_split_rows(table):
    for row in table.rows:
        trpr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit"); trpr.append(cs)
    hdr = table.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); hdr.append(th)


def add_table(cells, widths):
    t = doc.add_table(rows=len(cells), cols=len(cells[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    total = sum(widths)
    scale = 6.7 / total  # fit the 6.7-inch text width
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w * scale)
    for i, row in enumerate(cells):
        for j, c in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Inches(widths[j] * scale)
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            fill(p, c.text if isinstance(c, Paragraph) else str(c), size=9, base=("b",) if i == 0 else ())
            if i == 0:
                shade(cell, "DBEAFE")
    no_split_rows(t)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def add_image(path, width_in, center=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(path, width=Inches(width_in))


def walk(f):
    if isinstance(f, Paragraph):
        n = f.style.name
        if n == "title":
            doc.add_paragraph(f.text, style="Title").alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif n == "h1":
            doc.add_heading(re.sub("<[^>]+>", "", f.text), level=1)
        elif n == "h2":
            doc.add_heading(re.sub("<[^>]+>", "", f.text), level=2)
        elif n in ("ref", "li"):
            p = doc.add_paragraph(style="List Bullet")
            fill(p, f.text.lstrip("• "))
        else:
            p = doc.add_paragraph()
            if n in ("cap", "sub"):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if n == "cap":
                fill(p, f.text, size=9.5, base=("i",))
            elif n == "ai":
                fill(p, f.text, size=9.5)
            else:
                fill(p, f.text)
    elif isinstance(f, Table):
        cells = f._cellvalues
        imgs = [c for r in cells for c in r if isinstance(c, Image)]
        if imgs:
            p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(imgs[0].filename, width=Inches(3.0))
            p.add_run("    ")
            p.add_run().add_picture(imgs[1].filename, width=Inches(1.5))
            return
        add_table(cells, [w / 72 for w in f._colWidths])
    elif isinstance(f, Image):
        add_image(f.filename, min(6.2, f.drawWidth / 72 * 1.1))
    elif isinstance(f, KeepTogether):
        for c in f._content:
            walk(c)


for f in story:
    walk(f)

# Footer with page number field
fp = sec.footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("Password Strength Checker · CMPS 570 · page "); r.font.size = Pt(8.5)
for kind, text in (("begin", None), (None, "PAGE"), ("end", None)):
    run = fp.add_run(); run.font.size = Pt(8.5)
    if kind:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), kind); run._r.append(e)
    else:
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = text; run._r.append(e)

doc.save("docs/report.docx")
print("saved docs/report.docx")
