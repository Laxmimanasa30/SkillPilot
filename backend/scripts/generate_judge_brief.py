"""Generate ``SkillPilot-Judge-Brief.pdf`` — a polished, presentation-ready
breakdown of every part of the SkillPilot project.

Run from anywhere::

    cd backend && source .venv/bin/activate
    python -m scripts.generate_judge_brief

The PDF is written to the repository root.
"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    HRFlowable,
    KeepTogether,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)
from reportlab.platypus.flowables import Flowable

# --------------------------------------------------------------------------
# Project paths + constants
# --------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
OUTPUT_PATH = REPO_ROOT / "SkillPilot-Judge-Brief.pdf"

# Color palette (mirrors the web UI design language)
NAVY = HexColor("#06091c")
NAVY_2 = HexColor("#0c1230")
INK = HexColor("#0f172a")
INK_MUTED = HexColor("#475569")
INK_FAINT = HexColor("#94a3b8")
PAPER = HexColor("#fafbff")
PAPER_2 = HexColor("#f1f5fc")
LINE = HexColor("#e2e8f0")

INDIGO = HexColor("#4f46e5")
SKYLINE = HexColor("#345fef")
VIOLET = HexColor("#7c3aed")
MAGENTA = HexColor("#d946ef")
CYAN = HexColor("#0ea5e9")
EMERALD = HexColor("#10b981")
AMBER = HexColor("#f59e0b")
ROSE = HexColor("#f43f5e")

CODE_BG = HexColor("#0f1430")
CODE_FG = HexColor("#e0e7ff")

PAGE_WIDTH, PAGE_HEIGHT = LETTER
MARGIN_X = 0.75 * inch
MARGIN_Y = 0.7 * inch
CONTENT_WIDTH = PAGE_WIDTH - 2 * MARGIN_X


# --------------------------------------------------------------------------
# Styles
# --------------------------------------------------------------------------


def build_styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    s: dict[str, ParagraphStyle] = {}

    s["body"] = ParagraphStyle(
        "body",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=15,
        textColor=INK,
        spaceAfter=4,
    )
    s["body_muted"] = ParagraphStyle(
        "body_muted",
        parent=s["body"],
        textColor=INK_MUTED,
    )
    s["body_small"] = ParagraphStyle(
        "body_small",
        parent=s["body"],
        fontSize=9,
        leading=13,
    )
    s["lede"] = ParagraphStyle(
        "lede",
        parent=s["body"],
        fontSize=11,
        leading=16,
        textColor=INK,
        spaceAfter=6,
    )

    s["section_eyebrow"] = ParagraphStyle(
        "section_eyebrow",
        parent=base["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=INDIGO,
        spaceAfter=4,
        spaceBefore=6,
    )
    s["section_title"] = ParagraphStyle(
        "section_title",
        parent=base["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=22,
        leading=26,
        textColor=INK,
        spaceAfter=4,
        spaceBefore=0,
    )
    s["sub_title"] = ParagraphStyle(
        "sub_title",
        parent=base["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=INK,
        spaceBefore=12,
        spaceAfter=4,
    )
    s["mini_title"] = ParagraphStyle(
        "mini_title",
        parent=base["Heading3"],
        fontName="Helvetica-Bold",
        fontSize=10.5,
        leading=14,
        textColor=INK,
        spaceBefore=6,
        spaceAfter=2,
    )
    s["caption"] = ParagraphStyle(
        "caption",
        parent=s["body"],
        fontSize=8,
        leading=11,
        textColor=INK_FAINT,
        spaceAfter=2,
    )
    s["mono"] = ParagraphStyle(
        "mono",
        parent=base["Normal"],
        fontName="Courier",
        fontSize=8.5,
        leading=12,
        textColor=CODE_FG,
        backColor=CODE_BG,
        borderPadding=(8, 10, 8, 10),
        spaceAfter=6,
        spaceBefore=4,
    )
    s["bullet"] = ParagraphStyle(
        "bullet",
        parent=s["body"],
        leftIndent=14,
        bulletIndent=2,
        spaceAfter=2,
    )
    s["pill"] = ParagraphStyle(
        "pill",
        parent=base["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=colors.white,
        alignment=1,
    )
    s["cover_kicker"] = ParagraphStyle(
        "cover_kicker",
        parent=base["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        leading=12,
        textColor=HexColor("#a5b4fc"),
        alignment=0,
    )
    s["cover_title"] = ParagraphStyle(
        "cover_title",
        parent=base["Normal"],
        fontName="Helvetica-Bold",
        fontSize=58,
        leading=58,
        textColor=colors.white,
        alignment=0,
    )
    s["cover_subtitle"] = ParagraphStyle(
        "cover_subtitle",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=18,
        leading=24,
        textColor=HexColor("#cbd5f5"),
        alignment=0,
    )
    s["cover_meta"] = ParagraphStyle(
        "cover_meta",
        parent=base["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=HexColor("#94a3b8"),
        alignment=0,
    )
    return s


# --------------------------------------------------------------------------
# Custom flowables
# --------------------------------------------------------------------------


class GradientBar(Flowable):
    """A thin gradient line used as a section accent."""

    def __init__(self, width: float = CONTENT_WIDTH, height: float = 3.0):
        super().__init__()
        self.width = width
        self.height = height

    def wrap(self, _availWidth, _availHeight):
        return self.width, self.height

    def draw(self):
        c = self.canv
        steps = 240
        seg = self.width / steps
        stops = [
            (0.0, SKYLINE),
            (0.5, VIOLET),
            (1.0, MAGENTA),
        ]
        for i in range(steps):
            t = i / steps
            color = _lerp_stops(stops, t)
            c.setFillColor(color)
            c.rect(i * seg, 0, seg + 0.6, self.height, stroke=0, fill=1)


def _lerp(a: float, b: float, t: float) -> float:
    return a + (b - a) * t


def _lerp_color(c1: HexColor, c2: HexColor, t: float) -> HexColor:
    r = _lerp(c1.red, c2.red, t)
    g = _lerp(c1.green, c2.green, t)
    b = _lerp(c1.blue, c2.blue, t)
    return colors.Color(r, g, b)


def _lerp_stops(stops: list[tuple[float, HexColor]], t: float):
    for i in range(len(stops) - 1):
        t0, c0 = stops[i]
        t1, c1 = stops[i + 1]
        if t0 <= t <= t1:
            return _lerp_color(c0, c1, (t - t0) / (t1 - t0))
    return stops[-1][1]


class Pill(Flowable):
    """Small rounded pill with text, used for inline tags."""

    def __init__(self, text: str, fill: HexColor, fg=colors.white, font_size=8):
        super().__init__()
        self.text = text
        self.fill = fill
        self.fg = fg
        self.font_size = font_size
        self.padding_x = 6
        self.padding_y = 3
        self._w = (
            stringWidth(text, "Helvetica-Bold", font_size) + 2 * self.padding_x
        )
        self._h = font_size + 2 * self.padding_y

    def wrap(self, *_):
        return self._w, self._h

    def draw(self):
        c = self.canv
        c.setFillColor(self.fill)
        c.roundRect(0, 0, self._w, self._h, 5, stroke=0, fill=1)
        c.setFillColor(self.fg)
        c.setFont("Helvetica-Bold", self.font_size)
        c.drawString(self.padding_x, self.padding_y + 1.2, self.text)


class CalloutBox(Flowable):
    """Coloured callout box: accent line + title + body."""

    def __init__(
        self,
        title: str,
        body: str,
        accent: HexColor = INDIGO,
        width: float = CONTENT_WIDTH,
        body_size: int = 9.5,
    ):
        super().__init__()
        self.title = title
        self.body = body
        self.accent = accent
        self.width = width
        self.body_size = body_size
        # Compute a quick height — we wrap the body to estimate.
        self._para = Paragraph(
            body,
            ParagraphStyle(
                "callout_body",
                fontName="Helvetica",
                fontSize=body_size,
                leading=body_size + 4,
                textColor=INK,
            ),
        )
        self._title_para = Paragraph(
            f"<b>{title}</b>",
            ParagraphStyle(
                "callout_title",
                fontName="Helvetica-Bold",
                fontSize=10,
                leading=12,
                textColor=accent,
            ),
        )
        self._inner_w = width - 22
        _, h_body = self._para.wrap(self._inner_w, 1000)
        _, h_title = self._title_para.wrap(self._inner_w, 1000)
        self._h = h_body + h_title + 18

    def wrap(self, *_):
        return self.width, self._h

    def draw(self):
        c = self.canv
        c.setFillColor(PAPER_2)
        c.roundRect(0, 0, self.width, self._h, 8, stroke=0, fill=1)
        c.setFillColor(self.accent)
        c.rect(0, 0, 4, self._h, stroke=0, fill=1)
        c.saveState()
        c.translate(14, self._h - 12)
        self._title_para.drawOn(c, 0, 0)
        c.translate(0, -(self._para.height + 4))
        self._para.drawOn(c, 0, 0)
        c.restoreState()


# --------------------------------------------------------------------------
# Page templates
# --------------------------------------------------------------------------


def cover_canvas(canvas: Canvas, _doc) -> None:
    """Draw a luxe gradient cover background."""
    # Main fill (deep navy)
    canvas.setFillColor(NAVY)
    canvas.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, stroke=0, fill=1)

    # Soft radial-ish blobs by stacking translucent ellipses
    _draw_glow(canvas, 0.8 * PAGE_WIDTH, 0.85 * PAGE_HEIGHT, 380, INDIGO, 0.35)
    _draw_glow(canvas, 0.15 * PAGE_WIDTH, 0.65 * PAGE_HEIGHT, 320, MAGENTA, 0.22)
    _draw_glow(canvas, 0.5 * PAGE_WIDTH, 0.15 * PAGE_HEIGHT, 280, CYAN, 0.18)

    # Subtle horizontal grid lines for depth
    canvas.setStrokeColor(colors.Color(1, 1, 1, alpha=0.04))
    canvas.setLineWidth(0.5)
    for y in range(0, int(PAGE_HEIGHT), 48):
        canvas.line(0, y, PAGE_WIDTH, y)

    # Top accent gradient bar
    _draw_horizontal_gradient(
        canvas,
        0,
        PAGE_HEIGHT - 6,
        PAGE_WIDTH,
        4,
        [(0.0, SKYLINE), (0.5, VIOLET), (1.0, MAGENTA)],
    )

    # Page footer
    canvas.setFillColor(HexColor("#94a3b8"))
    canvas.setFont("Helvetica", 9)
    canvas.drawString(
        MARGIN_X,
        0.55 * inch,
        "Hackathon Build · v0.1 · " + datetime.now().strftime("%B %Y"),
    )


def _draw_glow(canvas: Canvas, cx: float, cy: float, r: float, color, alpha: float):
    """Approximate a radial glow by stacking concentric translucent circles."""
    layers = 10
    for i in range(layers, 0, -1):
        a = alpha * (i / layers) ** 2
        rr = r * (i / layers)
        canvas.setFillColor(colors.Color(color.red, color.green, color.blue, alpha=a))
        canvas.circle(cx, cy, rr, stroke=0, fill=1)


def _draw_horizontal_gradient(
    canvas: Canvas, x: float, y: float, w: float, h: float, stops: list
):
    steps = 200
    seg = w / steps
    for i in range(steps):
        t = i / steps
        color = _lerp_stops(stops, t)
        canvas.setFillColor(color)
        canvas.rect(x + i * seg, y, seg + 0.6, h, stroke=0, fill=1)


def content_canvas(canvas: Canvas, doc) -> None:
    """Light-paper background with subtle headers/footers."""
    canvas.setFillColor(PAPER)
    canvas.rect(0, 0, PAGE_WIDTH, PAGE_HEIGHT, stroke=0, fill=1)

    # Top thin accent line
    _draw_horizontal_gradient(
        canvas,
        0,
        PAGE_HEIGHT - 3,
        PAGE_WIDTH,
        2,
        [(0.0, SKYLINE), (0.5, VIOLET), (1.0, MAGENTA)],
    )

    # Header strip
    canvas.setFillColor(INK_MUTED)
    canvas.setFont("Helvetica-Bold", 8)
    canvas.drawString(MARGIN_X, PAGE_HEIGHT - 0.45 * inch, "SKILLPILOT")
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(INK_FAINT)
    canvas.drawRightString(
        PAGE_WIDTH - MARGIN_X,
        PAGE_HEIGHT - 0.45 * inch,
        "Judge Brief · v0.1",
    )

    # Footer
    canvas.setFillColor(INK_FAINT)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(
        MARGIN_X,
        0.45 * inch,
        "Hybrid AI agent · evidence-backed assessment · curated free resources",
    )
    canvas.drawRightString(
        PAGE_WIDTH - MARGIN_X,
        0.45 * inch,
        f"Page {doc.page}",
    )


# --------------------------------------------------------------------------
# Helpers for content
# --------------------------------------------------------------------------


def section_header(styles: dict, eyebrow: str, title: str) -> list:
    return [
        Paragraph(eyebrow.upper(), styles["section_eyebrow"]),
        Paragraph(title, styles["section_title"]),
        Spacer(1, 4),
        GradientBar(width=72, height=3),
        Spacer(1, 12),
    ]


def bullets(styles: dict, items: list[str], style_key: str = "body") -> list:
    return [
        Paragraph(f"•&nbsp;&nbsp;{item}", styles[style_key])
        for item in items
    ]


def kv_table(rows: list[tuple[str, str]], widths=(1.4 * inch, 5.0 * inch)) -> Table:
    data = []
    for k, v in rows:
        data.append(
            [
                Paragraph(f"<font color='#475569'><b>{k}</b></font>", _kv_style()),
                Paragraph(v, _kv_style()),
            ]
        )
    t = Table(data, colWidths=widths, hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    return t


def _kv_style() -> ParagraphStyle:
    return ParagraphStyle(
        "kv",
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=INK,
    )


def two_col_table(left_flow: list, right_flow: list, widths=(3.2 * inch, 3.2 * inch)) -> Table:
    table = Table([[left_flow, right_flow]], colWidths=widths, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def code_block(text: str, styles: dict) -> Paragraph:
    # Escape angle brackets for safety; keep newlines as <br/>
    safe = (
        text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace(
            "\n", "<br/>"
        )
    )
    # Replace 2 spaces with an &nbsp; pair so indentation survives
    safe = safe.replace("  ", "&nbsp;&nbsp;")
    return Paragraph(safe, styles["mono"])


# --------------------------------------------------------------------------
# Content sections
# --------------------------------------------------------------------------


def cover_story(styles: dict) -> list:
    """Single-page cover."""
    story: list = []
    story.append(Spacer(1, 1.2 * inch))
    story.append(Paragraph("HACKATHON BUILD · JUDGE BRIEF", styles["cover_kicker"]))
    story.append(Spacer(1, 18))
    story.append(Paragraph("SkillPilot.", styles["cover_title"]))
    story.append(Spacer(1, 6))
    story.append(
        Paragraph(
            "AI-powered skill assessment &amp; personalized learning plan agent.",
            styles["cover_subtitle"],
        )
    )
    story.append(Spacer(1, 36))
    story.append(
        Paragraph(
            "Reads your resume + a job description, runs an adaptive interview only "
            "on the skills it&#39;s unsure about, and ships a personalized 7 / 14 / "
            "30-day plan with curated free resources.",
            ParagraphStyle(
                "tag",
                fontName="Helvetica",
                fontSize=12,
                leading=18,
                textColor=HexColor("#cbd5f5"),
            ),
        )
    )
    story.append(Spacer(1, 60))

    # Stat cards (3 across)
    stat_style = TableStyle(
        [
            ("BACKGROUND", (0, 0), (-1, -1), HexColor("#0d1430")),
            ("BOX", (0, 0), (-1, -1), 0.5, HexColor("#23306b")),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("LEFTPADDING", (0, 0), (-1, -1), 14),
            ("RIGHTPADDING", (0, 0), (-1, -1), 14),
            ("TOPPADDING", (0, 0), (-1, -1), 14),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 14),
        ]
    )
    big = ParagraphStyle(
        "stat",
        fontName="Helvetica-Bold",
        fontSize=28,
        leading=32,
        textColor=colors.white,
    )
    lbl = ParagraphStyle(
        "stat_lbl",
        fontName="Helvetica-Bold",
        fontSize=8,
        leading=10,
        textColor=HexColor("#a5b4fc"),
    )
    cells = [
        [
            [Paragraph("38+", big), Paragraph("SKILLS IN TAXONOMY", lbl)],
            [Paragraph("46", big), Paragraph("CURATED FREE RESOURCES", lbl)],
            [Paragraph("19", big), Paragraph("BACKEND TESTS PASSING", lbl)],
        ]
    ]
    stat_table = Table(
        cells,
        colWidths=[2.2 * inch] * 3,
        rowHeights=[1.1 * inch],
        hAlign="LEFT",
    )
    stat_table.setStyle(stat_style)
    story.append(stat_table)

    story.append(Spacer(1, 36))
    story.append(
        Paragraph(
            "Frontend: Next.js 14 · TypeScript · Tailwind · shadcn/ui · Framer Motion · Recharts",
            styles["cover_meta"],
        )
    )
    story.append(
        Paragraph(
            "Backend: FastAPI · Pydantic v2 · NumPy · ReportLab · pluggable LLM (OpenAI / Groq / mock)",
            styles["cover_meta"],
        )
    )
    return story


def toc_story(styles: dict) -> list:
    story: list = section_header(styles, "Contents", "What's in this brief.")
    items = [
        ("01", "The pitch in 60 seconds", "Problem, solution, why it's different."),
        ("02", "User flows & pages", "The full journey from landing to PDF export."),
        ("03", "System architecture", "How the pieces fit and why."),
        ("04", "The hybrid AI pipeline", "Deterministic core + embeddings + LLM."),
        ("05", "Scoring engine — the math", "Proficiency, confidence, fit, evidence."),
        ("06", "Adaptive interview engine", "How and when we ask follow-ups."),
        ("07", "Learning plan generator", "Foundation → depth → application."),
        ("08", "Tech stack reference", "Every dependency, why it's there."),
        ("09", "Data model & catalogs", "Skill taxonomy and resource catalog."),
        ("10", "API reference", "Every endpoint, every contract."),
        ("11", "Frontend pages walkthrough", "What each screen does."),
        ("12", "Design system", "Typography, color, surfaces, motion."),
        ("13", "Testing & quality", "What we test, how we degrade."),
        ("14", "Demo mode & graceful fallbacks", "Why no key still ships a real demo."),
        ("15", "File structure", "Where to find anything."),
        ("16", "Q&A prep — likely judge questions", "Crisp answers ready to go."),
    ]

    rows = []
    for num, title, desc in items:
        rows.append(
            [
                Paragraph(
                    f"<font color='#4f46e5'><b>{num}</b></font>",
                    ParagraphStyle("toc_num", fontName="Helvetica-Bold", fontSize=10, textColor=INDIGO),
                ),
                Paragraph(
                    f"<b>{title}</b><br/><font size=8 color='#64748b'>{desc}</font>",
                    ParagraphStyle("toc_t", fontName="Helvetica", fontSize=10.5, leading=14, textColor=INK),
                ),
            ]
        )
    t = Table(rows, colWidths=[0.4 * inch, 6.2 * inch], hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
                ("TOPPADDING", (0, 0), (-1, -1), 9),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(t)
    return story


def s01_pitch(styles: dict) -> list:
    story = section_header(styles, "01 · The pitch", "Solve the right problem in 60 seconds.")
    story.append(
        Paragraph(
            "<b>The problem.</b> Most candidates don't fail interviews because they "
            "lack ability — they fail because they prep the wrong things. Generic "
            "skill checklists ignore the role they're targeting; resume keyword "
            "matchers can't tell production experience from a homework project.",
            styles["lede"],
        )
    )
    story.append(Spacer(1, 6))
    story.append(
        Paragraph(
            "<b>SkillPilot.</b> A small intelligent agent that reads a JD + resume, "
            "interviews the candidate <i>only</i> on the skills it's unsure about, "
            "and produces a personalized learning plan packed with free resources. "
            "Every score has evidence behind it; every recommendation explains itself.",
            styles["lede"],
        )
    )
    story.append(Spacer(1, 14))

    story.append(Paragraph("WHY IT'S DIFFERENT", styles["section_eyebrow"]))
    story.append(
        Paragraph(
            "Three hard rules that drove the design:",
            styles["body_muted"],
        )
    )
    story.append(Spacer(1, 6))
    story += [
        CalloutBox(
            "1. Honest about uncertainty",
            "Every skill carries both a <b>proficiency</b> score (0–100) AND a "
            "<b>confidence</b> band (low / medium / high). When confidence is low, "
            "we ask — we don't guess.",
            accent=INDIGO,
        ),
        Spacer(1, 6),
        CalloutBox(
            "2. Evidence-backed, not vibes-based",
            "Every score links back to the actual snippet (resume bullet, JD line, "
            "or interview answer) that informed it. The skill matrix on the results "
            "dashboard exposes the rationale per skill.",
            accent=VIOLET,
        ),
        Spacer(1, 6),
        CalloutBox(
            "3. Free resources only",
            "The 46-resource catalog is hand-curated and entirely free. Every "
            "resource ships with a one-line reason for its inclusion. No paywalls, "
            "no affiliate links.",
            accent=MAGENTA,
        ),
    ]

    story.append(Spacer(1, 14))
    story.append(Paragraph("DEMO IN 90 SECONDS", styles["section_eyebrow"]))
    story.append(
        Paragraph(
            "1.&nbsp;&nbsp;Open <font color='#4f46e5'><b>localhost:3000</b></font>. "
            "2.&nbsp;&nbsp;Click <b>Try demo data</b>. "
            "3.&nbsp;&nbsp;Click <b>Run assessment</b>. "
            "4.&nbsp;&nbsp;Answer 1–2 adaptive questions; watch the skill bars and fit score "
            "update in real time. "
            "5.&nbsp;&nbsp;Click <b>Build my learning plan</b>. "
            "6.&nbsp;&nbsp;Click <b>Export</b> → PDF + JSON downloads.",
            styles["body"],
        )
    )
    return story


def s02_flows(styles: dict) -> list:
    story = section_header(styles, "02 · User flows", "Six pages, one continuous flow.")

    flow_items = [
        ("Landing", "Tells the story; sample preview; CTA to begin.", INDIGO),
        ("Input", "Paste / upload JD + resume; pick experience level; load demo.", SKYLINE),
        ("Assess", "Adaptive chat. Live skill pulse on the side. Progress bar.", VIOLET),
        ("Results", "Score grid, skill matrix with evidence, radar chart by category.", MAGENTA),
        ("Plan", "7/14/30-day timeline. Adjacent skills. Curated resources w/ reasons.", CYAN),
        ("Export", "Polished PDF report, raw JSON, share-ready summary.", EMERALD),
    ]
    rows = []
    for name, body, accent in flow_items:
        rows.append(
            [
                Pill(name.upper(), accent),
                Paragraph(body, styles["body"]),
            ]
        )
    t = Table(rows, colWidths=[1.0 * inch, 5.6 * inch], hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
                ("TOPPADDING", (0, 0), (-1, -1), 10),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(t)
    story.append(Spacer(1, 14))
    story.append(
        CalloutBox(
            "State preservation",
            "Session state lives in <b>Zustand</b> with <code>persist</code> middleware "
            "(localStorage). Refreshing or coming back later restores the active "
            "session. The backend keeps a thread-safe in-memory <code>SessionStore</code> "
            "keyed by UUID — swap with Redis for multi-replica without changing call sites.",
            accent=INDIGO,
        )
    )
    return story


def s03_architecture(styles: dict) -> list:
    story = section_header(
        styles, "03 · System architecture", "Two services, three intelligence layers."
    )
    story.append(
        Paragraph(
            "Hard separation between the <b>Next.js frontend</b> (presentation) and "
            "the <b>FastAPI backend</b> (intelligence + persistence). The backend is "
            "stateless except for an in-memory session store; every endpoint takes a "
            "session id where required.",
            styles["body"],
        )
    )
    story.append(Spacer(1, 8))

    arch_text = """┌──────────────────────────────────────────────────────────────────────┐
│                  Next.js 14 · App Router · TypeScript                │
│  Landing │ Input │ Assess │ Results │ Plan │ Export                  │
│  Tailwind · shadcn/ui · Framer Motion · Zustand · Recharts           │
└──────────────────────────────────────────────────────────────────────┘
                                 │  HTTP (typed fetch client)
                                 ▼
┌──────────────────────────────────────────────────────────────────────┐
│                              FastAPI                                 │
│  /api/health  /api/samples  /api/upload/resume                       │
│  /api/assessments  /api/assessments/answers  /api/assessments/plan   │
│  /api/assessments/{id}/export.{pdf,json}                             │
└──────────────────────────────────────────────────────────────────────┘
         │                   │                       │
         ▼                   ▼                       ▼
  Normalizer +       Embeddings (NumPy         LLM abstraction
  taxonomy.json      hashed token +            (openai | groq |
  (deterministic)    char n-gram)              deterministic mock)
         │                   │                       │
         ▼                   ▼                       ▼
  Scoring engine    Best-match evidence      Question generation,
  (proficiency,     + adjacent skill         answer grading,
  confidence,       ranking                  summary writing
  evidence)
         ▼
  Orchestrator state machine  →  AssessmentSession
  parse → score → probe → summarise → planned
         ▼
  Learning plan generator + ReportLab PDF + JSON exports"""
    story.append(code_block(arch_text, styles))

    story.append(Spacer(1, 8))
    story.append(Paragraph("WHY THIS SHAPE", styles["section_eyebrow"]))
    story += bullets(
        styles,
        [
            "<b>Hybrid pipeline</b> keeps the system honest. Scores have a deterministic "
            "floor; LLM enrichment never invents skills.",
            "<b>Custom orchestrator</b> instead of LangGraph: ~200 lines, easy to read, "
            "zero extra deps. Provider swaps via one env variable.",
            "<b>NumPy hashed embeddings</b> instead of a 90 MB model download — keeps "
            "the demo runnable from a clean clone in &lt;2 minutes.",
            "<b>Local JSON taxonomy + resources</b>: the data <i>is</i> the product. "
            "Reviewable in a PR, no DB needed for the hackathon.",
        ],
    )
    return story


def s04_pipeline(styles: dict) -> list:
    story = section_header(
        styles, "04 · The hybrid AI pipeline", "Three layers, each replaceable."
    )

    layers = [
        (
            "L1 · Deterministic normalizer",
            "Regex-tolerant matchers over a 38-skill taxonomy with aliases (e.g. <code>react</code>, "
            "<code>react.js</code>, <code>reactjs</code>) and depth signals (e.g. for "
            "Python: <code>asyncio</code>, <code>decorators</code>, <code>metaclass</code>, "
            "<code>pytest</code>). Detects recency by looking for years &ge; 2022 / "
            "<code>present</code> within 200 chars of the skill mention. Pulls a 70-char "
            "evidence snippet for every match.",
            INDIGO,
        ),
        (
            "L2 · Embeddings + similarity",
            "L2-normalised vectors built from hashed token + char n-grams (NumPy only). "
            "Used to surface the best evidence snippet, rank adjacent skills for the "
            "learning plan, and compare resume bullets vs JD requirements. The interface "
            "matches sentence-transformers — swap is a single method.",
            VIOLET,
        ),
        (
            "L3 · LLM abstraction",
            "Three providers behind one client: <b>OpenAI</b>, <b>Groq</b> (free tier, "
            "OpenAI-compatible), and <b>mock</b> (deterministic local generator). "
            "<code>generate_json()</code> always falls back to a passed <code>fallback</code> "
            "dict if the model returns junk or the call fails. The rest of the codebase "
            "never imports a provider directly.",
            MAGENTA,
        ),
    ]
    for title, body, accent in layers:
        story.append(CalloutBox(title, body, accent=accent))
        story.append(Spacer(1, 8))

    story.append(Paragraph("ORCHESTRATION STATE MACHINE", styles["section_eyebrow"]))
    story.append(
        Paragraph(
            "<code>orchestrator.py</code> coordinates the layers across the session "
            "lifecycle. Each transition is idempotent so the frontend can resubmit "
            "answers safely.",
            styles["body"],
        )
    )
    story.append(Spacer(1, 4))
    pipeline_text = """parse  →  score  →  probe  →  summarise  →  planned

create_session()      → score_skills()   + summarizer.build_summary()
                                          + interviewer.build_questions()

apply_answers()       → grade_answer()   + apply_interview_answer()
                                          + interviewer.build_questions()  (rebuild gaps)

build_plan()          → planner.generate_plan()  (foundation→depth→application)"""
    story.append(code_block(pipeline_text, styles))
    return story


def s05_scoring(styles: dict) -> list:
    story = section_header(
        styles, "05 · Scoring engine — the math", "Every number is reproducible."
    )

    story.append(Paragraph("PROFICIENCY (0..1)", styles["section_eyebrow"]))
    story.append(
        Paragraph(
            "Saturating mention count + depth signal boost + recency boost + small "
            "experience-level pull.",
            styles["body_muted"],
        )
    )
    formula = """base       = min(0.45 + 0.10 * (mention_count - 1), 0.75)
depth      = min(0.05 * len(depth_signals), 0.20)
recency    = 0.05 if year >= 2022 nearby else 0.0
exp_pull   = (experience_baseline - 0.5) * 0.05

proficiency = clamp(base + depth + recency + exp_pull, 0, 1)"""
    story.append(code_block(formula, styles))

    story.append(Paragraph("CONFIDENCE (0..1)", styles["section_eyebrow"]))
    story.append(
        Paragraph(
            "Rises with mentions and depth signals; capped at 0.85 before the "
            "interview so answering questions can push it higher.",
            styles["body_muted"],
        )
    )
    story.append(
        code_block(
            "confidence = min(0.30 + 0.10 * mentions + 0.08 * depth_signals\n"
            "                  + (0.05 if recency else 0), 0.85)",
            styles,
        )
    )

    story.append(Paragraph("IMPORTANCE (from JD)", styles["section_eyebrow"]))
    story.append(
        Paragraph(
            "<b>Section detection:</b> regex over JD looks for <code>required</code> / "
            "<code>must have</code> / <code>nice to have</code>. The closest preceding "
            "header to a skill mention determines its bucket. A skill mentioned 2+ "
            "times in a required section becomes <b>core</b>.",
            styles["body"],
        )
    )

    story.append(Paragraph("FIT SCORE (0..100)", styles["section_eyebrow"]))
    story.append(
        Paragraph(
            "Weighted average of <b>JD-only</b> skills, with a confidence factor so "
            "high proficiency we're unsure about is worth less.",
            styles["body_muted"],
        )
    )
    story.append(
        code_block(
            "weight        = importance_weight[s.importance]   # core 1.0 ... nice 0.3\n"
            "conf_factor   = 0.7 + 0.3 * s.confidence\n\n"
            "fit_score = 100 * Σ (s.proficiency * weight * conf_factor) / Σ weight",
            styles,
        )
    )

    story.append(Spacer(1, 6))
    story.append(
        CalloutBox(
            "Interview rescoring",
            "After every answer: <code>new_proficiency = 0.55 * old + 0.45 * "
            "answer_quality</code>. Confidence bumps by <code>+0.20 + 0.10 * "
            "quality</code>, capped at 0.95.",
            accent=EMERALD,
        )
    )
    return story


def s06_interview(styles: dict) -> list:
    story = section_header(
        styles, "06 · Adaptive interview engine", "Ask only what matters."
    )
    story.append(
        Paragraph(
            "<b>At most 5–7 questions per session.</b> The selector ranks JD skills by "
            "(importance, then confidence asc) — most-important uncertain skills "
            "first. Skills with confidence ≥ 0.75 are skipped entirely.",
            styles["body"],
        )
    )
    story.append(Spacer(1, 8))

    story.append(Paragraph("QUESTION GENERATION", styles["section_eyebrow"]))
    story += bullets(
        styles,
        [
            "<b>LLM mode:</b> a tight system prompt asks for ONE scenario-based "
            "question (max 2 sentences) — no trivia, no yes/no.",
            "<b>Mock mode:</b> a deterministic template plugs in the skill's first "
            "depth signal — produces useful, on-topic prompts without an API key.",
        ],
    )

    story.append(Paragraph("ANSWER GRADING (0..1)", styles["section_eyebrow"]))
    story.append(
        Paragraph(
            "Heuristic baseline runs always; LLM rubric runs when configured.",
            styles["body_muted"],
        )
    )
    rubric_text = """quality = 0.30 * length_score          # words / 80
        + 0.30 * depth_score           # depth signals matched / 3
        + 0.20 * keyword_score         # mentions the skill itself
        + 0.20 * strong_score          # production / scale / trade-off / led / owned

# Filler shortcut
if /idk|i don't know|not sure|maybe|i guess/  →  0.15
"""
    story.append(code_block(rubric_text, styles))
    story.append(
        CalloutBox(
            "Why hybrid",
            "Heuristics keep grading deterministic in demo mode. LLM upgrades "
            "subtle judgement (was the trade-off real, or buzzword salad?) when "
            "available. Either way, the result feeds the same rescore step.",
            accent=VIOLET,
        )
    )
    return story


def s07_planner(styles: dict) -> list:
    story = section_header(
        styles, "07 · Learning plan generator", "Foundation → depth → application."
    )
    story.append(
        Paragraph(
            "Strategy in four moves:",
            styles["body"],
        )
    )
    story += bullets(
        styles,
        [
            "<b>1. Find gaps.</b> JD skills with proficiency &lt; 0.65 OR confidence "
            "&lt; 0.55, sorted by (importance, proficiency asc).",
            "<b>2. Add adjacent skills.</b> Pulled from the taxonomy's "
            "<code>adjacent</code> field — keeps the plan coherent rather than "
            "random topic hopping.",
            "<b>3. Order tasks.</b> Foundation (only if proficiency &lt; 0.4) → Depth → "
            "Application. Hours scale with how weak the skill is "
            "(<code>FOCUS_HOURS * (1.2 - proficiency)</code>).",
            "<b>4. Pack into weeks.</b> Honour weekly hours target (3–20h slider). "
            "If a task overflows by &gt;15%, start a new week.",
        ],
    )
    story.append(Spacer(1, 8))
    story.append(
        CalloutBox(
            "Resource selection",
            "For each task: filter the catalog by skill tag, then sort to prefer "
            "the focus's preferred difficulty (foundation → beginner; depth → "
            "intermediate/advanced; application → intermediate). Top 2 win.",
            accent=CYAN,
        )
    )
    return story


def s08_stack(styles: dict) -> list:
    story = section_header(
        styles, "08 · Tech stack reference", "Every dependency, justified."
    )

    story.append(Paragraph("FRONTEND", styles["section_eyebrow"]))
    fe_rows = [
        ("Next.js 14", "App Router for static-first pages, RSC-ready, Vercel-ready."),
        ("TypeScript (strict)", "API contracts mirror Pydantic types — no <code>any</code> in app code."),
        ("Tailwind CSS", "Token-driven design system. Custom skyline + magenta scales."),
        ("shadcn/ui primitives", "Button, Card, Input, Select, Tabs, Progress, Label, Separator."),
        ("Framer Motion", "Hero spotlight, animated metrics, milestone reveals, ring fill."),
        ("Recharts", "Radar chart for profile vs role demand."),
        ("Zustand + persist", "Session state, persisted to localStorage."),
        ("React Hook Form + Zod", "Typed form validation on the input page."),
        ("Lucide icons", "Single icon set across the whole app."),
        ("next/font (Inter, Instrument Serif, JetBrains Mono)", "Body, italic accents, code."),
    ]
    story.append(kv_table(fe_rows, widths=(2.0 * inch, 4.4 * inch)))

    story.append(Spacer(1, 10))
    story.append(Paragraph("BACKEND", styles["section_eyebrow"]))
    be_rows = [
        ("FastAPI 0.115", "Typed routes + auto-generated OpenAPI at <code>/docs</code>."),
        ("Pydantic v2", "Single source of truth for the API contract."),
        ("pydantic-settings", "Env-driven config with provider auto-detection."),
        ("uvicorn[standard]", "ASGI server with uvloop, websockets, watchfiles."),
        ("httpx", "OpenAI / Groq HTTP calls."),
        ("NumPy", "Embedding vectors + similarity (no GPU, no model downloads)."),
        ("pypdf", "Resume PDF text extraction."),
        ("ReportLab", "PDF report rendering — pure Python, no system deps."),
        ("pytest + pytest-asyncio", "19 tests across normalizer, scorer, planner, API."),
    ]
    story.append(kv_table(be_rows, widths=(2.0 * inch, 4.4 * inch)))

    story.append(Spacer(1, 10))
    story.append(Paragraph("EXTERNAL SERVICES", styles["section_eyebrow"]))
    story.append(
        CalloutBox(
            "All optional. The app degrades to mock mode automatically.",
            "OpenAI — better question generation + answer grading + narrative "
            "(trial credits). Groq — same, free tier (Llama 3.1 70B). Mock — local "
            "deterministic generator, the default. <b>No paid services anywhere in "
            "the core demo.</b>",
            accent=EMERALD,
        )
    )
    return story


def s09_data(styles: dict) -> list:
    story = section_header(
        styles, "09 · Data model & catalogs", "The data is part of the product."
    )

    story.append(Paragraph("SKILL TAXONOMY ENTRY", styles["section_eyebrow"]))
    skill_json = """{
  "id": "react",
  "name": "React",
  "category": "frontend",
  "aliases": ["reactjs", "react.js"],
  "adjacent": ["nextjs", "typescript", "redux", "tailwind", "react query"],
  "depth_signals": ["hooks", "useeffect", "context", "suspense",
                    "server components", "memoization"]
}"""
    story.append(code_block(skill_json, styles))
    story.append(
        Paragraph(
            "<b>38 skills</b> across language, frontend, backend, data, ai, devops, "
            "cloud, tools, fundamentals, soft. Each carries aliases (for "
            "normalization), adjacency (for plan recommendations), and depth signals "
            "(for proficiency boosts and template question generation).",
            styles["body"],
        )
    )
    story.append(Spacer(1, 8))

    story.append(Paragraph("RESOURCE CATALOG ENTRY", styles["section_eyebrow"]))
    res_json = """{
  "id": "fast-ai-practical",
  "title": "fast.ai — Practical Deep Learning for Coders",
  "type": "course",
  "url": "https://course.fast.ai/",
  "duration_hours": 30,
  "skill_tags": ["machine-learning", "deep-learning", "pytorch"],
  "difficulty": "intermediate",
  "reason": "World-class free DL course that gets you to working models fast."
}"""
    story.append(code_block(res_json, styles))
    story.append(
        Paragraph(
            "<b>46 resources</b>, all free, all curated, every entry with a "
            "human-written reason for inclusion that surfaces in the plan UI.",
            styles["body"],
        )
    )
    story.append(Spacer(1, 8))

    story.append(Paragraph("SAMPLE FIXTURES", styles["section_eyebrow"]))
    story.append(
        Paragraph(
            "Three realistic JD/resume pairs ship in <code>samples.json</code>: "
            "<b>AI Engineer (RAG)</b>, <b>Senior Frontend Engineer</b>, "
            "<b>Data Platform Engineer</b>. Powers the &quot;Try demo data&quot; "
            "button and the test suite.",
            styles["body"],
        )
    )
    return story


def s10_api(styles: dict) -> list:
    story = section_header(styles, "10 · API reference", "Eight endpoints, all typed.")

    method_color = {
        "GET": EMERALD,
        "POST": INDIGO,
    }
    rows = []
    api = [
        ("GET", "/api/health", "Provider, demo flag, taxonomy size."),
        ("GET", "/api/samples", "Built-in sample JD/resume pairs."),
        ("POST", "/api/upload/resume", "PDF/TXT → extracted text."),
        ("POST", "/api/assessments", "Create session — returns scored skills + first questions."),
        ("GET", "/api/assessments/{id}", "Hydrate a session by id."),
        ("POST", "/api/assessments/answers", "Submit answers → rescored session + next questions."),
        ("POST", "/api/assessments/plan", "Generate a learning plan for the session."),
        ("GET", "/api/assessments/{id}/export.json", "Full session as JSON."),
        ("GET", "/api/assessments/{id}/export.pdf", "Polished multi-page PDF report."),
        ("GET", "/api/llm/info", "Currently active provider + model."),
    ]
    for method, path, desc in api:
        rows.append(
            [
                Pill(method, method_color.get(method, INDIGO)),
                Paragraph(
                    f"<font name='Courier-Bold' size=9 color='#0f172a'>{path}</font>",
                    styles["body_small"],
                ),
                Paragraph(desc, styles["body_small"]),
            ]
        )
    t = Table(rows, colWidths=[0.55 * inch, 2.2 * inch, 3.85 * inch], hAlign="LEFT")
    t.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LINEBELOW", (0, 0), (-1, -2), 0.4, LINE),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )
    story.append(t)

    story.append(Spacer(1, 14))
    story.append(
        CalloutBox(
            "OpenAPI auto-docs",
            "Visit <code>/docs</code> on the running backend for an interactive "
            "Swagger UI generated directly from the Pydantic schemas. The frontend "
            "types in <code>frontend/lib/types.ts</code> are kept in sync by hand "
            "with the same shapes.",
            accent=INDIGO,
        )
    )
    return story


def s11_pages(styles: dict) -> list:
    story = section_header(
        styles, "11 · Frontend pages walkthrough", "What lives where on screen."
    )
    pages = [
        (
            "/",
            "Landing",
            "Hero with cursor spotlight + animated metrics, How-it-works grid (6 steps "
            "with watermark numbers), sample-output with vertical gradient timeline.",
        ),
        (
            "/input",
            "Input form",
            "JD + resume textareas (or upload PDF), context card (target role, "
            "experience level, force-demo toggle), one-click sample loader.",
        ),
        (
            "/assess",
            "Adaptive interview",
            "Question card with rationale + word counter + progress bar, previous "
            "answers list, side panel with live fit ring + skill pulse + provider "
            "badge.",
        ),
        (
            "/results",
            "Dashboard",
            "Summary card with animated counters + 4-tile score grid, strengths / "
            "gaps cards, expandable skill matrix (click to see evidence + "
            "rationale), risks list, by-category breakdown, profile-vs-demand radar.",
        ),
        (
            "/plan",
            "Learning plan",
            "Horizon picker (7/14/30) + weekly hours slider, milestone tabs with "
            "task cards (focus pill + estimated hours + rationale), curated resource "
            "list with reasons + difficulty + duration.",
        ),
        (
            "/export",
            "Export & share",
            "PDF + JSON downloads, one-click clipboard summary, session metadata "
            "pills, demo summary preview cards.",
        ),
    ]
    for path, name, body in pages:
        rows = [
            [
                Paragraph(
                    f"<font name='Courier-Bold' size=10 color='#4f46e5'>{path}</font>",
                    styles["body"],
                ),
                Paragraph(f"<b>{name}</b><br/>{body}", styles["body"]),
            ]
        ]
        t = Table(rows, colWidths=[1.0 * inch, 5.6 * inch], hAlign="LEFT")
        t.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LINEBELOW", (0, 0), (-1, -1), 0.4, LINE),
                    ("TOPPADDING", (0, 0), (-1, -1), 8),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        story.append(t)
    return story


def s12_design(styles: dict) -> list:
    story = section_header(
        styles, "12 · Design system", "Premium dark, calm, confident."
    )

    story.append(Paragraph("TYPOGRAPHY", styles["section_eyebrow"]))
    story += bullets(
        styles,
        [
            "<b>Inter</b> — body and UI surface (variable weights via next/font).",
            "<b>Instrument Serif (italic)</b> — accent words inside headings; this is "
            "the single biggest premium signal in the UI.",
            "<b>JetBrains Mono</b> — numeric pills, inline code, hour budgets.",
        ],
    )
    story.append(
        Paragraph(
            "Hero / display sizes are fluid via <code>clamp()</code> so they scale "
            "naturally from phones to 4K monitors without breakpoints.",
            styles["body_muted"],
        )
    )

    story.append(Paragraph("COLOR & SURFACES", styles["section_eyebrow"]))
    story += bullets(
        styles,
        [
            "Background: deep navy <code>#06091c</code> with three drifting aurora "
            "blobs (indigo / magenta / cyan).",
            "Surfaces: 3-tier glass (<code>glass-subtle</code> / <code>glass</code> / "
            "<code>glass-strong</code>) — different blur + opacity for hierarchy.",
            "Cards have a gradient border that <i>activates on hover</i> via a CSS "
            "mask trick — feels expensive without being noisy.",
        ],
    )

    story.append(Paragraph("MOTION", styles["section_eyebrow"]))
    story += bullets(
        styles,
        [
            "Aurora blobs drift on 11s / 16s / 22s loops (different speeds = no "
            "visible repetition).",
            "Hero spotlight follows the cursor via CSS variables (zero React "
            "re-renders).",
            "Numbers count up with a Framer Motion spring when scrolled into view.",
            "Top scroll-progress bar (gradient) tracks page position.",
            "Buttons sweep a shine on hover.",
        ],
    )
    return story


def s13_testing(styles: dict) -> list:
    story = section_header(
        styles, "13 · Testing & quality", "Critical core is covered, end-to-end."
    )
    story.append(
        Paragraph(
            "Pytest suite of <b>19 tests</b> across four files. All tests pass in "
            "&lt;3s. Run with <code>pytest -q</code>.",
            styles["body"],
        )
    )
    rows = [
        (
            "test_normalizer.py",
            "Alias detection, period-tolerant boundaries, depth signals, recency, "
            "no-substring matching (jython ≠ python), evidence snippet content.",
        ),
        (
            "test_scorer.py",
            "Importance from JD, proficiency rises with evidence, low confidence when "
            "skill is JD-only, interview answers update scores, fit + overall in 0..100.",
        ),
        (
            "test_planner.py",
            "Plan targets gaps first, includes adjacent skills, all resources have "
            "URLs, respects horizon, summary is meaningful.",
        ),
        (
            "test_api.py",
            "Full lifecycle: create → answer → plan → JSON export + PDF export "
            "(verifies the response starts with <code>%PDF</code>).",
        ),
    ]
    story.append(kv_table(rows, widths=(1.6 * inch, 4.8 * inch)))

    story.append(Spacer(1, 10))
    story.append(Paragraph("QUALITY GATES", styles["section_eyebrow"]))
    story += bullets(
        styles,
        [
            "TypeScript <b>strict mode</b>; <code>tsc --noEmit</code> passes clean.",
            "ESLint passes with <b>0 warnings</b>.",
            "<code>next build</code> pre-renders all 9 routes statically.",
            "Backend boots in &lt;1s; tests finish in &lt;3s on M-series.",
            "PDF export verified to be a valid 3+ page PDF (binary header check).",
        ],
    )
    return story


def s14_demo_mode(styles: dict) -> list:
    story = section_header(
        styles, "14 · Demo mode & graceful fallbacks", "It always works."
    )
    story.append(
        Paragraph(
            "If <code>LLM_PROVIDER</code> is unset or the matching key is missing, "
            "<code>config.py</code> resolves <code>effective_provider</code> to "
            "<code>mock</code>. Every call site that reaches for the LLM passes a "
            "<code>fallback</code> dict that gets returned verbatim in mock mode.",
            styles["body"],
        )
    )
    story.append(Spacer(1, 8))
    story.append(Paragraph("WHAT STILL WORKS WITHOUT A KEY", styles["section_eyebrow"]))
    story += bullets(
        styles,
        [
            "Skill normalization (deterministic by design).",
            "Proficiency / confidence / fit scoring (deterministic).",
            "Question generation (template engine plugs in depth signals).",
            "Answer grading (rubric heuristic — length, depth, keywords, &quot;production&quot; markers).",
            "Strengths / gaps / risks lists (driven by real numbers).",
            "Learning plan (purely data-driven).",
            "PDF + JSON export.",
        ],
    )
    story.append(
        CalloutBox(
            "Visible to the user",
            "The UI shows a <b>Demo mode</b> badge on the assessment + export "
            "screens whenever the mock provider is active. <code>GET /api/health</code> "
            "and the footer also expose the active provider.",
            accent=AMBER,
        )
    )
    return story


def s15_files(styles: dict) -> list:
    story = section_header(styles, "15 · File structure", "Where to find anything.")
    tree = """Skill-Pilot/
├── README.md
├── SkillPilot-Judge-Brief.pdf      ← this document
├── backend/
│   ├── main.py                     FastAPI entry
│   ├── requirements.txt
│   ├── .env.example
│   ├── app/
│   │   ├── config.py               settings + provider auto-detection
│   │   ├── api/routes.py           all HTTP endpoints
│   │   ├── models/schemas.py       Pydantic v2 schemas (the API contract)
│   │   ├── services/
│   │   │   ├── taxonomy.py         loader for skills.json + resources.json
│   │   │   ├── normalizer.py       deterministic skill extraction
│   │   │   ├── embeddings.py       NumPy hashed-token embeddings
│   │   │   ├── parser.py           chunking + JD section detection
│   │   │   ├── scorer.py           proficiency / confidence / fit
│   │   │   ├── interviewer.py      adaptive Qs + answer grading
│   │   │   ├── planner.py          learning plan generator
│   │   │   ├── summarizer.py       strengths / gaps / risks narrative
│   │   │   ├── llm.py              OpenAI / Groq / mock client
│   │   │   └── orchestrator.py     session state machine + store
│   │   ├── data/
│   │   │   ├── skills.json         38-skill taxonomy
│   │   │   ├── resources.json      46 curated free resources
│   │   │   └── samples.json        3 demo JD/resume pairs
│   │   └── utils/pdf.py            ReportLab PDF rendering
│   ├── scripts/
│   │   └── generate_judge_brief.py THIS GENERATOR
│   └── tests/                      19 pytest cases
└── frontend/
    ├── package.json
    ├── tailwind.config.ts
    ├── app/
    │   ├── layout.tsx              dark root + global styles
    │   ├── page.tsx                Landing
    │   ├── globals.css             design tokens, glass system
    │   ├── input/page.tsx          JD + resume + samples
    │   ├── assess/page.tsx         adaptive interview chat
    │   ├── results/page.tsx        dashboard + matrix + radar
    │   ├── plan/page.tsx           timeline + curated resources
    │   └── export/page.tsx         PDF/JSON downloads + share
    ├── components/
    │   ├── ui/                     shadcn primitives (Button, Card, …)
    │   ├── shared/                 Header, footer, AuroraBackground,
    │   │                           ScrollProgress, Spotlight,
    │   │                           AnimatedNumber, ConfidenceRing,
    │   │                           EmptyState, SectionHeading, Loading
    │   ├── landing/                Hero, HowItWorks, SampleOutput
    │   ├── input/                  InputForm
    │   ├── assessment/             AssessmentClient, SkillPulse
    │   ├── results/                ResultsClient, SkillMatrix,
    │   │                           ScoreRadar, CategoryBreakdown
    │   ├── plan/                   PlanClient
    │   └── export/                 ExportClient
    └── lib/
        ├── api.ts                  typed API client
        ├── store.ts                Zustand session store (persisted)
        ├── types.ts                mirrored backend types
        └── utils.ts"""
    story.append(code_block(tree, styles))
    return story


def s16_qa(styles: dict) -> list:
    story = section_header(
        styles, "16 · Q&A prep", "Likely judge questions, crisp answers."
    )

    qa = [
        (
            "Why not just use ChatGPT to do all of this end-to-end?",
            "Three reasons. <b>1.</b> Determinism — judges and candidates both want "
            "to know <i>why</i> a score is what it is. We can point to the exact "
            "snippet. <b>2.</b> Cost / latency — the deterministic path runs in &lt;200ms "
            "with no API calls. <b>3.</b> Reliability — when the LLM is down or "
            "rate-limited, the app keeps working. The LLM enriches; it doesn't drive.",
        ),
        (
            "What's actually new here vs LinkedIn / Coursera / etc?",
            "We don't compete with content platforms — we tell you <i>which</i> free "
            "resources to open next, in what order, for the specific role you're "
            "targeting, with hours budgeted. The adaptive interview means we "
            "calibrate to your real depth, not just your resume keywords.",
        ),
        (
            "Is this a real RAG / vector store?",
            "It's an embedding-based similarity layer over a small curated catalog "
            "(46 resources), not a knowledge base RAG. We deliberately avoided the "
            "complexity of full RAG for the hackathon. The interface matches "
            "<code>sentence-transformers</code> — swapping to a real encoder + FAISS "
            "is a one-method change.",
        ),
        (
            "How do you handle prompt injection from a malicious resume?",
            "All LLM calls use the resume / JD as <i>data</i> in the user message — "
            "the system prompt never asks the model to follow instructions found in "
            "the data. The deterministic normalizer never executes anything. "
            "Production hardening would add input length caps + a content classifier.",
        ),
        (
            "Why no LangChain / LangGraph?",
            "The orchestration state space is tiny (5 states, &lt;200 lines). LangGraph "
            "would add a dependency for zero benefit. We wrote a small, readable "
            "state machine instead — easier to debug under demo pressure.",
        ),
        (
            "How would this scale to 1000s of users?",
            "Three changes. <b>1.</b> Replace <code>SessionStore</code> with Redis (one "
            "interface, two methods). <b>2.</b> Move the embedding service to a "
            "background worker if you swap in sentence-transformers. <b>3.</b> Add "
            "rate limiting + auth at the API edge. The frontend is already "
            "static-first so it scales for free on Vercel.",
        ),
        (
            "How do you know the resource recommendations are good?",
            "They're hand-curated — every resource ships with a one-line reason for "
            "its inclusion that we wrote. Future work: an eval harness that pairs "
            "JDs with expected gap lists and grades the plan output.",
        ),
        (
            "What if the user's resume is a 4-page PDF with weird formatting?",
            "<code>pypdf</code> extracts text on the upload endpoint, and the "
            "normalizer is purely text-based, so format quirks don't matter. The "
            "snippet extractor returns a 70-char window so even badly-extracted text "
            "produces useful evidence cards.",
        ),
        (
            "Why two languages? Could the backend be Node?",
            "FastAPI + Pydantic gives us free OpenAPI docs and the cleanest typed "
            "API contract on either side. Python also has the best ecosystem for the "
            "ML / NLP path we may evolve into. The frontend doesn't care what's on "
            "the other end of the wire.",
        ),
        (
            "How long did this actually take to build?",
            "Built in a single session for the hackathon — the design discipline "
            "comes from keeping each layer small and replaceable. The hardest part "
            "wasn't the AI plumbing; it was the curation work in <code>skills.json</code> "
            "and <code>resources.json</code>.",
        ),
    ]
    for q, a in qa:
        block = [
            Paragraph(
                f"<font color='#4f46e5'><b>Q.</b></font> &nbsp;{q}",
                ParagraphStyle(
                    "qa_q",
                    fontName="Helvetica-Bold",
                    fontSize=10.5,
                    leading=14,
                    textColor=INK,
                    spaceAfter=4,
                ),
            ),
            Paragraph(
                f"<font color='#475569'>{a}</font>",
                ParagraphStyle(
                    "qa_a",
                    fontName="Helvetica",
                    fontSize=10,
                    leading=14,
                    textColor=INK,
                    spaceAfter=10,
                ),
            ),
        ]
        story.append(KeepTogether(block))

    story.append(Spacer(1, 10))
    story.append(GradientBar(width=72, height=3))
    story.append(Spacer(1, 8))
    story.append(
        Paragraph(
            "<i>End of brief.</i> &nbsp; Built with care for the hackathon.",
            ParagraphStyle(
                "end",
                fontName="Helvetica-Oblique",
                fontSize=9,
                leading=12,
                textColor=INK_FAINT,
            ),
        )
    )
    return story


# --------------------------------------------------------------------------
# Document assembly
# --------------------------------------------------------------------------


def build_document(output_path: Path) -> None:
    styles = build_styles()

    doc = BaseDocTemplate(
        str(output_path),
        pagesize=LETTER,
        leftMargin=MARGIN_X,
        rightMargin=MARGIN_X,
        topMargin=MARGIN_Y,
        bottomMargin=MARGIN_Y,
        title="SkillPilot — Judge Brief",
        author="SkillPilot",
        subject="Hackathon judge briefing",
    )

    cover_frame = Frame(
        MARGIN_X,
        MARGIN_Y,
        CONTENT_WIDTH,
        PAGE_HEIGHT - 2 * MARGIN_Y,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )
    content_frame = Frame(
        MARGIN_X,
        MARGIN_Y,
        CONTENT_WIDTH,
        PAGE_HEIGHT - 2 * MARGIN_Y,
        leftPadding=0,
        rightPadding=0,
        topPadding=0,
        bottomPadding=0,
    )

    doc.addPageTemplates(
        [
            PageTemplate(id="cover", frames=[cover_frame], onPage=cover_canvas),
            PageTemplate(id="content", frames=[content_frame], onPage=content_canvas),
        ]
    )

    from reportlab.platypus.doctemplate import NextPageTemplate

    story: list = []
    # Cover
    story += cover_story(styles)
    story.append(NextPageTemplate("content"))
    story.append(PageBreak())

    # All content sections — each starts on a new page
    sections = [
        toc_story,
        s01_pitch,
        s02_flows,
        s03_architecture,
        s04_pipeline,
        s05_scoring,
        s06_interview,
        s07_planner,
        s08_stack,
        s09_data,
        s10_api,
        s11_pages,
        s12_design,
        s13_testing,
        s14_demo_mode,
        s15_files,
        s16_qa,
    ]
    for idx, section in enumerate(sections):
        story += section(styles)
        if idx < len(sections) - 1:
            story.append(PageBreak())

    doc.build(story)


def main() -> int:
    print(f"Generating judge brief → {OUTPUT_PATH}")
    build_document(OUTPUT_PATH)
    size_kb = OUTPUT_PATH.stat().st_size / 1024
    print(f"  ✓ wrote {OUTPUT_PATH.name} ({size_kb:,.1f} KB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
