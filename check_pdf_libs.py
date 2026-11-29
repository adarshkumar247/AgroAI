import sys

# Try to convert markdown to PDF
try:
    import markdown
    from weasyprint import HTML
    print("weasyprint available")
except ImportError:
    print("weasyprint not available")

try:
    import fpdf
    print("fpdf available")
except ImportError:
    print("fpdf not available")

try:
    import reportlab
    print("reportlab available")
except ImportError:
    print("reportlab not available")
