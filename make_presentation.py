"""Generate the AgroAI project presentation (16:9 PPTX).

Run:
    backend\\.venv\\Scripts\\python.exe make_presentation.py

Output:
    AgroAI_Presentation.pptx
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# ---------------------------------------------------------------- theme
DARK = RGBColor(0x00, 0x45, 0x0D)
DARK2 = RGBColor(0x28, 0x6B, 0x33)
LIGHT = RGBColor(0xDC, 0xEF, 0xD6)
CREAM = RGBColor(0xFA, 0xFA, 0xF4)
INK = RGBColor(0x1B, 0x1C, 0x18)
MUTED = RGBColor(0x5A, 0x62, 0x56)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CARD = RGBColor(0xF0, 0xF5, 0xE9)
AMBER = RGBColor(0xB2, 0x6A, 0x00)
RED = RGBColor(0x9B, 0x2C, 0x2C)

FONT = "Segoe UI"
SLIDE_W = 13.333
SLIDE_H = 7.5
TOTAL = 24

prs = Presentation()
prs.slide_width = Inches(SLIDE_W)
prs.slide_height = Inches(SLIDE_H)
BLANK = prs.slide_layouts[6]


# ---------------------------------------------------------------- helpers
def new_slide(bg=CREAM):
    slide = prs.slides.add_slide(BLANK)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = bg
    return slide


def add_text(slide, text, left, top, width, height, size=18, bold=False,
             color=INK, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP,
             line_spacing=1.0, italic=False):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.italic = italic
    r.font.color.rgb = color
    r.font.name = FONT
    return box


def add_bullets(slide, items, left=0.95, top=1.62, width=11.4, height=5.15,
                size=18, gap=11):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    first = True
    for item in items:
        if isinstance(item, tuple):
            text, level = item
        else:
            text, level = item, 0
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(gap if level == 0 else max(4, gap - 4))
        p.line_spacing = 1.04
        # Hanging indent so wrapped lines align under the text, not under the bullet.
        pPr = p._p.get_or_add_pPr()
        if level == 0:
            pPr.set("marL", str(Inches(0.34)))
            pPr.set("indent", str(-Inches(0.34)))
        else:
            pPr.set("marL", str(Inches(0.7)))
            pPr.set("indent", str(-Inches(0.26)))
        prefix = "\u2022  " if level == 0 else "\u2013  "
        if level == 0 and " \u2014 " in text:
            lead, rest = text.split(" \u2014 ", 1)
            r1 = p.add_run()
            r1.text = prefix + lead + " \u2014 "
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = DARK
            r1.font.name = FONT
            r2 = p.add_run()
            r2.text = rest
            r2.font.size = Pt(size)
            r2.font.color.rgb = INK
            r2.font.name = FONT
        else:
            r = p.add_run()
            r.text = prefix + text
            r.font.size = Pt(size if level == 0 else size - 2)
            r.font.color.rgb = INK if level == 0 else MUTED
            r.font.name = FONT
    return box


def add_header(slide, title, kicker=None):
    bar = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.55), Inches(0.5), Inches(0.09), Inches(0.72)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = DARK2
    bar.line.fill.background()
    bar.shadow.inherit = False

    add_text(slide, title, 0.82, 0.44, 11.9, 0.6, size=29, bold=True, color=DARK)
    if kicker:
        add_text(slide, kicker, 0.84, 1.02, 11.8, 0.3, size=12, color=MUTED, italic=True)

    line = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.55), Inches(1.34), Inches(12.25), Inches(0.018)
    )
    line.fill.solid()
    line.fill.fore_color.rgb = LIGHT
    line.line.fill.background()
    line.shadow.inherit = False


def add_footer(slide, number):
    add_text(slide, "AgroAI \u2014 AI-Powered Smart Agriculture Assistant", 0.55, 7.11, 8.5, 0.22,
             size=9, color=MUTED)
    add_text(slide, f"{number} / {TOTAL}", 11.9, 7.11, 0.9, 0.22, size=9, color=MUTED,
             align=PP_ALIGN.RIGHT)


def content_slide(number, title, items, kicker=None, size=18, gap=11, top=1.62, height=5.15):
    slide = new_slide()
    add_header(slide, title, kicker)
    add_bullets(slide, items, size=size, gap=gap, top=top, height=height)
    add_footer(slide, number)
    return slide


def add_table(slide, rows, left, top, width, col_widths, row_h=0.38, size=11,
              header_size=11, align_first_left=True):
    n_rows = len(rows)
    n_cols = len(rows[0])
    shape = slide.shapes.add_table(
        n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(row_h * n_rows)
    )
    table = shape.table
    table.first_row = True
    table.horz_banding = False
    for i, w in enumerate(col_widths):
        table.columns[i].width = Inches(w)
    for r_idx, row in enumerate(rows):
        table.rows[r_idx].height = Inches(row_h)
        for c_idx, value in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.margin_left = Inches(0.08)
            cell.margin_right = Inches(0.06)
            cell.margin_top = Inches(0.02)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if r_idx == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = DARK
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = WHITE if r_idx % 2 else CARD
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if (c_idx == 0 and align_first_left) else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = str(value)
            run.font.size = Pt(header_size if r_idx == 0 else size)
            run.font.bold = r_idx == 0
            run.font.color.rgb = WHITE if r_idx == 0 else INK
            run.font.name = FONT
    return table


def stat_card(slide, value, label, left, top, width=2.75, height=1.55, color=DARK):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = LIGHT
    card.line.width = Pt(1.25)
    card.shadow.inherit = False
    add_text(slide, value, left + 0.15, top + 0.2, width - 0.3, 0.6, size=27, bold=True,
             color=color, align=PP_ALIGN.CENTER)
    add_text(slide, label, left + 0.15, top + 0.92, width - 0.3, 0.45, size=11.5,
             color=MUTED, align=PP_ALIGN.CENTER, line_spacing=1.0)


def numbered_step(slide, number, text, left, top, width, color=DARK2, size=13.5, circle=0.42):
    circ = slide.shapes.add_shape(
        MSO_SHAPE.OVAL, Inches(left), Inches(top), Inches(circle), Inches(circle)
    )
    circ.fill.solid()
    circ.fill.fore_color.rgb = color
    circ.line.fill.background()
    circ.shadow.inherit = False
    tf = circ.text_frame
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = str(number)
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = WHITE
    r.font.name = FONT

    add_text(slide, text, left + 0.58, top - 0.02, width - 0.58, 0.72, size=size,
             color=INK, line_spacing=1.0)


# ---------------------------------------------------------------- 1. title
slide = new_slide(DARK)
# decorative circles
for cx, cy, d, col in [(11.2, -0.9, 3.6, DARK2), (12.4, 5.8, 2.6, DARK2), (-0.7, 5.9, 2.2, DARK2)]:
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx), Inches(cy), Inches(d), Inches(d))
    c.fill.solid()
    c.fill.fore_color.rgb = col
    c.line.fill.background()
    c.shadow.inherit = False

add_text(slide, "A G R O A I", 0.95, 0.9, 8.0, 0.4, size=14, bold=True, color=LIGHT)
add_text(slide, "AgroAI", 0.9, 1.35, 9.5, 1.2, size=66, bold=True, color=WHITE)
add_text(slide, "AI-Powered Smart Agriculture Assistant", 0.95, 2.55, 10.5, 0.6,
         size=25, color=LIGHT)
add_text(slide, "Crop disease detection  \u2022  Nutrients  \u2022  Irrigation  \u2022  Weather  \u2022  AI Copilot",
         0.95, 3.18, 11.0, 0.4, size=13.5, color=RGBColor(0xC9, 0xE8, 0xC0))

add_text(slide, "Project Report & Presentation", 0.95, 4.35, 6.0, 0.35, size=13, color=WHITE)
add_text(slide, "Submitted by:  Adarsh Kumar", 0.95, 4.9, 6.5, 0.35, size=15, bold=True, color=WHITE)
add_text(slide, "Course / Branch:  ______________________", 0.95, 5.3, 6.5, 0.32, size=13, color=LIGHT)
add_text(slide, "Guide:  ______________________", 0.95, 5.66, 6.5, 0.32, size=13, color=LIGHT)
add_text(slide, "Academic Session:  2026\u201327", 0.95, 6.02, 6.5, 0.32, size=13, color=LIGHT)

badge = slide.shapes.add_shape(
    MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.55), Inches(5.55), Inches(3.05), Inches(0.9)
)
badge.fill.solid()
badge.fill.fore_color.rgb = RGBColor(0x0B, 0x5A, 0x18)
badge.line.color.rgb = LIGHT
badge.line.width = Pt(1)
badge.shadow.inherit = False
add_text(slide, "PyTorch  \u2022  FastAPI  \u2022  Render", 9.67, 5.76, 2.85, 0.3, size=11,
         color=WHITE, align=PP_ALIGN.CENTER)
add_text(slide, "90.61% validation accuracy", 9.67, 6.05, 2.85, 0.3, size=10,
         color=LIGHT, align=PP_ALIGN.CENTER)


# ---------------------------------------------------------------- 2. problem
content_slide(2, "Problem Statement", [
    "Late detection \u2014 farmers notice disease only after visible damage has spread.",
    "Expert gap \u2014 agronomists are costly, slow, and unavailable in many villages.",
    "Generic advice \u2014 fertilizer and irrigation plans ignore crop, stage, soil, and weather.",
    "Fragmented tools \u2014 weather, diagnosis, nutrition, and irrigation live in separate apps.",
    "Language barrier \u2014 most tools are English-only and not mobile-friendly.",
    "Result \u2014 avoidable yield loss, wasted chemicals, and unnecessary water use.",
], kicker="Why does this project exist?", size=20, gap=14)


# ---------------------------------------------------------------- 3. objectives
content_slide(3, "Objectives", [
    "Disease classifier \u2014 11 crop-disease and healthy classes from leaf images.",
    "Confidence-aware \u2014 ask for a rescan instead of guessing when unsure.",
    "Actionable report \u2014 severity, pathogen, spread risk, canopy loss, and action plan.",
    "Crop identification \u2014 species plus botanical and cultivation information.",
    "Nutrient guidance \u2014 NPK quantities from crop, area, stage, and symptoms.",
    "Smart irrigation \u2014 FAO-56 water demand from live weather data.",
    "AI assistant \u2014 Gemini-powered, with an offline fallback.",
    "Secure platform \u2014 user accounts, scoped history, single-service deployment.",
], size=17, gap=10)


# ---------------------------------------------------------------- 4. solution grid
slide = new_slide()
add_header(slide, "Solution Overview", "Nine modules, one farmer-friendly application")
modules = [
    ("Disease Scanner", "Leaf photo \u2192 diagnosis"),
    ("Health Report", "Severity + action plan"),
    ("Crop Identification", "Species + botanical profile"),
    ("Nutrients", "NPK + deficiency rules"),
    ("Smart Irrigation", "FAO-56 water budget"),
    ("Weather", "Live + 7-day forecast"),
    ("AI Assistant", "Gemini + fallback"),
    ("History & Insights", "User-scoped analytics"),
    ("Auth & Profile", "Sessions + farm profile"),
]
x0, y0 = 0.8, 1.62
cw, ch, gx, gy = 3.75, 1.42, 0.24, 0.24
for i, (name, desc) in enumerate(modules):
    r, c = divmod(i, 3)
    x = x0 + c * (cw + gx)
    y = y0 + r * (ch + gy)
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(cw), Inches(ch)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = LIGHT
    card.line.width = Pt(1)
    card.shadow.inherit = False
    add_text(slide, name, x + 0.2, y + 0.2, cw - 0.4, 0.35, size=14.5, bold=True, color=DARK)
    add_text(slide, desc, x + 0.2, y + 0.66, cw - 0.4, 0.5, size=11.5, color=MUTED)
add_footer(slide, 4)


# ---------------------------------------------------------------- 5. architecture
slide = new_slide()
add_header(slide, "System Architecture", "Single origin: frontend, API, model, and uploads")
# top box
def box(slide, text, left, top, width, height, fill, text_color, size=13, bold=False):
    shp = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shp.fill.solid()
    shp.fill.fore_color.rgb = fill
    shp.line.color.rgb = DARK2
    shp.line.width = Pt(1)
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.1)
    tf.margin_right = Inches(0.1)
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = text_color
    r.font.name = FONT
    return shp

box(slide, "BROWSER  \u2014  HTML5 + Tailwind CSS + Material 3 + Vanilla JavaScript",
    1.2, 1.62, 10.95, 0.8, WHITE, DARK, 13.5, True)
arrow = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(6.45), Inches(2.48), Inches(0.45), Inches(0.5))
arrow.fill.solid(); arrow.fill.fore_color.rgb = DARK2; arrow.line.fill.background(); arrow.shadow.inherit = False

box(slide, "FASTAPI + UVICORN  \u2014  REST API, validation, auth, static frontend, uploads",
    1.2, 3.02, 10.95, 0.9, DARK, WHITE, 13.5, True)

# three lower boxes
labels = [
    ("SQLite Database", "users  \u2022  sessions  \u2022  scans", 1.2, 4.7),
    ("PyTorch Model", "MobileNetV3-Small  \u2022  CPU", 4.95, 4.7),
    ("External APIs", "Open-Meteo  \u2022  Google Gemini", 8.7, 4.7),
]
for name, sub, x, y in labels:
    box(slide, name, x, y, 3.45, 0.62, CARD, DARK, 14, True)
    add_text(slide, sub, x, y + 0.72, 3.45, 0.34, size=10.5, color=MUTED, align=PP_ALIGN.CENTER)

for x in (2.7, 6.45, 10.2):
    a = slide.shapes.add_shape(MSO_SHAPE.DOWN_ARROW, Inches(x), Inches(4.02), Inches(0.38), Inches(0.48))
    a.fill.solid(); a.fill.fore_color.rgb = DARK2; a.line.fill.background(); a.shadow.inherit = False

add_text(slide, "HTTPS  \u2022  JSON / multipart  \u2022  Bearer token  \u2022  same-origin requests",
         1.2, 6.0, 10.95, 0.3, size=11, color=MUTED, align=PP_ALIGN.CENTER)
add_footer(slide, 5)


# ---------------------------------------------------------------- 6. tech stack
slide = new_slide()
add_header(slide, "Technology Stack", "Everything runs on free and open-source tools")
rows = [
    ["Layer", "Technologies used"],
    ["Frontend", "HTML5, Tailwind CSS (CDN), Material 3 tokens, Vanilla JavaScript ES6"],
    ["Backend", "Python 3.11, FastAPI, Uvicorn, Pydantic v2"],
    ["AI / ML", "PyTorch (CPU), torchvision, MobileNetV3-Small, Pillow, NumPy"],
    ["Database", "SQLAlchemy 2.x ORM, SQLite"],
    ["External APIs", "Open-Meteo (weather + ET0), Google Gemini (optional assistant)"],
    ["Security", "PBKDF2-HMAC-SHA256, secrets tokens, Bearer sessions"],
    ["DevOps", "Docker, render.yaml Blueprint, GitHub, Uvicorn health check"],
    ["Testing", "Custom Python end-to-end test suites (7 scripts)"],
]
add_table(slide, rows, 0.8, 1.6, 11.75, [2.1, 9.65], row_h=0.49, size=12, header_size=12)
add_text(slide, "No GPU required  \u2022  No build step for the frontend  \u2022  Single Docker service",
         0.8, 6.25, 11.75, 0.3, size=11.5, color=MUTED, align=PP_ALIGN.CENTER)
add_footer(slide, 6)


# ---------------------------------------------------------------- 7. dataset
slide = new_slide()
add_header(slide, "Dataset", "Balanced 11-class benchmark built from two public sources")
add_bullets(slide, [
    "1,650 images \u2014 11 classes \u00d7 150 images per class (1:1 balance).",
    "Split \u2014 1,320 training images (80%) and 330 validation images (20%).",
    "PlantVillage \u2014 10 tomato, potato, and corn classes (CC0 1.0).",
    "RiceLeafBD \u2014 1 paddy rice class, Brown Spot (CC BY 4.0).",
    "Crops covered \u2014 Tomato, Potato, Corn/Maize, and Paddy Rice.",
], left=0.95, top=1.62, width=5.7, height=3.5, size=14.5, gap=9)
add_table(slide, [
    ["Crop", "Classes"],
    ["Tomato", "Early Blight, Late Blight, Target Spot, Healthy"],
    ["Potato", "Early Blight, Late Blight, Healthy"],
    ["Corn", "Common Rust, Northern Leaf Blight, Healthy"],
    ["Rice", "Brown Spot"],
], 6.95, 1.7, 5.55, [1.05, 4.5], row_h=0.5, size=10.5, header_size=10.5)
add_text(slide, "Dataset folder: backend/data/  \u2022  deterministic split with seed 42",
         0.95, 5.3, 5.7, 0.5, size=11, color=MUTED)
add_text(slide, "Why balance matters", 0.95, 5.95, 5.7, 0.3, size=11.5, bold=True, color=DARK)
add_text(slide, "Equal images per class prevent the model from ignoring minority diseases.",
         0.95, 6.28, 5.7, 0.45, size=10.5, color=MUTED)
add_footer(slide, 7)


# ---------------------------------------------------------------- 8. model
slide = new_slide()
add_header(slide, "Model Architecture", "Transfer learning with a lightweight CNN")
add_bullets(slide, [
    "Backbone \u2014 MobileNetV3-Small pretrained on ImageNet, frozen during training.",
    "Why MobileNetV3 \u2014 depthwise separable convolutions: high accuracy at low CPU cost.",
    "Custom head \u2014 576 \u2192 Linear(1024) \u2192 Hardswish \u2192 Dropout(0.2) \u2192 11 logits.",
    "Input \u2014 224 \u00d7 224 RGB, ImageNet normalization.",
    "Output \u2014 softmax probabilities for 11 classes; top-3 candidates returned.",
    "Checkpoint size \u2014 about 6.25 MB, small enough for a free hosting tier.",
], top=1.65, height=3.0, size=15.5, gap=9)
# architecture strip
strip_y = 5.0
parts = [
    ("Leaf image", 0.95, 1.75),
    ("Resize 256\nCenter crop 224", 2.9, 2.1),
    ("MobileNetV3\n(frozen)", 5.2, 2.0),
    ("Custom head\n576\u21921024\u219211", 7.4, 2.2),
    ("Softmax\n+ top-3", 9.8, 1.6),
]
for text, x, w in parts:
    b = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(strip_y), Inches(w), Inches(0.85))
    b.fill.solid(); b.fill.fore_color.rgb = CARD
    b.line.color.rgb = DARK2; b.line.width = Pt(1); b.shadow.inherit = False
    tf = b.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.05); tf.margin_right = Inches(0.05)
    tf.margin_top = 0; tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for j, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run(); r.text = line
        r.font.size = Pt(11.5 if j == 0 else 9.5)
        r.font.bold = j == 0
        r.font.color.rgb = DARK if j == 0 else MUTED
        r.font.name = FONT
    if x < 10.9:
        a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(x + w + 0.05), Inches(5.3), Inches(0.25), Inches(0.25))
        a.fill.solid(); a.fill.fore_color.rgb = DARK2; a.line.fill.background(); a.shadow.inherit = False
add_footer(slide, 8)


# ---------------------------------------------------------------- 9. training
slide = new_slide()
add_header(slide, "Training Configuration", "Frozen backbone, trained head, CPU-only pipeline")
add_table(slide, [
    ["Parameter", "Value"],
    ["Optimizer", "AdamW"],
    ["Learning rate", "1 \u00d7 10\u207b\u00b3"],
    ["Weight decay", "1 \u00d7 10\u207b\u2074"],
    ["Loss", "CrossEntropyLoss"],
    ["Scheduler", "CosineAnnealingLR (eta_min = 1e-5)"],
    ["Batch size / epochs", "16 / 5"],
    ["Validation split", "20%  (330 images)"],
    ["Random seed", "42"],
    ["Device", "CPU"],
], 0.8, 1.62, 5.6, [2.0, 3.6], row_h=0.4, size=11, header_size=11)
add_text(slide, "Data augmentation (training only)", 6.9, 1.62, 5.4, 0.35, size=14, bold=True, color=DARK)
add_bullets(slide, [
    "Random resized crop \u2014 224 \u00d7 224, scale 0.75\u20131.0.",
    "Random horizontal flip (p = 0.5).",
    "Random vertical flip (p = 0.2).",
    "Random rotation \u2014 \u00b120\u00b0.",
    "Colour jitter \u2014 brightness, contrast, saturation = 0.2.",
    "ImageNet normalization \u2014 mean and standard deviation.",
], left=6.9, top=2.05, width=5.45, height=3.2, size=12.5, gap=7)
add_text(slide, "Best checkpoint selected by validation accuracy  \u2022  saves backend/models/best_model.pth",
         6.9, 5.65, 5.45, 0.5, size=10.5, color=MUTED)
add_footer(slide, 9)


# ---------------------------------------------------------------- 10. results cards
slide = new_slide()
add_header(slide, "Results", "Held-out validation set of 330 images")
stat_card(slide, "90.61%", "Top-1 accuracy", 0.8, 1.7, 2.85, 1.6, DARK)
stat_card(slide, "98.79%", "Top-3 accuracy", 3.85, 1.7, 2.85, 1.6, DARK2)
stat_card(slide, "90.54%", "Macro F1-score", 6.9, 1.7, 2.85, 1.6, DARK)
stat_card(slide, "0.249", "Validation loss", 9.95, 1.7, 2.75, 1.6, DARK2)
add_text(slide, "Confusion-matrix insight", 0.85, 3.75, 5.5, 0.35, size=14, bold=True, color=DARK)
add_bullets(slide, [
    "Most errors are between visually similar tomato and potato diseases.",
    "Tomato Target Spot is the hardest class (F1 = 0.77).",
    "Potato Early Blight and Rice Brown Spot reached F1 = 1.00.",
    "Top-3 accuracy of 98.79% means the correct class is almost always in the shortlist.",
], top=4.15, height=2.1, size=12.5, gap=6)
add_text(slide, "Validation set is a held-out 20% split, not an independent field-image test set.",
         0.85, 6.35, 11.5, 0.3, size=10.5, color=MUTED, italic=True)
add_footer(slide, 10)


# ---------------------------------------------------------------- 11. training history
slide = new_slide()
add_header(slide, "Training History", "Steady improvement across five epochs")
add_table(slide, [
    ["Epoch", "Train Loss", "Train Acc", "Val Loss", "Val Acc", "Macro F1"],
    ["1", "1.0393", "65.23%", "0.7257", "75.45%", "72.07%"],
    ["2", "0.4898", "82.80%", "0.4628", "85.15%", "84.67%"],
    ["3", "0.3778", "86.52%", "0.2980", "89.09%", "88.84%"],
    ["4", "0.2733", "90.00%", "0.2796", "88.79%", "88.86%"],
    ["5", "0.2808", "90.08%", "0.2490", "90.61%", "90.54%"],
], 0.8, 1.65, 11.75, [1.25, 2.0, 2.0, 2.0, 2.0, 2.0], row_h=0.47, size=12, header_size=12)
add_bullets(slide, [
    "Epoch 5 produced the best checkpoint \u2014 90.61% validation accuracy, 0.249 validation loss.",
    "Validation F1 improved from 72.07% to 90.54%, showing balanced per-class learning.",
    "Train and validation curves stay close, so the frozen-backbone strategy did not overfit.",
], top=4.75, height=1.7, size=12.5, gap=7)
add_footer(slide, 11)


# ---------------------------------------------------------------- 12. scan flow
slide = new_slide()
add_header(slide, "How a Crop Scan Works", "From leaf photo to saved diagnosis in seconds")
steps = [
    ("Farmer uploads a leaf image", "drag-and-drop or file picker"),
    ("Validate format and size", "jpg, jpeg, png, webp, heic; max 25 MB"),
    ("Save with a unique scan ID", "e.g. scan_035_eb456864.png"),
    ("Preprocess the image", "resize 256 \u2192 center crop 224 \u2192 normalize"),
    ("Run MobileNetV3 inference", "softmax over 11 classes"),
    ("Check confidence", "below 55% \u2192 rescan recommended"),
    ("Map label to agronomic metadata", "pathogen, severity, stage, action"),
    ("Persist and display", "SQLite row + image URL + report"),
]
for i, (main, sub) in enumerate(steps):
    col = i % 2
    row = i // 2
    x = 0.8 + col * 6.15
    y = 1.62 + row * 1.28
    numbered_step(slide, i + 1, main, x, y, 5.75, size=13)
    add_text(slide, sub, x + 0.58, y + 0.5, 5.1, 0.35, size=10.5, color=MUTED)
add_footer(slide, 12)


# ---------------------------------------------------------------- 13. demo 1
content_slide(13, "Demo 1 \u2014 Dashboard & Scanner", [
    "Dashboard \u2014 total scans, healthy vs attention-needed, health score, average confidence.",
    "Recent activity \u2014 last six scans with thumbnail and diagnosis.",
    "Live micro-climate \u2014 temperature, humidity, wind, rain risk, soil temperature.",
    "Scanner \u2014 drag-and-drop upload, image preview, optional crop and symptom notes.",
    "States \u2014 empty state, loading state, success report, and error handling.",
    "Design \u2014 mobile-first layout with a Hindi/English language toggle.",
], kicker="Show the farmer's first screen and the scan upload experience", size=18, gap=12)


# ---------------------------------------------------------------- 14. demo 2
content_slide(14, "Demo 2 \u2014 Report & Crop ID", [
    "Diagnosis \u2014 crop, disease, confidence, severity, stage, and pathogen.",
    "Risk panel \u2014 spread risk, canopy loss, and immediate action plan.",
    "Top-3 candidates \u2014 lets the farmer compare visually similar diseases.",
    "Low confidence \u2014 below 55% shows \u201cUncertain Diagnosis / Rescan Recommended\u201d.",
    "Crop ID \u2014 sums class probabilities by species (tomato, potato, corn, rice).",
    "Botanical profile \u2014 scientific name, family, season, soil, water, cultivars, companions.",
    "Rejection \u2014 species confidence below 50% returns an unidentified-specimen message.",
], kicker="Turn a prediction into a decision the farmer can act on", size=17, gap=10)


# ---------------------------------------------------------------- 15. demo 3
content_slide(15, "Demo 3 \u2014 Nutrients & Irrigation", [
    "Nutrients \u2014 ICAR-style Recommended Dose of Fertilizers for five crops.",
    "Area-aware \u2014 converts kg/ha into the farmer's field area (acres/hectares).",
    "Deficiency rules \u2014 nitrogen, phosphorus, potassium, calcium, and magnesium symptoms.",
    "Dual options \u2014 organic remedy plus synthetic option with split application timing.",
    "Irrigation \u2014 ETc = Kc \u00d7 ET0 using FAO-56 crop coefficients and live weather.",
    "Water budget \u2014 80% effective rainfall; drip 90%, sprinkler 75%, flood 60% efficiency.",
    "Output \u2014 net depth, gross litres, and estimated valve runtime, with honest data labels.",
], kicker="Agronomic decision support, not just a disease label", size=16.5, gap=10)


# ---------------------------------------------------------------- 16. demo 4
content_slide(16, "Demo 4 \u2014 Weather & AI Assistant", [
    "Weather source \u2014 Open-Meteo current conditions plus a 7-day forecast.",
    "Agronomy fields \u2014 soil temperature at 0 cm and FAO-56 reference ET0.",
    "Localised \u2014 WMO weather codes described in Hindi and English, IST timestamps.",
    "Spray advisory \u2014 wind, rain probability, humidity, and temperature thresholds.",
    "Caching \u2014 10-minute in-memory cache per coordinate to reduce API calls.",
    "Assistant \u2014 Google Gemini called only from the backend; key never reaches the browser.",
    "Context \u2014 accepts crop, location, chat history, and the most recent diagnosis.",
    "Fallback \u2014 a curated offline knowledge base answers common disease, fertilizer, and irrigation questions.",
], kicker="Live field intelligence and a conversational agronomist", size=15.5, gap=8)


# ---------------------------------------------------------------- 17. demo 5
content_slide(17, "Demo 5 \u2014 History, Insights & Settings", [
    "History \u2014 user-scoped list of every scan with image, crop, disease, and date.",
    "Search \u2014 by crop, disease, or scan ID; filters for all, attention-needed, and healthy.",
    "Detail modal \u2014 full report with image and recommendations.",
    "Insights \u2014 real SQLite aggregation: crop rotation, pathogen exposure, active plots, confidence.",
    "Settings \u2014 name, location, language, farm name, main crop, and farm size.",
    "Profile photo \u2014 upload, replace, or remove; JPG/PNG/WebP, maximum 5 MB.",
    "Isolation \u2014 one farmer can never see another farmer's scans or dashboard.",
], kicker="Continuity: every diagnosis becomes part of the farm record", size=17, gap=10)


# ---------------------------------------------------------------- 18. database
slide = new_slide()
add_header(slide, "Database Design", "Three SQLAlchemy tables with clear ownership")
cards = [
    ("users", [
        "id  (PK, string)",
        "full_name",
        "email  (unique)",
        "password_hash",
        "location / language",
        "farm_name, main_crop, farm_size",
        "profile_photo_url",
        "created_at",
    ], 0.7, 1.65),
    ("user_sessions", [
        "id  (PK)",
        "user_id  (FK \u2192 users.id)",
        "token  (unique, indexed)",
        "created_at",
        "expires_at  (30 days)",
    ], 4.75, 1.65),
    ("scans", [
        "id  (PK, scan_001 \u2026)",
        "user_id  (FK, nullable)",
        "image_path",
        "crop_name, possible_issue",
        "confidence, severity, stage",
        "pathogen, spread_risk, canopy_loss",
        "immediate_action",
        "created_at",
    ], 8.8, 1.65),
]
for name, cols, x, y in cards:
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(3.8), Inches(3.45))
    card.fill.solid(); card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = LIGHT; card.line.width = Pt(1.25); card.shadow.inherit = False
    header = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(3.8), Inches(0.55))
    header.fill.solid(); header.fill.fore_color.rgb = DARK
    header.line.fill.background(); header.shadow.inherit = False
    add_text(slide, name, x + 0.18, y + 0.13, 3.55, 0.3, size=13.5, bold=True, color=WHITE)
    for i, col in enumerate(cols):
        add_text(slide, col, x + 0.2, y + 0.7 + i * 0.33, 3.5, 0.28, size=10.5, color=INK)
add_text(slide, "User 1 \u2500\u2500< Scan     \u2022     User 1 \u2500\u2500< UserSession     \u2022     cascade delete on user removal",
         0.8, 5.35, 11.8, 0.35, size=12, color=MUTED, align=PP_ALIGN.CENTER)
add_text(slide, "init_db() creates tables, applies lightweight migrations, seeds the demo user, and assigns orphaned scans.",
         0.8, 5.8, 11.8, 0.35, size=10.5, color=MUTED, align=PP_ALIGN.CENTER)
add_footer(slide, 18)


# ---------------------------------------------------------------- 19. security
content_slide(19, "Security & Authentication", [
    "Password hashing \u2014 PBKDF2-HMAC-SHA256, 100,000 iterations, random 16-byte salt.",
    "Constant-time comparison \u2014 secrets.compare_digest prevents timing attacks.",
    "Session tokens \u2014 secrets.token_urlsafe(32), stored in user_sessions with 30-day expiry.",
    "Bearer auth \u2014 Authorization header; protected routes return 401 without a valid token.",
    "Frontend guard \u2014 unauthenticated users are redirected to #login.",
    "Data isolation \u2014 scans and dashboard queries always filter by user_id.",
    "Secrets \u2014 .env is git-ignored; production keys live in Render environment variables.",
    "Known gaps \u2014 open CORS, no rate limiting, no email verification or reset mail (demo scope).",
], kicker="Designed like a real multi-user application, not a single-user demo", size=15.5, gap=9)


# ---------------------------------------------------------------- 20. testing
slide = new_slide()
add_header(slide, "Testing & Validation", "Seven automated suites plus a live end-to-end run")
add_table(slide, [
    ["Test suite", "Coverage"],
    ["test_all_9_modules.py", "Scanner, crop ID, nutrients, irrigation, weather, assistant, dashboard, history, insights"],
    ["test_auth_and_user_isolation.py", "Login, invalid password, registration, duplicates, protected routes, profile, logout, isolation"],
    ["test_e2e_full_flow.py", "Multipart scan upload and full API flow"],
    ["test_frontend_smoke.py", "All module files, route mapping, backend response shapes"],
    ["test_profile_photo.py", "Upload, replace, remove, validation, isolation"],
    ["test_ui_and_audit.py", "UI polish, auth, empty states, user scoping"],
    ["test_weather_consistency.py", "Single weather source, IST timestamps, spray labels"],
], 0.8, 1.6, 11.75, [3.15, 8.6], row_h=0.47, size=10.5, header_size=11)
add_text(slide, "Local combined-service check:  / 200  \u2022  /js/config.js 200  \u2022  /api/v1/health 200  \u2022  login OK  \u2022  scan saved (scan_035)",
         0.8, 6.05, 11.75, 0.35, size=10.5, color=MUTED, align=PP_ALIGN.CENTER)
add_footer(slide, 20)


# ---------------------------------------------------------------- 21. deployment
content_slide(21, "Deployment \u2014 Render + Docker", [
    "One service \u2014 FastAPI serves the UI, API, uploads, and /docs from the same URL.",
    "Docker image \u2014 python:3.11-slim, libgomp1, CPU-only PyTorch and torchvision wheels.",
    "Blueprint \u2014 render.yaml defines Docker runtime, free plan, Singapore region, and health check.",
    "Health check \u2014 /api/v1/health; auto-deploy runs on every push to main.",
    "Frontend config \u2014 js/config.js uses same-origin requests in production.",
    "Free-tier limits \u2014 0.1 CPU, 512 MB RAM, sleep after 15 minutes, ephemeral filesystem.",
    "Cause of limits \u2014 SQLite data and uploads reset on restart; persistent disk needs a paid plan.",
    "Scaling path \u2014 upgrade to 1c-2g if PyTorch model loading exceeds free-tier memory.",
], kicker="Live at: https://[your-service].onrender.com", size=15.5, gap=9)


# ---------------------------------------------------------------- 22. limitations + future
slide = new_slide()
add_header(slide, "Limitations & Future Scope", "What this version does, and what comes next")
# two panels
for x, title, color in [(0.75, "Current Limitations", AMBER), (6.8, "Future Scope", DARK2)]:
    hdr = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(1.62), Inches(5.8), Inches(0.5))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = color
    hdr.line.fill.background(); hdr.shadow.inherit = False
    add_text(slide, title, x + 0.2, 1.71, 5.4, 0.3, size=14, bold=True, color=WHITE)

add_bullets(slide, [
    "Only 4 crops and 11 classes are supported.",
    "PlantVillage-style images differ from real field photos.",
    "Small dataset and only 5 training epochs.",
    "No physical IoT soil or weather sensors.",
    "SQLite and uploads reset on free-tier redeploy.",
    "No email reset, rate limiting, or 2FA yet.",
], left=0.8, top=2.3, width=5.55, height=3.9, size=12, gap=8)
add_bullets(slide, [
    "Add more crops, diseases, and field images.",
    "Compare EfficientNet, ResNet, and Vision Transformers.",
    "Add Grad-CAM explanations for predictions.",
    "Export to ONNX or quantize for faster CPU inference.",
    "Move to PostgreSQL and S3/Cloudinary storage.",
    "Add email reset, 2FA, rate limiting, and stricter CORS.",
], left=6.85, top=2.3, width=5.55, height=3.9, size=12, gap=8)
add_text(slide, "The architecture is modular, so each improvement can be added without rewriting the system.",
         0.8, 6.4, 11.8, 0.3, size=10.5, color=MUTED, align=PP_ALIGN.CENTER, italic=True)
add_footer(slide, 22)


# ---------------------------------------------------------------- 23. conclusion
slide = new_slide()
add_header(slide, "Conclusion", "From a leaf photo to a farmer-friendly decision")
add_bullets(slide, [
    "End-to-end system \u2014 dataset, training, evaluation, API, UI, auth, and deployment.",
    "Strong validation results \u2014 90.61% Top-1, 98.79% Top-3, 90.54% macro F1.",
    "Actionable \u2014 not just a label: severity, risk, pathogen, and immediate steps.",
    "Transparent \u2014 measured weather, estimated irrigation, and AI predictions are clearly separated.",
    "Affordable \u2014 open-source stack, CPU inference, free weather API, single Render service.",
    "Extensible \u2014 modular services make it ready for more crops, field data, and real sensors.",
], top=1.7, height=4.4, size=15.5, gap=10)
add_text(slide, "The next step is a larger field dataset and production-grade storage, security, and monitoring.",
         0.95, 6.25, 11.4, 0.35, size=11, color=MUTED, italic=True)
add_footer(slide, 23)


# ---------------------------------------------------------------- 24. thank you
slide = new_slide(DARK)
for cx, cy, d, col in [(10.8, -1.0, 3.8, DARK2), (-1.0, 5.7, 2.4, DARK2), (11.6, 5.4, 2.8, DARK2)]:
    c = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(cx), Inches(cy), Inches(d), Inches(d))
    c.fill.solid(); c.fill.fore_color.rgb = col
    c.line.fill.background(); c.shadow.inherit = False

add_text(slide, "Thank You", 0.9, 1.35, 9.0, 1.0, size=54, bold=True, color=WHITE)
add_text(slide, "Questions & Discussion", 0.95, 2.45, 8.0, 0.55, size=24, color=LIGHT)
add_text(slide, "Live demo:  https://[your-service].onrender.com", 0.95, 3.55, 9.5, 0.4,
         size=14, color=WHITE)
add_text(slide, "Demo login:  ramesh@agrofield.ai  /  Password123!", 0.95, 4.0, 9.5, 0.4,
         size=14, color=LIGHT)
add_text(slide, "GitHub:  github.com/adarshkumar247/AgroAI", 0.95, 4.45, 9.5, 0.4,
         size=14, color=WHITE)
add_text(slide, "AgroAI \u2014 AI-Powered Smart Agriculture Assistant", 0.95, 6.45, 11.0, 0.35,
         size=11, color=RGBColor(0xA9, 0xCF, 0xA2))

prs.save("AgroAI_Presentation.pptx")
print(f"Saved AgroAI_Presentation.pptx with {len(prs.slides._sldIdLst)} slides")
