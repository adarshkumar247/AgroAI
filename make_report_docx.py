"""Build a formatted Word report from PROJECT_REPORT.md.

Run:
    backend\\.venv\\Scripts\\python.exe make_report_docx.py

Output:
    AgroAI_Project_Report.docx
"""

import re
from docx import Document
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

SOURCE = "PROJECT_REPORT.md"
OUTPUT = "AgroAI_Project_Report.docx"

DARK = RGBColor(0x00, 0x45, 0x0D)
DARK2 = RGBColor(0x28, 0x6B, 0x33)
INK = RGBColor(0x1B, 0x1C, 0x18)
MUTED = RGBColor(0x5A, 0x62, 0x56)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`|\*[^*]+\*)")


# ------------------------------------------------------------------ xml utils
def shade(cell_or_par, fill):
    """Apply a solid fill to a table cell or paragraph."""
    if hasattr(cell_or_par, "_tc"):
        pr = cell_or_par._tc.get_or_add_tcPr()
    else:
        pr = cell_or_par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pr.append(shd)


def add_bottom_border(paragraph, color="286B33", size="8"):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), size)
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_field(paragraph, instruction):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    txt = OxmlElement("w:t")
    txt.text = "1"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(txt)
    run._r.append(fld_end)


# ------------------------------------------------------------------ inline
def add_runs(paragraph, text, size=None, color=INK, base_bold=False):
    """Add text with **bold**, *italic*, and `code` formatting."""
    pos = 0
    for match in TOKEN_RE.finditer(text):
        if match.start() > pos:
            _run(paragraph, text[pos:match.start()], size, color, base_bold)
        token = match.group(0)
        if token.startswith("**") and token.endswith("**") and len(token) > 4:
            _run(paragraph, token[2:-2], size, color, True)
        elif token.startswith("`") and token.endswith("`") and len(token) > 2:
            run = _run(paragraph, token[1:-1], size, color, base_bold)
            run.font.name = "Consolas"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
        elif token.startswith("*") and token.endswith("*") and len(token) > 2:
            run = _run(paragraph, token[1:-1], size, color, base_bold)
            run.italic = True
        else:
            _run(paragraph, token, size, color, base_bold)
        pos = match.end()
    if pos < len(text):
        _run(paragraph, text[pos:], size, color, base_bold)


def _run(paragraph, text, size, color, bold):
    run = paragraph.add_run(text)
    if size:
        run.font.size = Pt(size)
    run.font.color.rgb = color
    run.bold = bold
    return run


# ------------------------------------------------------------------ table
def is_separator_row(cells):
    return all(re.fullmatch(r":?-{3,}:?", c.strip()) for c in cells)


def split_table_row(line):
    line = line.strip()
    if line.startswith("|"):
        line = line[1:]
    if line.endswith("|"):
        line = line[:-1]
    return [c.strip() for c in line.split("|")]


def add_table(doc, rows):
    if not rows:
        return
    n_cols = max(len(r) for r in rows)
    rows = [r + [""] * (n_cols - len(r)) for r in rows]
    n_rows = len(rows)
    table = doc.add_table(rows=n_rows, cols=n_cols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    # Column widths: give the first column enough room, then distribute the rest.
    usable = 6.5  # inches between the 1-inch margins on A4
    if n_cols == 2:
        widths = [1.6, usable - 1.6]
    elif n_cols == 3:
        lengths = []
        for c in range(1, 3):
            longest = max(len(rows[r][c]) for r in range(n_rows))
            lengths.append(max(8, min(longest, 60)))
        rest = usable - 1.5
        total = sum(lengths)
        widths = [1.5] + [rest * l / total for l in lengths]
    else:
        lengths = []
        for c in range(n_cols):
            longest = max(len(rows[r][c]) for r in range(n_rows))
            lengths.append(max(8, min(longest, 60)))
        total = sum(lengths)
        widths = [usable * l / total for l in lengths]
        widths[0] = max(widths[0], 0.8)
        scale = usable / sum(widths)
        widths = [w * scale for w in widths]

    for c in range(n_cols):
        table.columns[c].width = Inches(widths[c])

    for r in range(n_rows):
        row = table.rows[r]
        for c in range(n_cols):
            cell = row.cells[c]
            cell.width = Inches(widths[c])
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if r == 0:
                shade(cell, "00450D")
                add_runs(p, rows[r][c], size=9.5, color=WHITE, base_bold=True)
            else:
                shade(cell, "F1F7EA" if r % 2 == 0 else "FFFFFF")
                add_runs(p, rows[r][c], size=9.5, color=INK)

    # Keep rows intact and, for short tables, keep the whole table together.
    for r in range(n_rows):
        trPr = table.rows[r]._tr.get_or_add_trPr()
        cantSplit = OxmlElement("w:cantSplit")
        cantSplit.set(qn("w:val"), "true")
        trPr.append(cantSplit)
        if r < n_rows - 1:
            for cell in table.rows[r].cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True

    # Repeat the header row if the table breaks across pages.
    trPr = table.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)

    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ------------------------------------------------------------------ document
def add_page_style(doc):
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.4)
    section.bottom_margin = Cm(2.3)
    section.left_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.header_distance = Cm(1.1)
    section.footer_distance = Cm(1.0)
    section.different_first_page_header_footer = True

    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12

    h1 = doc.styles["Heading 1"]
    h1.font.name = "Calibri"
    h1.font.size = Pt(18)
    h1.font.bold = True
    h1.font.color.rgb = DARK
    h1.paragraph_format.space_before = Pt(10)
    h1.paragraph_format.space_after = Pt(6)
    h1.paragraph_format.keep_with_next = True

    h2 = doc.styles["Heading 2"]
    h2.font.name = "Calibri"
    h2.font.size = Pt(14)
    h2.font.bold = True
    h2.font.color.rgb = DARK2
    h2.paragraph_format.space_before = Pt(10)
    h2.paragraph_format.space_after = Pt(4)
    h2.paragraph_format.keep_with_next = True

    h3 = doc.styles["Heading 3"]
    h3.font.name = "Calibri"
    h3.font.size = Pt(12)
    h3.font.bold = True
    h3.font.color.rgb = DARK
    h3.paragraph_format.space_before = Pt(8)
    h3.paragraph_format.space_after = Pt(3)
    h3.paragraph_format.keep_with_next = True

    # Header
    header_p = section.header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hr = header_p.add_run("AgroAI  \u2022  Project Report")
    hr.font.size = Pt(8.5)
    hr.font.color.rgb = MUTED
    add_bottom_border(header_p, color="CFE3C8", size="6")

    # Footer: Page X of Y
    footer_p = section.footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = footer_p.add_run("Page ")
    r.font.size = Pt(8.5)
    r.font.color.rgb = MUTED
    add_field(footer_p, "PAGE")
    r2 = footer_p.add_run(" of ")
    r2.font.size = Pt(8.5)
    r2.font.color.rgb = MUTED
    add_field(footer_p, "NUMPAGES")


def build_title_page(doc, heading_lines):
    title = ""
    subtitle = "AI-Powered Smart Agriculture Assistant"
    meta = []
    for line in heading_lines:
        s = line.strip()
        if s.startswith("# ") and not title:
            title = s[2:].strip()
        elif s.startswith("## "):
            subtitle = s[3:].strip()
        else:
            m = re.match(r"\*\*(.+?):\*\*\s*(.*)", s)
            if m:
                meta.append((m.group(1).strip(), m.group(2).strip()))

    if " \u2014 " in title:
        title_main, title_sub = title.split(" \u2014 ", 1)
    else:
        title_main, title_sub = title, "AI-Powered Smart Agriculture Assistant"

    # Top spacing
    for _ in range(3):
        doc.add_paragraph()

    # Kicker band
    band = doc.add_table(rows=1, cols=1)
    band.alignment = WD_TABLE_ALIGNMENT.CENTER
    band.autofit = False
    band.columns[0].width = Inches(6.0)
    cell = band.rows[0].cells[0]
    cell.width = Inches(6.0)
    shade(cell, "00450D")
    bp = cell.paragraphs[0]
    bp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    bp.paragraph_format.space_before = Pt(5)
    bp.paragraph_format.space_after = Pt(5)
    br = bp.add_run("P R O J E C T   R E P O R T")
    br.font.size = Pt(10)
    br.font.bold = True
    br.font.color.rgb = WHITE

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(title_main)
    r.font.size = Pt(40)
    r.font.bold = True
    r.font.color.rgb = DARK

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(14)
    r = p.add_run(title_sub)
    r.font.size = Pt(17)
    r.font.color.rgb = DARK2

    line = doc.add_paragraph()
    line.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_bottom_border(line, color="286B33", size="12")

    doc.add_paragraph()
    for label, value in meta:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(4)
        lr = p.add_run(label + ":  ")
        lr.font.bold = True
        lr.font.size = Pt(11.5)
        lr.font.color.rgb = INK
        vr = p.add_run(value if value else "______________________")
        vr.font.size = Pt(11.5)
        vr.font.color.rgb = MUTED if value else INK

    for _ in range(2):
        doc.add_paragraph()

    note = doc.add_paragraph()
    note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    nr = note.add_run("Department:  ______________________")
    nr.font.size = Pt(10.5)
    nr.font.color.rgb = MUTED

    # The next Heading 1 (Declaration) starts a new page.
    doc.add_paragraph()


def main():
    with open(SOURCE, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()

    # Split off the title block at the first horizontal rule.
    try:
        split_at = next(i for i, l in enumerate(lines) if l.strip() == "---")
    except StopIteration:
        split_at = 0
    heading_lines = lines[:split_at]
    body = lines[split_at + 1:]

    doc = Document()
    add_page_style(doc)
    doc.core_properties.title = "AgroAI \u2014 AI-Powered Smart Agriculture Assistant"
    doc.core_properties.author = "Adarsh Kumar"
    doc.core_properties.subject = "Smart Agriculture Project Report"

    build_title_page(doc, heading_lines)

    para_buffer = []
    i = 0

    def flush_paragraph():
        nonlocal para_buffer
        if not para_buffer:
            return
        text = " ".join(para_buffer).strip()
        para_buffer = []
        if not text:
            return
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_runs(p, text)

    while i < len(body):
        raw = body[i]
        line = raw.rstrip()
        stripped = line.strip()

        # Code fence
        if stripped.startswith("```"):
            flush_paragraph()
            i += 1
            code_lines = []
            while i < len(body) and not body[i].strip().startswith("```"):
                code_lines.append(body[i])
                i += 1
            i += 1
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.15)
            p.paragraph_format.right_indent = Inches(0.1)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(8)
            p.paragraph_format.line_spacing = 1.0
            add_bottom_border(p, color="E2EBD9", size="4")
            shade(p, "F1F5EC")
            for j, code_line in enumerate(code_lines):
                run = p.add_run(code_line)
                run.font.name = "Consolas"
                run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
                run.font.size = Pt(8.5)
                run.font.color.rgb = INK
                if j < len(code_lines) - 1:
                    run.add_break()
            i += 1
            continue

        # Table block
        if stripped.startswith("|") and stripped.endswith("|"):
            flush_paragraph()
            table_lines = []
            while i < len(body) and body[i].strip().startswith("|") and body[i].strip().endswith("|"):
                table_lines.append(body[i].strip())
                i += 1
            parsed = [split_table_row(t) for t in table_lines]
            parsed = [r for r in parsed if not is_separator_row(r)]
            if parsed:
                add_table(doc, parsed)
            continue

        # Headings
        if stripped.startswith("#"):
            flush_paragraph()
            level = len(stripped) - len(stripped.lstrip("#"))
            text = stripped[level:].strip()
            if level == 1:
                p = doc.add_paragraph(style="Heading 1")
                p.paragraph_format.page_break_before = True
                add_runs(p, text, color=DARK, base_bold=True)
            elif level == 2:
                p = doc.add_paragraph(style="Heading 1")
                p.paragraph_format.page_break_before = True
                add_runs(p, text, color=DARK, base_bold=True)
            elif level == 3:
                p = doc.add_paragraph(style="Heading 2")
                add_runs(p, text, color=DARK2, base_bold=True)
            else:
                p = doc.add_paragraph(style="Heading 3")
                add_runs(p, text, color=DARK, base_bold=True)
            i += 1
            continue

        # Blank line
        if not stripped:
            flush_paragraph()
            i += 1
            continue

        # Horizontal rule
        if re.fullmatch(r"-{3,}", stripped):
            flush_paragraph()
            i += 1
            continue

        # Bullets
        if re.match(r"^[-*]\s+", stripped):
            flush_paragraph()
            text = re.sub(r"^[-*]\s+", "", stripped)
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.32)
            p.paragraph_format.first_line_indent = Inches(-0.22)
            p.paragraph_format.space_after = Pt(3)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_runs(p, "\u2022  " + text)
            i += 1
            continue

        # Numbered list
        m_num = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m_num:
            flush_paragraph()
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.34)
            p.paragraph_format.first_line_indent = Inches(-0.24)
            p.paragraph_format.space_after = Pt(3)
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            add_runs(p, m_num.group(1) + ".  " + m_num.group(2))
            i += 1
            continue

        # Regular paragraph text; accumulate until a special line.
        para_buffer.append(stripped)
        i += 1

    flush_paragraph()
    doc.save(OUTPUT)
    print(f"Saved {OUTPUT}")


if __name__ == "__main__":
    main()
