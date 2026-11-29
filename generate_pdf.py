import markdown
import re
import unicodedata
from fpdf import FPDF

# Read the markdown report
md_path = r"C:\agrofield\PROJECT_REPORT.md"
pdf_path = r"C:\agrofield\AgroAI_Project_Report.pdf"

with open(md_path, "r", encoding="utf-8") as f:
    md_content = f.read()

# Convert markdown to HTML
html = markdown.markdown(md_content, extensions=['tables', 'fenced_code'])

def html_to_text(html):
    # Convert headers
    html = re.sub(r'<h1[^>]*>(.*?)</h1>', r'\n# \1\n', html, flags=re.DOTALL)
    html = re.sub(r'<h2[^>]*>(.*?)</h2>', r'\n## \1\n', html, flags=re.DOTALL)
    html = re.sub(r'<h3[^>]*>(.*?)</h3>', r'\n### \1\n', html, flags=re.DOTALL)
    html = re.sub(r'<h4[^>]*>(.*?)</h4>', r'\n#### \1\n', html, flags=re.DOTALL)
    # Convert bold
    html = re.sub(r'<strong[^>]*>(.*?)</strong>', r'**\1**', html, flags=re.DOTALL)
    html = re.sub(r'<b[^>]*>(.*?)</b>', r'**\1**', html, flags=re.DOTALL)
    # Convert tables to text placeholder
    html = re.sub(r'<table[^>]*>.*?</table>', '[TABLE]', html, flags=re.DOTALL)
    # Convert line breaks
    html = re.sub(r'<br[^>]*>', '\n', html)
    html = re.sub(r'</p>', '\n', html)
    html = re.sub(r'</div>', '\n', html)
    # Remove all remaining tags
    html = re.sub(r'<[^>]+>', '', html)
    # Decode HTML entities
    html = html.replace('&amp;', '&').replace('&lt;', '<').replace('&gt;', '>').replace('&quot;', '"').replace('&#39;', "'")
    return html

text = html_to_text(html)

# Replace Unicode characters that aren't in latin-1
def clean_unicode(text):
    replacements = {
        '\u2014': '-',  # em-dash
        '\u2013': '-',  # en-dash
        '\u2019': "'",  # right single quote
        '\u2018': "'",  # left single quote
        '\u201c': '"',  # right double quote
        '\u201d': '"',  # left double quote
        '\u2022': '*',  # bullet
        '\u00d7': 'x',  # multiplication sign
        '\u2265': '>=', # greater than or equal
        '\u2264': '<=', # less than or equal
        '\u2192': '->', # right arrow
        '\u00b1': '+/-', # plus-minus
        '\u00e9': 'e',  # e acute
        '\u00e8': 'e',  # e grave
        '\u00ea': 'e',  # e circumflex
        '\u2026': '...', # ellipsis
        '\u00a0': ' ',  # non-breaking space
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    # Remove any remaining non-latin-1 characters
    text = ''.join(c if ord(c) < 256 else '?' for c in text)
    return text

text = clean_unicode(text)

class PDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 12)
        self.cell(0, 10, 'AgroAI - AI-Powered Smart Agriculture Assistant', 0, 1, 'C')
        self.ln(5)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

pdf = PDF()
pdf.set_auto_page_break(auto=True, margin=15)
pdf.add_page()

# Process text line by line
lines = text.split('\n')
for line in lines:
    line = line.strip()
    if not line:
        pdf.ln(2)
        continue
    
    # Detect heading levels
    if line.startswith('# '):
        pdf.set_font('Arial', 'B', 16)
        pdf.set_text_color(0, 69, 13)
        pdf.cell(0, 10, line[2:], 0, 1, 'L')
        pdf.ln(2)
    elif line.startswith('## '):
        pdf.set_font('Arial', 'B', 14)
        pdf.set_text_color(40, 107, 51)
        pdf.cell(0, 10, line[3:], 0, 1, 'L')
        pdf.ln(2)
    elif line.startswith('### '):
        pdf.set_font('Arial', 'B', 12)
        pdf.set_text_color(0, 62, 99)
        pdf.cell(0, 10, line[4:], 0, 1, 'L')
        pdf.ln(2)
    elif line.startswith('#### '):
        pdf.set_font('Arial', 'B', 11)
        pdf.cell(0, 8, line[5:], 0, 1, 'L')
        pdf.ln(1)
    elif line.startswith('---'):
        pdf.ln(2)
        pdf.set_draw_color(0, 69, 13)
        pdf.line(pdf.get_x(), pdf.get_y(), pdf.get_x() + 190, pdf.get_y())
        pdf.ln(4)
    elif line.startswith('[TABLE]'):
        pdf.set_font('Arial', 'I', 9)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 6, '[Table content - see PROJECT_REPORT.md for details]', 0, 1, 'L')
        pdf.ln(2)
    else:
        pdf.set_font('Arial', '', 10)
        pdf.set_text_color(0, 0, 0)
        parts = re.split(r'(\*\*.*?\*\*)', line)
        for part in parts:
            if part.startswith('**') and part.endswith('**'):
                pdf.set_font('Arial', 'B', 10)
                pdf.write(6, part[2:-2])
            else:
                pdf.set_font('Arial', '', 10)
                pdf.write(6, part)
        pdf.ln(5)

pdf.output(pdf_path)
print(f"PDF generated: {pdf_path}")
import os
print(f"File size: {os.path.getsize(pdf_path)} bytes")
