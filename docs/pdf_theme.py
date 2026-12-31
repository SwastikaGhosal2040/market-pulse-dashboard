"""Shared look for the PDF documents: fonts, styles, tables and page furniture."""
import sys
from pathlib import Path

from PIL import Image
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Image as RLImage
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from branding import DARK_GREEN, GREEN, LOGO_LIGHT  # noqa: E402

FONT, BOLD = "Helvetica", "Helvetica-Bold"
for folder, regular, bold in [("C:/Windows/Fonts", "arial.ttf", "arialbd.ttf"),
                              ("/System/Library/Fonts/Supplemental", "Arial.ttf", "Arial Bold.ttf")]:
    if (Path(folder) / regular).exists():
        pdfmetrics.registerFont(TTFont("Body", str(Path(folder) / regular)))
        pdfmetrics.registerFont(TTFont("Body-Bold", str(Path(folder) / bold)))
        pdfmetrics.registerFontFamily("Body", normal="Body", bold="Body-Bold", italic="Body", boldItalic="Body-Bold")
        FONT, BOLD = "Body", "Body-Bold"
        break

INK, MUTED, LINE, CARD = (colors.HexColor(c) for c in ("#16191d", "#6b7280", "#e5e7eb", "#f3f6fb"))
ACCENT = colors.HexColor(GREEN)
WIDTH = A4[0] - 36 * mm
BODY = ParagraphStyle("body", fontName=FONT, fontSize=10, leading=14.5, textColor=INK, spaceAfter=6)
H1 = ParagraphStyle("h1", fontName=BOLD, fontSize=17, leading=21, textColor=INK, spaceAfter=8)
H2 = ParagraphStyle("h2", fontName=BOLD, fontSize=12, leading=15, textColor=ACCENT, spaceBefore=8, spaceAfter=5)
CAPTION = ParagraphStyle("caption", parent=BODY, fontSize=8.3, leading=11, textColor=MUTED, spaceAfter=9)
CELL = ParagraphStyle("cell", parent=BODY, fontSize=8.4, leading=10.6, spaceAfter=0)
CELL_R = ParagraphStyle("cell_r", parent=CELL, alignment=2)
BULLET = ParagraphStyle("bullet", parent=BODY, leftIndent=12, bulletIndent=2, spaceAfter=4)


def para(text, style=BODY):
    return Paragraph(text, style)


def bullets(items):
    return [Paragraph(t, BULLET, bulletText="•") for t in items]


def picture(path, caption, max_h=120 * mm):
    w, h = Image.open(path).size
    width = min(WIDTH, max_h * w / h)
    return KeepTogether([RLImage(str(path), width=width, height=width * h / w), para(caption, CAPTION)])


def table(rows, widths, numeric_from=1):
    data = [[para(f"<b>{v}</b>" if i == 0 else str(v), CELL_R if j >= numeric_from else CELL)
             for j, v in enumerate(row)] for i, row in enumerate(rows)]
    t = Table(data, colWidths=[w * WIDTH / sum(widths) for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("LINEBELOW", (0, 0), (-1, -1), .4, LINE), ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                           ("BACKGROUND", (0, 0), (-1, 0), CARD), ("TOPPADDING", (0, 0), (-1, -1), 3.5),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]))
    return t


def build(path, title, subtitle, story):
    def cover(c, doc):
        w, h = A4
        c.setFillColor(colors.HexColor(DARK_GREEN))
        c.rect(0, 0, w, h, stroke=0, fill=1)
        lw, lh = Image.open(LOGO_LIGHT).size
        c.drawImage(LOGO_LIGHT, 22 * mm, h - 38 * mm, 12 * mm * lw / lh, 12 * mm, mask="auto")
        c.setFillColor(colors.HexColor("#fbbf24"))
        c.rect(22 * mm, h - 108 * mm, 24 * mm, 1.6 * mm, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont(BOLD, 34)
        c.drawString(22 * mm, h - 90 * mm, title)
        c.setFont(FONT, 13)
        for i, line in enumerate(subtitle):
            c.drawString(22 * mm, h - (122 + 7 * i) * mm, line)
        c.setFont(FONT, 9)
        c.drawString(22 * mm, 20 * mm, "Data: Yahoo Finance via yfinance. For learning and research only, not investment advice.")

    def page(c, doc):
        c.setStrokeColor(LINE)
        c.line(18 * mm, 14 * mm, A4[0] - 18 * mm, 14 * mm)
        c.setFillColor(MUTED)
        c.setFont(FONT, 8)
        c.drawString(18 * mm, 9.5 * mm, title)
        c.drawRightString(A4[0] - 18 * mm, 9.5 * mm, f"Page {doc.page}")

    doc = SimpleDocTemplate(str(path), pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm, topMargin=18 * mm,
                            bottomMargin=20 * mm, title=title, author="", creator="", subject="")
    doc.build([Spacer(1, 1), PageBreak()] + story, onFirstPage=cover, onLaterPages=page)
    print("Saved", Path(path).name)
