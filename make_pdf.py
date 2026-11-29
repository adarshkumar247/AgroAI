# Part 1: imports, fonts, HTML parsing helpers
import markdown
import re
import os
from fpdf import FPDF

MD_PATH = r"C:\agrofield\PROJECT_REPORT.md"
PDF_PATH = r"C:\agrofield\AgroAI_Project_Report.pdf"
FONT_DIR = r"C:\agrofield\fonts"

REG = os.path.join(FONT_DIR, "NotoSans-Regular.ttf")
BOLD = os.path.join(FONT_DIR, "NotoSans-Bold.ttf")
ITAL = os.path.join(FONT_DIR, "NotoSans-Italic.ttf")
BI = os.path.join(FONT_DIR, "NotoSans-BoldItalic.ttf")

with open(MD_PATH, "r", encoding="utf-8") as f:
    md_content = f.read()

# Map symbols missing from Noto Sans to ASCII equivalents
UNICODE_MAP = {
    '\u2192': '->',    # right arrow
    '\u2212': '-',     # minus sign
    '\u25BC': 'v',     # down triangle
    '\u2500': '-',     # box drawings light horizontal
    '\u2502': '|',     # box drawings light vertical
    '\u250C': '+',     # box drawings light down and right
    '\u2510': '+',     # box drawings light down and left
    '\u2514': '+',     # box drawings light up and right
    '\u2518': '+',     # box drawings light up and left
    '\u251C': '+',     # box drawings light vertical and right
    '\u252C': '+',     # box drawings light vertical and down
}
for k, v in UNICODE_MAP.items():
    md_content = md_content.replace(k, v)

html = markdown.markdown(md_content, extensions=["tables", "fenced_code"])

# Split into blocks by blank lines to handle lists/tables as units
raw_blocks = re.split(r"\n\s*\n", html.strip())
blocks = []
for b in raw_blocks:
    b = b.strip()
    if b:
        blocks.append(b)

# Part 2: PDF class
class AgroPDF(FPDF):
    def header(self):
        self.set_font("noto", "", 9)
        self.set_text_color(100, 100, 100)
        self.cell(0, 6, "AgroAI - AI-Powered Smart Agriculture Assistant", 0, 1, "C")
        self.set_draw_color(0, 69, 13)
        self.line(10, self.get_y() + 1, self.w - 10, self.get_y() + 1)
        self.ln(4)

    def footer(self):
        self.set_y(-15)
        self.set_font("noto", "", 8)
        self.set_text_color(120, 120, 120)
        self.cell(0, 6, "Page %d" % self.page_no(), 0, 0, "C")

pdf = AgroPDF(orientation="P", unit="mm", format="A4")
pdf.set_margins(12, 14, 12)
pdf.set_auto_page_break(auto=True, margin=16)
pdf.add_font("noto", "", REG)
pdf.add_font("noto", "B", BOLD)
pdf.add_font("noto", "I", ITAL)
pdf.add_font("noto", "BI", BI)
pdf.add_page()

def strip_tags(s):
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"</p>", "\n", s)
    s = re.sub(r"</div>", "\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    s = s.replace("&quot;", '"').replace("&#39;", "'").replace("&nbsp;", " ")
    return s

def write_rich(pdf, text, size=10, color=(0,0,0), line_h=5.2, max_w=None):
    """Write text with **bold** segments."""
    pdf.set_text_color(*color)
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**") and len(part) >= 4:
            pdf.set_font("noto", "B", size)
            pdf.write(line_h, part[2:-2])
        else:
            pdf.set_font("noto", "", size)
            pdf.write(line_h, part)

def write_para(pdf, text, size=10, color=(0,0,0), line_h=5.2, bold=False, indent=0):
    pdf.set_x(12 + indent)
    if bold:
        pdf.set_font("noto", "B", size)
    else:
        pdf.set_font("noto", "", size)
    pdf.set_text_color(*color)
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**") and len(part) >= 4:
            pdf.set_font("noto", "B", size)
            pdf.write(line_h, part[2:-2])
        else:
            pdf.set_font("noto", ("B" if bold else ""), size)
            pdf.write(line_h, part)
    pdf.ln(line_h + 1.2)

def render_table(pdf, html_table, size=8.5):
    """Render an HTML <table> as a PDF grid."""
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", html_table, flags=re.DOTALL | re.I)
    if not rows:
        return
    def cells(row):
        return re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, flags=re.DOTALL | re.I)
    all_cells = [cells(r) for r in rows]
    ncols = max(len(c) for c in all_cells) if all_cells else 0
    if ncols == 0:
        return
    for c in all_cells:
        while len(c) < ncols:
            c.append("")
    usable = pdf.w - pdf.l_margin - pdf.r_margin
    col_w = usable / ncols
    line_h = 3.6
    for ri, rowcells in enumerate(all_cells):
        is_header = ri == 0 and ("<th" in rows[ri].lower())
        x0 = pdf.get_x()
        y0 = pdf.get_y()
        max_h = line_h
        cell_texts = []
        for ctext in rowcells:
            plain = strip_tags(ctext).strip()
            cell_texts.append(plain)
        for plain in cell_texts:
            if not plain:
                continue
            n = max(1, pdf.get_string_width(plain) / max(col_w - 2, 5))
            max_h = max(max_h, line_h * (int(n) + 1))
        for ci, plain in enumerate(cell_texts):
            pdf.set_xy(x0 + ci * col_w, y0)
            pdf.set_fill_color(245, 248, 246) if is_header else pdf.set_fill_color(255, 255, 255)
            pdf.set_draw_color(160, 160, 160)
            pdf.rect(x0 + ci * col_w, y0, col_w, max_h, style="DF")
            pdf.set_xy(x0 + ci * col_w + 1, y0 + 1.5)
            if is_header:
                pdf.set_font("noto", "B", size)
                pdf.set_text_color(0, 69, 13)
            else:
                pdf.set_font("noto", "", size)
                pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(col_w - 2, line_h, plain)
        pdf.ln(max_h + 1.5)

# Part 4: main block loop
def process_block(pdf, b):
    b = b.strip()
    if not b:
        return
    lower = b.lstrip()

    # Horizontal rule
    if b.strip() == "---":
        pdf.ln(2)
        pdf.set_draw_color(0, 69, 13)
        pdf.line(pdf.get_x(), pdf.get_y(), pdf.get_x() + pdf.w - pdf.l_margin - pdf.r_margin, pdf.get_y())
        pdf.ln(5)
        return

    # Blockquote
    if lower.startswith("<blockquote>"):
        txt = strip_tags(b)
        pdf.set_x(12)
        pdf.set_font("noto", "I", 10)
        pdf.set_text_color(80, 80, 80)
        pdf.set_draw_color(0, 69, 13)
        pdf.set_line_width(0.5)
        x0 = 14
        y0 = pdf.get_y()
        pdf.rect(x0 - 3, y0, 3, 10, style="DF")
        pdf.set_x(x0)
        pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin - x0 + 12, 4.6, txt)
        pdf.ln(2)
        return

    # Table
    if "<table" in lower:
        render_table(pdf, b)
        pdf.ln(2)
        return

    # Heading
    m = re.match(r"<h([1-4])[^>]*>(.*?)</h\1>", b, flags=re.DOTALL | re.I)
    if m:
        level = int(m.group(1))
        title = strip_tags(m.group(2)).strip()
        pdf.ln(1)
        if level == 1:
            pdf.set_font("noto", "B", 16)
            pdf.set_text_color(0, 69, 13)
        elif level == 2:
            pdf.set_font("noto", "B", 14)
            pdf.set_text_color(40, 107, 51)
        elif level == 3:
            pdf.set_font("noto", "B", 12)
            pdf.set_text_color(0, 62, 99)
        else:
            pdf.set_font("noto", "B", 11)
            pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 7, title, 0, 1, "L")
        pdf.ln(1.5)
        return

    # Unordered list
    if "<ul" in lower:
        items = re.findall(r"<li[^>]*>(.*?)</li>", b, flags=re.DOTALL | re.I)
        for it in items:
            txt = strip_tags(it).strip()
            if not txt:
                continue
            pdf.set_x(12)
            pdf.set_font("noto", "", 10)
            pdf.set_text_color(0, 0, 0)
            pdf.cell(4, 4.6, "\u2022", 0, 0, "L")
            pdf.set_x(16)
            pdf.set_font("noto", "", 10)
            pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin - 4, 4.6, txt)
            pdf.ln(0.4)
        pdf.ln(1.5)
        return

    # Ordered list
    if "<ol" in lower:
        items = re.findall(r"<li[^>]*>(.*?)</li>", b, flags=re.DOTALL | re.I)
        idx = 1
        for it in items:
            txt = strip_tags(it).strip()
            if not txt:
                continue
            pdf.set_x(12)
            pdf.set_font("noto", "", 10)
            pdf.set_text_color(0, 0, 0)
            pdf.cell(6, 4.6, "%d." % idx, 0, 0, "L")
            pdf.set_x(18)
            pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin - 6, 4.6, txt)
            pdf.ln(0.4)
            idx += 1
        pdf.ln(1.5)
        return

    # Code block
    if "<pre" in lower and "<code" in lower:
        code = strip_tags(b)
        pdf.set_x(12)
        pdf.set_font("noto", "", 8.5)
        pdf.set_text_color(30, 30, 30)
        pdf.set_fill_color(242, 242, 242)
        pdf.multi_cell(pdf.w - pdf.l_margin - pdf.r_margin, 4.2, code)
        pdf.set_fill_color(255, 255, 255)
        pdf.ln(1.5)
        return

    # Paragraph
    txt = strip_tags(b).strip()
    if txt:
        write_para(pdf, txt, size=10, line_h=4.8)

# Run
for b in blocks:
    process_block(pdf, b)

pdf.output(PDF_PATH)
print("PDF generated:", PDF_PATH)
print("Size:", os.path.getsize(PDF_PATH), "bytes")


