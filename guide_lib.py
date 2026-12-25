"""Layout engine and visual system for the personal computer repair field guide."""
from __future__ import annotations

import os
import re
from xml.sax.saxutils import escape as xml_escape

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Flowable,
    Frame,
    HRFlowable,
    Image,
    KeepTogether,
    NextPageTemplate,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    XPreformatted,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE_DIR, "assets")

PAGE_W, PAGE_H = letter
MARGIN_L = MARGIN_R = 44
MARGIN_T = 64
MARGIN_B = 48
CONTENT_W = PAGE_W - MARGIN_L - MARGIN_R
CONTENT_H = PAGE_H - MARGIN_T - MARGIN_B

# Blue, black, and white working palette.
NAVY = HexColor("#07142B")
NAVY_2 = HexColor("#0B1E3E")
INK = HexColor("#0C1D35")
BLUE = HexColor("#1F5FBF")
BLUE_BRIGHT = HexColor("#2F7BEA")
ELECTRIC = HexColor("#4D9BFF")
PULSE = HexColor("#18C4FF")
SKY = HexColor("#EAF3FF")
SKY_2 = HexColor("#F4F8FE")
SLATE = HexColor("#4D5F78")
MUTED = HexColor("#73839A")
LINE = HexColor("#D7E2F0")
LINE_SOFT = HexColor("#E8EEF6")
WHITE = HexColor("#FFFFFF")
PAPER = HexColor("#FBFCFE")
AMBER = HexColor("#C77A00")
AMBER_BG = HexColor("#FFF7E7")
AMBER_LINE = HexColor("#F2B441")
RED = HexColor("#B42318")
RED_BG = HexColor("#FDEDEA")
RED_LINE = HexColor("#E4544B")
GREEN = HexColor("#08704D")
GREEN_BG = HexColor("#EAF7F1")
GREEN_LINE = HexColor("#22A574")
PURPLE = HexColor("#5637B8")
PURPLE_BG = HexColor("#F0ECFF")
PURPLE_LINE = HexColor("#7C61DB")

# ---------------------------------------------------------------------------
# Fonts
# ---------------------------------------------------------------------------
FONT_FILES = {
    "Barlow": "Barlow-Regular.ttf",
    "Barlow-Med": "Barlow-Medium.ttf",
    "Barlow-Semi": "Barlow-SemiBold.ttf",
    "Barlow-Bold": "Barlow-Bold.ttf",
    "Barlow-Italic": "Barlow-Italic.ttf",
    "Barlow-BoldItalic": "Barlow-BoldItalic.ttf",
    "BarlowCond": "BarlowCondensed-Bold.ttf",
    "BarlowCond-Semi": "BarlowCondensed-SemiBold.ttf",
    "Mono": "JetBrainsMono-Regular.ttf",
}
for _name, _file in FONT_FILES.items():
    pdfmetrics.registerFont(TTFont(_name, os.path.join(ASSETS, _file)))
pdfmetrics.registerFontFamily(
    "Barlow", normal="Barlow", bold="Barlow-Bold", italic="Barlow-Italic", boldItalic="Barlow-BoldItalic"
)

# ---------------------------------------------------------------------------
# Paragraph styles
# ---------------------------------------------------------------------------
STYLES: dict[str, ParagraphStyle] = {}
STYLES["Body"] = ParagraphStyle(
    "Body", fontName="Barlow", fontSize=9.25, leading=12.55, textColor=INK, spaceAfter=4.2
)
STYLES["Lead"] = ParagraphStyle(
    "Lead", fontName="Barlow-Med", fontSize=10.5, leading=14.4, textColor=NAVY, spaceAfter=7
)
STYLES["BodySmall"] = ParagraphStyle(
    "BodySmall", fontName="Barlow", fontSize=8.45, leading=11.2, textColor=INK, spaceAfter=3
)
STYLES["BodyTiny"] = ParagraphStyle(
    "BodyTiny", fontName="Barlow", fontSize=7.55, leading=9.8, textColor=INK, spaceAfter=2
)
STYLES["Bullet"] = ParagraphStyle(
    "Bullet", parent=STYLES["Body"], leftIndent=11, bulletIndent=1, bulletFontName="Barlow-Bold",
    bulletFontSize=9, bulletColor=BLUE_BRIGHT, spaceAfter=2.4
)
STYLES["BulletSmall"] = ParagraphStyle(
    "BulletSmall", parent=STYLES["BodySmall"], leftIndent=10, bulletIndent=1, bulletFontName="Barlow-Bold",
    bulletFontSize=8.2, bulletColor=BLUE_BRIGHT, spaceAfter=1.8
)
STYLES["H3"] = ParagraphStyle(
    "H3", fontName="Barlow-Bold", fontSize=10.2, leading=12.8, textColor=BLUE, spaceBefore=5, spaceAfter=2.5
)
STYLES["H3Tight"] = ParagraphStyle(
    "H3Tight", parent=STYLES["H3"], spaceBefore=2, spaceAfter=1.5
)
STYLES["CalloutTitle"] = ParagraphStyle(
    "CalloutTitle", fontName="Barlow-Bold", fontSize=7.8, leading=9.6, textColor=BLUE, spaceAfter=2.2
)
STYLES["CalloutBody"] = ParagraphStyle(
    "CalloutBody", fontName="Barlow", fontSize=8.62, leading=11.45, textColor=INK
)
STYLES["CalloutBodySmall"] = ParagraphStyle(
    "CalloutBodySmall", fontName="Barlow", fontSize=8.15, leading=10.75, textColor=INK
)
STYLES["Table"] = ParagraphStyle(
    "Table", fontName="Barlow", fontSize=8.12, leading=10.15, textColor=INK
)
STYLES["TableSmall"] = ParagraphStyle(
    "TableSmall", fontName="Barlow", fontSize=7.55, leading=9.35, textColor=INK
)
STYLES["TableTiny"] = ParagraphStyle(
    "TableTiny", fontName="Barlow", fontSize=7.15, leading=8.8, textColor=INK
)
STYLES["TableHeader"] = ParagraphStyle(
    "TableHeader", fontName="Barlow-Bold", fontSize=7.45, leading=9.0, textColor=WHITE
)
STYLES["TableHeaderSmall"] = ParagraphStyle(
    "TableHeaderSmall", fontName="Barlow-Bold", fontSize=6.95, leading=8.3, textColor=WHITE
)
STYLES["TableCode"] = ParagraphStyle(
    "TableCode", fontName="Mono", fontSize=7.15, leading=9.25, textColor=NAVY
)
STYLES["TableCodeSmall"] = ParagraphStyle(
    "TableCodeSmall", fontName="Mono", fontSize=6.65, leading=8.6, textColor=NAVY
)
STYLES["TableBold"] = ParagraphStyle(
    "TableBold", fontName="Barlow-Semi", fontSize=8.12, leading=10.15, textColor=NAVY
)
STYLES["TableBoldSmall"] = ParagraphStyle(
    "TableBoldSmall", fontName="Barlow-Semi", fontSize=7.55, leading=9.35, textColor=NAVY
)
STYLES["Caption"] = ParagraphStyle(
    "Caption", fontName="Barlow-Italic", fontSize=7.35, leading=9.5, textColor=SLATE, spaceBefore=2, spaceAfter=4
)
STYLES["Code"] = ParagraphStyle(
    "Code", fontName="Mono", fontSize=7.35, leading=10.3, textColor=HexColor("#E7F1FF")
)
STYLES["CodeSmall"] = ParagraphStyle(
    "CodeSmall", fontName="Mono", fontSize=6.7, leading=9.3, textColor=HexColor("#E7F1FF")
)
STYLES["CodeLabel"] = ParagraphStyle(
    "CodeLabel", fontName="Barlow-Bold", fontSize=7.0, leading=8.6, textColor=HexColor("#7FC4FF"), spaceAfter=3
)
STYLES["StepTitle"] = ParagraphStyle(
    "StepTitle", fontName="Barlow-Semi", fontSize=8.85, leading=11.2, textColor=NAVY
)
STYLES["StepBody"] = ParagraphStyle(
    "StepBody", fontName="Barlow", fontSize=8.7, leading=11.3, textColor=INK
)
STYLES["StepNum"] = ParagraphStyle(
    "StepNum", fontName="Barlow-Bold", fontSize=9.5, leading=11.5, textColor=WHITE, alignment=TA_CENTER
)
STYLES["TocNum"] = ParagraphStyle(
    "TocNum", fontName="Barlow-Bold", fontSize=8.0, leading=10, textColor=BLUE_BRIGHT, alignment=TA_CENTER
)
STYLES["TocTitle"] = ParagraphStyle(
    "TocTitle", fontName="Barlow-Med", fontSize=9.35, leading=11.2, textColor=NAVY
)
STYLES["TocPage"] = ParagraphStyle(
    "TocPage", fontName="Barlow-Bold", fontSize=9.2, leading=11, textColor=BLUE, alignment=TA_RIGHT
)
STYLES["IndexTerm"] = ParagraphStyle(
    "IndexTerm", fontName="Barlow", fontSize=8.15, leading=9.8, textColor=INK
)
STYLES["IndexPage"] = ParagraphStyle(
    "IndexPage", fontName="Barlow-Bold", fontSize=8.15, leading=9.8, textColor=BLUE, alignment=TA_RIGHT
)
STYLES["KPILabel"] = ParagraphStyle(
    "KPILabel", fontName="Barlow-Bold", fontSize=6.7, leading=8.0, textColor=BLUE
)
STYLES["KPIValue"] = ParagraphStyle(
    "KPIValue", fontName="BarlowCond", fontSize=16, leading=18, textColor=NAVY
)
STYLES["KPIBody"] = ParagraphStyle(
    "KPIBody", fontName="Barlow", fontSize=7.5, leading=9.2, textColor=SLATE
)
STYLES["White"] = ParagraphStyle(
    "White", fontName="Barlow", fontSize=8.8, leading=11.6, textColor=WHITE
)


def st(name: str) -> ParagraphStyle:
    return STYLES[name]


def P(text: str, style: str = "Body") -> Paragraph:
    return Paragraph(text, st(style))


def B(items, style: str = "Bullet") -> list[Paragraph]:
    return [Paragraph(x, st(style), bulletText="•") for x in items]


def numbered(items, style: str = "Body", start: int = 1) -> list[Paragraph]:
    out = []
    for i, x in enumerate(items, start):
        out.append(Paragraph(x, st(style), bulletText=f"{i}."))
    return out


# ---------------------------------------------------------------------------
# Tables and content blocks
# ---------------------------------------------------------------------------
def _cell(value, style="Table") -> Flowable:
    if isinstance(value, Flowable):
        return value
    if value is None:
        value = ""
    return Paragraph(str(value), st(style))


def make_table(
    data,
    widths,
    header: bool = True,
    *,
    header_bg=NAVY,
    font: str = "Table",
    header_font: str | None = None,
    zebra: bool = True,
    zebra_bg=SKY_2,
    first_col_bold: bool = False,
    col_styles: dict | None = None,
    aligns: dict | None = None,
    pad_v: float = 3.3,
    pad_h: float = 5.0,
    line_color=LINE,
    line_width: float = 0.55,
    keep_together: bool = False,
    repeat: bool = True,
    row_bgs: dict | None = None,
    span: list | None = None,
    radius_bg=None,
) -> Table:
    """Build a styled table. Cells may be strings or flowables."""
    col_styles = col_styles or {}
    aligns = aligns or {}
    header_font = header_font or ("TableHeader" if font == "Table" else "TableHeaderSmall")
    rows = []
    for r, row in enumerate(data):
        out_row = []
        for c, val in enumerate(row):
            if r == 0 and header:
                out_row.append(_cell(val, header_font))
            else:
                cstyle = col_styles.get(c, font)
                if first_col_bold and c == 0:
                    cstyle = "TableBold" if font == "Table" else "TableBoldSmall"
                out_row.append(_cell(val, cstyle))
        rows.append(out_row)
    t = Table(rows, colWidths=widths, repeatRows=1 if (header and repeat) else 0, hAlign="LEFT", splitByRow=1)
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), pad_h),
        ("RIGHTPADDING", (0, 0), (-1, -1), pad_h),
        ("TOPPADDING", (0, 0), (-1, -1), pad_v),
        ("BOTTOMPADDING", (0, 0), (-1, -1), pad_v),
    ]
    if header:
        cmds += [
            ("BACKGROUND", (0, 0), (-1, 0), header_bg),
            ("LINEBELOW", (0, 0), (-1, 0), 0.8, BLUE_BRIGHT),
        ]
    for r in range(1, len(rows)):
        if r > 0:
            cmds.append(("LINEBELOW", (0, r), (-1, r), line_width, line_color))
        if row_bgs and r in row_bgs:
            cmds.append(("BACKGROUND", (0, r), (-1, r), row_bgs[r]))
        elif zebra and r % 2 == 0:
            cmds.append(("BACKGROUND", (0, r), (-1, r), zebra_bg))
    for c, al in aligns.items():
        cmds.append(("ALIGN", (c, 0), (c, -1), al))
    if span:
        for cmd in span:
            cmds.append(cmd)
    t.setStyle(TableStyle(cmds))
    return t


def callout(title: str, body, kind: str = "info", *, space_before: float = 4, space_after: float = 5,
            small: bool = False, pad_v: float | None = None) -> Table:
    kinds = {
        "info": (SKY, BLUE, BLUE),
        "tip": (GREEN_BG, GREEN_LINE, GREEN),
        "warning": (AMBER_BG, AMBER_LINE, AMBER),
        "danger": (RED_BG, RED_LINE, RED),
        "purple": (PURPLE_BG, PURPLE_LINE, PURPLE),
    }
    bg, bar, fg = kinds.get(kind, kinds["info"])
    body_style = "CalloutBodySmall" if small else "CalloutBody"
    if isinstance(body, str):
        content = [Paragraph(body, st(body_style))]
    else:
        content = []
        for item in body:
            if isinstance(item, Flowable):
                content.append(item)
            else:
                content.append(Paragraph(item, st(body_style)))
    title_style = ParagraphStyle(
        f"ct_{kind}_{id(title)}", parent=st("CalloutTitle"), textColor=fg
    )
    flow = [Paragraph(title.upper(), title_style)] + content
    top_pad, bot_pad = (6.5, 6.8) if pad_v is None else (pad_v, pad_v)
    t = Table([[flow]], colWidths=[CONTENT_W], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg),
        ("LINEBEFORE", (0, 0), (0, -1), 3.2, bar),
        ("LEFTPADDING", (0, 0), (-1, -1), 10),
        ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), top_pad),
        ("BOTTOMPADDING", (0, 0), (-1, -1), bot_pad),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return KeepTogether([Spacer(1, space_before), t, Spacer(1, space_after)])


def steps(items, *, two_col: bool = False, width: float = CONTENT_W, font_size: str = "normal",
          space_before: float = 2, space_after: float = 4, pad_v: float | None = None) -> Table:
    """Numbered steps. Each item is a string (may contain <b> and <br/>)."""
    two_pad = 3.2 if pad_v is None else pad_v
    one_top, one_bot = (3.4, 3.6) if pad_v is None else (pad_v, pad_v)

    def style_item(i, text):
        sty = "StepBody" if font_size == "normal" else "CalloutBodySmall"
        return Paragraph(text, st(sty))

    if two_col:
        half = int((len(items) + 1) / 2)
        left, right = items[:half], items[half:]
        ncol = (width - 36) / 2
        rows = []
        for i in range(half):
            ltxt = style_item(i, left[i]) if i < len(left) else ""
            rtxt = style_item(i, right[i]) if i < len(right) else ""
            rows.append([
                Paragraph(str(i + 1), st("StepNum")), ltxt,
                Paragraph(str(i + half + 1), st("StepNum")) if i < len(right) else "", rtxt,
            ])
        t = Table(rows, colWidths=[19, ncol, 19, ncol], hAlign="LEFT", repeatRows=0)
        cmds = [
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), two_pad), ("BOTTOMPADDING", (0, 0), (-1, -1), two_pad),
            ("BACKGROUND", (0, 0), (0, -1), BLUE), ("BACKGROUND", (2, 0), (2, -1), BLUE),
            ("LINEBELOW", (0, 0), (1, -1), 1.2, WHITE), ("LINEBELOW", (2, 0), (3, -1), 1.2, WHITE),
            ("TEXTCOLOR", (0, 0), (0, -1), WHITE), ("TEXTCOLOR", (2, 0), (2, -1), WHITE),
        ]
        t.setStyle(TableStyle(cmds))
        return KeepTogether([Spacer(1, space_before), t, Spacer(1, space_after)])

    rows = [[Paragraph(str(i), st("StepNum")), style_item(i, txt)] for i, txt in enumerate(items, 1)]
    t = Table(rows, colWidths=[22, width - 22], hAlign="LEFT", repeatRows=0)
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (0, -1), 0), ("RIGHTPADDING", (0, 0), (0, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), one_top), ("BOTTOMPADDING", (0, 0), (-1, -1), one_bot),
        ("BACKGROUND", (0, 0), (0, -1), BLUE),
        ("LEFTPADDING", (1, 0), (1, -1), 7), ("RIGHTPADDING", (1, 0), (1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -1), 1.5, WHITE),
    ]))
    return KeepTogether([Spacer(1, space_before), t, Spacer(1, space_after)])


def _code_text(lines) -> str:
    if isinstance(lines, str):
        lines = lines.split("\n")
    out = []
    for line in lines:
        s = xml_escape(line.replace("\t", "    "))
        # Preserve leading spaces in Paragraph XML.
        m = re.match(r"^( +)(.*)$", s)
        if m:
            s = "&nbsp;" * len(m.group(1)) + m.group(2)
        out.append(s)
    return "\n".join(out)


def codebox(lines, label: str | None = None, *, width: float = CONTENT_W, small: bool = False,
            space_before: float = 3, space_after: float = 5, pad_v: float | None = None) -> Table:
    style = "CodeSmall" if small else "Code"
    body = XPreformatted(_code_text(lines), st(style))
    content = []
    if label:
        content.append(Paragraph(label.upper(), st("CodeLabel")))
    content.append(body)
    top_pad, bot_pad = (7, 7.5) if pad_v is None else (pad_v, pad_v)
    t = Table([[content]], colWidths=[width], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), top_pad), ("BOTTOMPADDING", (0, 0), (-1, -1), bot_pad),
        ("LINEBEFORE", (0, 0), (0, -1), 3, PULSE),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return KeepTogether([Spacer(1, space_before), t, Spacer(1, space_after)])


def checklist(items, cols: int = 2, *, width: float = CONTENT_W, style: str = "BodySmall",
              space_before: float = 1, space_after: float = 3) -> Table:
    checkbox = '<font name="Mono" color="#1F5FBF" size="9">□</font>&nbsp;&nbsp;'
    rows = []
    per = (len(items) + cols - 1) // cols
    for r in range(per):
        row = []
        for c in range(cols):
            idx = c * per + r
            row.append(Paragraph(checkbox + items[idx], st(style)) if idx < len(items) else "")
        rows.append(row)
    colw = width / cols
    t = Table(rows, colWidths=[colw] * cols, hAlign="LEFT")
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 2.2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.2),
    ]))
    return KeepTogether([Spacer(1, space_before), t, Spacer(1, space_after)])


def compare_box(good_title, good_items, bad_title, bad_items, *,
                good_label="DO", bad_label="AVOID", width: float = CONTENT_W,
                space_before: float = 4, space_after: float = 5) -> Table:
    def side(label, title, items, fg, bg, bar):
        content = [Paragraph(label.upper() + "  /  " + title, ParagraphStyle(
            "cmp" + label + str(id(items)), fontName="Barlow-Bold", fontSize=8.1, leading=10.3, textColor=fg,
            spaceAfter=3))]
        for item in items:
            content.append(Paragraph(item, ParagraphStyle(
                "cmpb" + label + str(id(item)) + str(len(content)), fontName="Barlow", fontSize=8.15, leading=10.55,
                textColor=INK, leftIndent=9, bulletIndent=0, bulletFontName="Barlow-Bold", bulletFontSize=8.2,
                bulletColor=fg, spaceAfter=1.8), bulletText="•"))
        return content

    left = side(good_label, good_title, good_items, GREEN, GREEN_BG, GREEN_LINE)
    right = side(bad_label, bad_title, bad_items, RED, RED_BG, RED_LINE)
    gap = 10
    w = (width - gap) / 2
    t = Table([[left, "", right]], colWidths=[w, gap, w], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, 0), GREEN_BG), ("LINEBEFORE", (0, 0), (0, 0), 3, GREEN_LINE),
        ("BACKGROUND", (2, 0), (2, 0), RED_BG), ("LINEBEFORE", (2, 0), (2, 0), 3, RED_LINE),
        ("LEFTPADDING", (0, 0), (0, 0), 9), ("RIGHTPADDING", (0, 0), (0, 0), 8),
        ("LEFTPADDING", (2, 0), (2, 0), 9), ("RIGHTPADDING", (2, 0), (2, 0), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return KeepTogether([Spacer(1, space_before), t, Spacer(1, space_after)])


def kpi_row(items, widths=None, *, space_before: float = 3, space_after: float = 5) -> Table:
    """items: list of (label, value, note)."""
    n = len(items)
    widths = widths or [CONTENT_W / n] * n
    cells = []
    for label, value, note in items:
        cells.append([
            Paragraph(label.upper(), st("KPILabel")),
            Paragraph(value, st("KPIValue")),
            Paragraph(note, st("KPIBody")),
        ])
    t = Table([cells], colWidths=widths, hAlign="LEFT")
    cmds = [
        ("BACKGROUND", (0, 0), (-1, -1), SKY_2), ("BOX", (0, 0), (-1, -1), 0.5, LINE),
        ("INNERGRID", (0, 0), (-1, -1), 0.5, WHITE), ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEABOVE", (0, 0), (-1, 0), 2, BLUE_BRIGHT),
    ]
    t.setStyle(TableStyle(cmds))
    return KeepTogether([Spacer(1, space_before), t, Spacer(1, space_after)])


def spacer(h: float = 4) -> Spacer:
    return Spacer(1, h)


def side_by_side(left, right, left_w: float = 300, gap: float = 12, *, space_before: float = 2,
                 space_after: float = 4, valign: str = "TOP") -> Table:
    """Place two flowables (or lists of flowables) side by side."""
    def _flat(value):
        if isinstance(value, KeepTogether):
            out = []
            for child in value._content:
                out.extend(_flat(child))
            return out
        return [value]

    l = []
    for item in (left if isinstance(left, list) else [left]):
        l.extend(_flat(item))
    r = []
    for item in (right if isinstance(right, list) else [right]):
        r.extend(_flat(item))
    t = Table([[l, "", r]], colWidths=[left_w, gap, CONTENT_W - left_w - gap], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), valign),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
    ]))
    return KeepTogether([Spacer(1, space_before), t, Spacer(1, space_after)])


def sidebar_box(title: str, items, kind: str = "info", *, width: float = 180, label: str | None = None,
                pad_v: float | None = None) -> Table:
    """A compact side panel. items may be strings (bulleted) or flowables."""
    kinds = {
        "info": (SKY, BLUE, BLUE), "tip": (GREEN_BG, GREEN_LINE, GREEN),
        "warning": (AMBER_BG, AMBER_LINE, AMBER), "danger": (RED_BG, RED_LINE, RED),
        "purple": (PURPLE_BG, PURPLE_LINE, PURPLE), "navy": (NAVY, BLUE_BRIGHT, WHITE),
    }
    bg, bar, fg = kinds.get(kind, kinds["info"])
    content = [Paragraph((label or kind).upper() + "  /  " + title, ParagraphStyle(
        "sbt" + str(id(items)) + title[:8], fontName="Barlow-Bold", fontSize=7.6, leading=9.6, textColor=fg,
        spaceAfter=3.2))]
    body_color = WHITE if kind == "navy" else INK
    body_style = ParagraphStyle("sbTmp" + str(id(items)), fontName="Barlow", fontSize=8.0, leading=10.4,
                                textColor=body_color, leftIndent=9, bulletIndent=0, spaceAfter=1.9,
                                bulletFontName="Barlow-Bold", bulletColor=fg)
    for item in items:
        if isinstance(item, Flowable):
            content.append(item)
        else:
            content.append(Paragraph(item, body_style, bulletText="•"))
    top_pad, bot_pad = (6, 6.5) if pad_v is None else (pad_v, pad_v)
    t = Table([[content]], colWidths=[width], hAlign="LEFT")
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), bg), ("LINEBEFORE", (0, 0), (0, -1), 3, bar),
        ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 7),
        ("TOPPADDING", (0, 0), (-1, -1), top_pad),
        ("BOTTOMPADDING", (0, 0), (-1, -1), bot_pad),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    return t


def rule(space_before: float = 2, space_after: float = 4, color=LINE, thickness: float = 0.6) -> HRFlowable:
    return HRFlowable(width="100%", thickness=thickness, color=color, spaceBefore=space_before, spaceAfter=space_after)


# ---------------------------------------------------------------------------
# Headings and anchors
# ---------------------------------------------------------------------------
class ChapterHeader(Flowable):
    """Blue chapter opener band. Registers the chapter with the document."""

    def __init__(self, num: str, title: str, subtitle: str, anchor: str):
        super().__init__()
        self.num = num
        self.title = title
        self.subtitle = subtitle
        self.anchor = anchor
        self.width = CONTENT_W
        self.height = 64

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        w, h = self.width, self.height
        c.saveState()
        c.setFillColor(SKY)
        c.rect(0, 0, w, h, fill=1, stroke=0)
        c.setFillColor(BLUE)
        c.rect(0, 0, 62, h, fill=1, stroke=0)
        c.setFillColor(WHITE)
        c.setFont("BarlowCond", 31)
        c.drawCentredString(31, 21, self.num)
        c.setFillColor(NAVY)
        c.setFont("BarlowCond", 25.5)
        c.drawString(77, 29, self.title)
        c.setFillColor(SLATE)
        c.setFont("Barlow-Med", 8.3)
        c.drawString(78, 14, self.subtitle)
        # Decorative pulse trace at right.
        c.setStrokeColor(HexColor("#B9D5FF"))
        c.setLineWidth(1.05)
        c.setLineCap(1); c.setLineJoin(1)
        y = 37
        pts = []
        x0 = w - 132
        for dx, dy in [(0, 0), (16, 0), (22, 9), (28, -12), (35, 17), (42, -15), (49, 6), (56, 0), (78, 0)]:
            pts.append((x0 + dx, y + dy))
        p = c.beginPath()
        p.moveTo(*pts[0])
        for pt in pts[1:]:
            p.lineTo(*pt)
        c.drawPath(p, stroke=1, fill=0)
        c.setFillColor(BLUE_BRIGHT)
        c.circle(x0 + 35, y + 17, 1.8, fill=1, stroke=0)
        c.restoreState()

    def getSpaceBefore(self):
        return 0

    def getSpaceAfter(self):
        return 8


class SectionTitle(Flowable):
    """Section heading with blue side bar; records an index anchor."""

    def __init__(self, text: str, anchor: str | None = None, *, size: float = 15.0, space_before: float = 9,
                 space_after: float = 4.2, color=NAVY):
        super().__init__()
        self.text = text
        self.anchor = anchor
        self.width = CONTENT_W
        self.height = size + 7
        self.size = size
        self._sb = space_before
        self._sa = space_after
        self.color = color

    def wrap(self, aw, ah):
        return self.width, self.height

    def draw(self):
        c = self.canv
        c.saveState()
        c.setFillColor(BLUE_BRIGHT)
        c.rect(0, 1.5, 3.6, self.height - 2, fill=1, stroke=0)
        c.setFillColor(self.color)
        c.setFont("BarlowCond", self.size)
        c.drawString(11, 6, self.text)
        c.restoreState()

    def getSpaceBefore(self):
        return self._sb

    def getSpaceAfter(self):
        return self._sa


class TocMarker(Flowable):
    """Zero-height marker used to record the page of a front-matter item."""

    def __init__(self, anchor: str):
        super().__init__()
        self.anchor = anchor
        self.width = 0
        self.height = 0

    def wrap(self, aw, ah):
        return 0, 0

    def draw(self):
        pass


class Anchor(Flowable):
    """Zero-height page anchor for the Quick Find index."""

    def __init__(self, key: str):
        super().__init__()
        self.key = key
        self.width = 0
        self.height = 0

    def wrap(self, aw, ah):
        return 0, 0

    def draw(self):
        pass


# ---------------------------------------------------------------------------
# Page painting
# ---------------------------------------------------------------------------
def draw_pulse(c, x, y, scale=1.0, color=SKY, width=1.0, alpha=1.0):
    c.saveState()
    c.setStrokeColor(color)
    c.setStrokeAlpha(alpha)
    c.setFillAlpha(alpha)
    c.setLineWidth(width * scale)
    c.setLineCap(1)
    c.setLineJoin(1)
    pts = [(0, 0), (18, 0), (27, 13), (37, -21), (49, 30), (61, -27), (72, 10), (82, 0), (116, 0)]
    p = c.beginPath()
    p.moveTo(x + pts[0][0] * scale, y + pts[0][1] * scale)
    for px, py in pts[1:]:
        p.lineTo(x + px * scale, y + py * scale)
    c.drawPath(p, stroke=1, fill=0)
    c.restoreState()


def draw_cover(c: canvas.Canvas, doc):
    c.saveState()
    # Deep navy base.
    c.setFillColor(NAVY)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    # Blue atmospheric gradients.
    c.saveState()
    p = c.beginPath()
    p.rect(0, 0, PAGE_W, PAGE_H)
    c.clipPath(p, stroke=0, fill=0)
    c.linearGradient(0, PAGE_H, PAGE_W, 0, [HexColor("#0D2A5C"), HexColor("#07142B"), HexColor("#040B18")],
                     positions=[0, 0.5, 1], extend=True)
    c.setFillColor(HexColor("#1558C9"))
    c.setFillAlpha(0.18)
    c.circle(PAGE_W * 0.82, PAGE_H * 0.18, 280, fill=1, stroke=0)
    c.circle(PAGE_W * 0.05, PAGE_H * 0.9, 190, fill=1, stroke=0)
    c.setFillColor(HexColor("#35A8FF"))
    c.setFillAlpha(0.09)
    c.circle(PAGE_W * 0.55, PAGE_H * 0.12, 230, fill=1, stroke=0)
    c.restoreState()

    # Faint circuit traces in the corners.
    c.saveState()
    c.setStrokeColor(HexColor("#4D9BFF"))
    c.setStrokeAlpha(0.20)
    c.setLineWidth(0.7)
    for y in [690, 718, 746]:
        c.line(0, y, 104, y); c.line(104, y, 126, y + 14); c.line(126, y + 14, 180, y + 14)
        c.circle(182, y + 14, 2.2, stroke=1, fill=0)
    for y in [95, 122, 148]:
        c.line(PAGE_W, y, PAGE_W - 75, y); c.line(PAGE_W - 75, y, PAGE_W - 96, y - 15)
        c.line(PAGE_W - 96, y - 15, PAGE_W - 162, y - 15)
        c.circle(PAGE_W - 164, y - 15, 2.2, stroke=1, fill=0)
    # Dot grid.
    c.setFillColor(HexColor("#5AA5FF")); c.setFillAlpha(0.16)
    for gx in range(26, int(PAGE_W), 24):
        for gy in range(420, 500, 24):
            c.circle(gx, gy, 0.7, fill=1, stroke=0)
    c.restoreState()

    # Top eyebrow.
    c.setFillColor(HexColor("#9DC7FF"))
    c.setFont("Barlow-Semi", 8.2)
    c.drawCentredString(PAGE_W / 2, 752, "BENCH REFERENCE   •   WINDOWS AND MAC   •   2026 EDITION")
    c.setStrokeColor(HexColor("#3D7DE0")); c.setLineWidth(0.6); c.setStrokeAlpha(0.7)
    c.line(56, 741, 222, 741); c.line(PAGE_W - 222, 741, PAGE_W - 56, 741)
    c.setStrokeAlpha(1)

    # Main title block.
    c.setFillColor(WHITE)
    c.setFont("BarlowCond", 54)
    c.drawCentredString(PAGE_W / 2, 570, "COMPUTER REPAIR")
    c.setFillColor(ELECTRIC)
    c.setFont("BarlowCond", 54)
    c.drawCentredString(PAGE_W / 2, 518, "FIELD GUIDE")

    # Large pulse trace.
    draw_pulse(c, PAGE_W / 2 - 150, 462, scale=2.55, color=HexColor("#61B7FF"), width=1.5, alpha=0.95)

    c.setFillColor(HexColor("#C7D8F0"))
    c.setFont("Barlow-Med", 11.2)
    c.drawCentredString(PAGE_W / 2, 406, "Diagnostics  •  Error codes  •  Component repair  •  Parts and tools")
    c.setFillColor(HexColor("#8CB8F7"))
    c.setFont("Barlow", 9.6)
    c.drawCentredString(PAGE_W / 2, 380, "An expert technical bench manual for Windows and Mac repair: error codes, board-level faults, firmware and recovery.")

    # Three feature chips.
    chips = ["ERROR CODE VAULT", "BOARD-LEVEL REPAIR", "PARTS & SUPPLIERS"]
    chip_w = [154, 164, 158]
    gap = 9
    total = sum(chip_w) + gap * 2
    x = (PAGE_W - total) / 2
    for label, w in zip(chips, chip_w):
        c.setFillColor(HexColor("#0C2348")); c.setFillAlpha(0.88)
        c.roundRect(x, 318, w, 26, 13, fill=1, stroke=0)
        c.setStrokeColor(HexColor("#2F6AC4")); c.setLineWidth(0.65); c.setStrokeAlpha(0.9)
        c.roundRect(x, 318, w, 26, 13, fill=0, stroke=1)
        c.setFillAlpha(1); c.setStrokeAlpha(1)
        c.setFillColor(HexColor("#D7E8FF")); c.setFont("Barlow-Semi", 7.4)
        c.drawCentredString(x + w / 2, 327.6, label)
        x += w + gap

    # Bottom strip: what is inside and how to use it.
    c.setFillColor(HexColor("#061022")); c.setFillAlpha(0.86)
    c.rect(0, 0, PAGE_W, 176, fill=1, stroke=0)
    c.setFillAlpha(1)
    c.setStrokeColor(HexColor("#2657A8")); c.setLineWidth(0.7)
    c.line(44, 176, PAGE_W - 44, 176)
    c.setFillColor(HexColor("#9DC7FF")); c.setFont("Barlow-Semi", 7.8)
    c.drawString(52, 146, "INSIDE")
    c.setFillColor(HexColor("#D7E8FF")); c.setFont("Barlow", 8.8)
    c.drawString(52, 128, "POST and board power  •  Memory controller and storage  •  BSOD and boot")
    c.drawString(52, 113, "Error codes  •  Board repair  •  Mac firmware  •  Parts, tools and labs")
    c.setFillColor(HexColor("#9DC7FF")); c.setFont("Barlow-Semi", 7.8)
    c.drawRightString(PAGE_W - 52, 146, "BENCH USE")
    c.setFillColor(HexColor("#D7E8FF")); c.setFont("Barlow", 8.8)
    c.drawRightString(PAGE_W - 52, 128, "Measure the rail. Capture the code and dump.")
    c.drawRightString(PAGE_W - 52, 113, "Isolate with known-good parts. Verify under load.")
    c.setFillColor(HexColor("#6D8DB8")); c.setFont("Barlow-Semi", 7.2)
    c.drawString(52, 46, "2026 BENCH EDITION")
    c.drawRightString(PAGE_W - 52, 46, "PRINT • BIND • KEEP WITH YOUR TOOLS")
    c.restoreState()


def draw_back(c: canvas.Canvas, doc):
    c.saveState()
    c.setFillColor(NAVY); c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)
    c.saveState()
    p = c.beginPath(); p.rect(0, 0, PAGE_W, PAGE_H); c.clipPath(p, stroke=0, fill=0)
    c.linearGradient(0, 0, PAGE_W, PAGE_H, [HexColor("#07142B"), HexColor("#0B2350"), HexColor("#040B18")],
                     positions=[0, 0.55, 1], extend=True)
    c.setFillColor(HexColor("#1558C9")); c.setFillAlpha(0.16)
    c.circle(PAGE_W * 0.15, PAGE_H * 0.18, 260, fill=1, stroke=0)
    c.circle(PAGE_W * 0.95, PAGE_H * 0.8, 170, fill=1, stroke=0)
    c.restoreState()

    # Header.
    c.setFillColor(HexColor("#9DC7FF")); c.setFont("Barlow-Semi", 8.4)
    c.drawCentredString(PAGE_W / 2, 750, "BENCH QUICK CARD")
    c.setFillColor(WHITE); c.setFont("BarlowCond", 36)
    c.drawCentredString(PAGE_W / 2, 698, "SIX RULES FOR HARD FAULTS")
    draw_pulse(c, PAGE_W / 2 - 72, 666, scale=1.25, color=HexColor("#61B7FF"), width=1.3)

    # Six rules in two columns.
    rules = [
        ("Capture evidence.", "Dump, event IDs, rails and logs before changing state."),
        ("Measure the plane.", "Input, ALW, enables, S0 rails and reset before POST."),
        ("Follow the signal.", "Diode map, boardview and current-limited injection."),
        ("Isolate one variable.", "Known-good PSU, DIMM, display; one change per test."),
        ("Respect encryption.", "Escrow BitLocker/FileVault keys before firmware work."),
        ("Verify under load.", "Burn-in, sleep/wake, SMART and a second capture."),
    ]
    col_x = [56, 322]
    for i, (title, detail) in enumerate(rules):
        col = i // 3
        row = i % 3
        x = col_x[col]
        y = 606 - row * 78
        c.setFillColor(BLUE); c.circle(x + 10, y + 2, 10, fill=1, stroke=0)
        c.setFillColor(WHITE); c.setFont("Barlow-Bold", 11)
        c.drawCentredString(x + 10, y - 2.2, str(i + 1))
        c.setFillColor(HexColor("#D7E8FF")); c.setFont("Barlow-Semi", 11.2)
        c.drawString(x + 28, y, title)
        c.setFillColor(HexColor("#AFC8EA")); c.setFont("Barlow", 8.4)
        c.drawString(x + 28, y - 15, detail)

    # Fast commands.
    c.setStrokeColor(HexColor("#2657A8")); c.setLineWidth(0.7)
    c.line(56, 330, PAGE_W - 56, 330)
    c.setFillColor(HexColor("#9DC7FF")); c.setFont("Barlow-Semi", 8.0)
    c.drawString(56, 306, "FAST COMMANDS")
    cmds = [
        "DISM /Online /Cleanup-Image /ScanHealth   •   sfc /verifyonly",
        "bcdedit /enum all   •   bcdboot D:\\Windows /s S: /f UEFI   (WinRE)",
        "manage-bde -protectors -get C:   •   verifier /reset   (WinRE)",
        "pktmon start --capture --comp nics   •   pktmon etl2pcap",
    ]
    c.setFillColor(HexColor("#D7E8FF")); c.setFont("Mono", 7.6)
    for i, line in enumerate(cmds):
        c.drawString(56, 280 - i * 18, line)

    c.setStrokeColor(HexColor("#2657A8")); c.setLineWidth(0.7)
    c.line(56, 190, PAGE_W - 56, 190)
    c.setFillColor(HexColor("#F2B441")); c.setFont("Barlow-Semi", 9.0)
    c.drawString(56, 164, "STOP before mismatched firmware, a TPM clear without the key, or probing a powered board.")
    c.setFillColor(HexColor("#AFC8EA")); c.setFont("Barlow", 8.4)
    c.drawString(56, 146, "Check model, board revision and service manual before any firmware write or board-level repair.")
    c.setFillColor(HexColor("#6D8DB8")); c.setFont("Barlow-Semi", 7.0)
    c.drawString(56, 46, "COMPUTER REPAIR FIELD GUIDE  •  BENCH QUICK CARD")
    c.drawRightString(PAGE_W - 56, 46, "2026")
    c.restoreState()


def draw_body_header_footer(c: canvas.Canvas, doc):
    page = c.getPageNumber()
    c.saveState()
    # Header mark: tiny pulse tile.
    c.setFillColor(BLUE); c.roundRect(MARGIN_L, PAGE_H - 44, 19, 18, 3.5, fill=1, stroke=0)
    c.setStrokeColor(WHITE); c.setLineWidth(1.15); c.setLineCap(1); c.setLineJoin(1)
    p = c.beginPath()
    p.moveTo(MARGIN_L + 2.5, PAGE_H - 35)
    p.lineTo(MARGIN_L + 6, PAGE_H - 35); p.lineTo(MARGIN_L + 8, PAGE_H - 39)
    p.lineTo(MARGIN_L + 10, PAGE_H - 31); p.lineTo(MARGIN_L + 12, PAGE_H - 38)
    p.lineTo(MARGIN_L + 14, PAGE_H - 35); p.lineTo(MARGIN_L + 17, PAGE_H - 35)
    c.drawPath(p, stroke=1, fill=0)
    c.setFillColor(NAVY); c.setFont("Barlow-Bold", 8.3)
    c.drawString(MARGIN_L + 25, PAGE_H - 36.7, "COMPUTER REPAIR FIELD GUIDE")
    c.setFillColor(MUTED); c.setFont("Barlow-Med", 7.1)
    c.drawRightString(PAGE_W - MARGIN_R, PAGE_H - 36.3, "BENCH REFERENCE  •  WINDOWS & MAC")
    c.setStrokeColor(LINE); c.setLineWidth(0.65)
    c.line(MARGIN_L, PAGE_H - 52, PAGE_W - MARGIN_R, PAGE_H - 52)

    # Footer.
    c.line(MARGIN_L, 40, PAGE_W - MARGIN_R, 40)
    c.setFillColor(MUTED); c.setFont("Barlow-Med", 6.9)
    c.drawString(MARGIN_L, 28.5, "DIAGNOSE   •   REPAIR   •   VERIFY   •   DOCUMENT")
    c.setFillColor(BLUE); c.setFont("Barlow-Bold", 7.6)
    c.drawRightString(PAGE_W - MARGIN_R, 28.5, f"PAGE {page:02d}")
    c.restoreState()


# ---------------------------------------------------------------------------
# Document
# ---------------------------------------------------------------------------
class GuideDoc(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(
            filename, pagesize=letter,
            leftMargin=MARGIN_L, rightMargin=MARGIN_R, topMargin=MARGIN_T, bottomMargin=MARGIN_B,
            title="Computer Repair Field Guide — Bench Reference",
            author="",
            subject="Expert technical reference: hardware diagnostics, error codes, board-level repair, firmware, Mac repair, and suppliers",
            creator="Computer Repair Field Guide",
            **kwargs,
        )
        frame_cover = Frame(0, 0, PAGE_W, PAGE_H, id="cover", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        frame_body = Frame(MARGIN_L, MARGIN_B, CONTENT_W, CONTENT_H, id="body",
                           leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([
            PageTemplate(id="cover", frames=[frame_cover], onPage=draw_cover),
            PageTemplate(id="body", frames=[frame_body], onPage=draw_body_header_footer),
            PageTemplate(id="back", frames=[frame_cover], onPage=draw_back),
        ])
        self.pages: dict[str, int] = {}
        self.current_chapter = ""

    def afterFlowable(self, flowable):
        if isinstance(flowable, ChapterHeader):
            self.pages[flowable.anchor] = self.page
            self.current_chapter = flowable.title
        elif isinstance(flowable, SectionTitle) and flowable.anchor:
            self.pages[flowable.anchor] = self.page
        elif isinstance(flowable, TocMarker):
            self.pages[flowable.anchor] = self.page
        elif isinstance(flowable, Anchor):
            self.pages[flowable.key] = self.page

    def handle_pageBegin(self):
        BaseDocTemplate.handle_pageBegin(self)


def build_document(story, filename):
    doc = GuideDoc(filename)
    doc.build(story)
    return doc.pages
