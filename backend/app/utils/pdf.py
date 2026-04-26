"""PDF report rendering using ReportLab.

Returns the report as raw bytes so the API can stream it back as
``application/pdf`` without writing temp files to disk.
"""
from __future__ import annotations

from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from ..models.schemas import AssessmentSession


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    base.add(
        ParagraphStyle(
            name="HeroTitle",
            parent=base["Title"],
            fontSize=24,
            leading=28,
            textColor=colors.HexColor("#0f172a"),
            spaceAfter=4,
        )
    )
    base.add(
        ParagraphStyle(
            name="HeroSubtitle",
            parent=base["Normal"],
            fontSize=11,
            leading=15,
            textColor=colors.HexColor("#475569"),
            spaceAfter=12,
        )
    )
    base.add(
        ParagraphStyle(
            name="SectionHeader",
            parent=base["Heading2"],
            fontSize=14,
            leading=18,
            textColor=colors.HexColor("#1e293b"),
            spaceBefore=14,
            spaceAfter=6,
        )
    )
    base.add(
        ParagraphStyle(
            name="BodyTight",
            parent=base["Normal"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#0f172a"),
        )
    )
    base.add(
        ParagraphStyle(
            name="BodyMuted",
            parent=base["Normal"],
            fontSize=9,
            leading=13,
            textColor=colors.HexColor("#475569"),
        )
    )
    return base


def render_report(session: AssessmentSession) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        leftMargin=0.7 * inch,
        rightMargin=0.7 * inch,
        topMargin=0.7 * inch,
        bottomMargin=0.7 * inch,
        title="SkillPilot Assessment Report",
    )
    styles = _styles()
    story: list = []

    # Hero
    story.append(Paragraph("SkillPilot — Assessment Report", styles["HeroTitle"]))
    subtitle = (
        f"Generated {session.created_at.strftime('%b %d, %Y %H:%M UTC')}"
        f" • Provider: {session.provider}"
        f" • {'Demo mode' if session.demo_mode else 'Live mode'}"
    )
    story.append(Paragraph(subtitle, styles["HeroSubtitle"]))
    story.append(HRFlowable(color=colors.HexColor("#e2e8f0"), spaceBefore=2, spaceAfter=12))

    # Headline + score grid
    story.append(Paragraph(session.summary.headline, styles["SectionHeader"]))
    story.append(Paragraph(session.summary.narrative, styles["BodyTight"]))

    score_data = [
        ["Overall score", f"{session.summary.overall_score:.0f} / 100"],
        ["Fit score", f"{session.summary.fit_score:.0f} / 100"],
        ["Experience level", session.experience_level.title()],
        ["Target role", session.target_role or "—"],
    ]
    score_table = Table(score_data, colWidths=[2.0 * inch, 4.5 * inch])
    score_table.setStyle(
        TableStyle(
            [
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#475569")),
                ("TEXTCOLOR", (1, 0), (1, -1), colors.HexColor("#0f172a")),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LINEBELOW", (0, 0), (-1, -2), 0.4, colors.HexColor("#e2e8f0")),
            ]
        )
    )
    story.append(Spacer(1, 8))
    story.append(score_table)

    # Strengths / Gaps / Risks
    def bullets(title: str, items: list[str]) -> None:
        story.append(Paragraph(title, styles["SectionHeader"]))
        if not items:
            story.append(Paragraph("—", styles["BodyMuted"]))
            return
        for item in items:
            story.append(Paragraph(f"• {item}", styles["BodyTight"]))

    bullets("Strengths", session.summary.strengths)
    bullets("Gaps", session.summary.gaps)
    bullets("Risks", session.summary.risks)

    # Skill matrix
    story.append(PageBreak())
    story.append(Paragraph("Skill Matrix", styles["SectionHeader"]))
    skill_rows: list[list[str]] = [
        ["Skill", "Importance", "Proficiency", "Confidence", "Source"]
    ]
    for skill in session.skills:
        source_bits = []
        if skill.in_jd:
            source_bits.append("JD")
        if skill.in_resume:
            source_bits.append("Resume")
        skill_rows.append(
            [
                skill.name,
                skill.importance.replace("_", " ").title(),
                f"{int(skill.proficiency * 100)}%",
                f"{int(skill.confidence * 100)}% ({skill.confidence_band})",
                ", ".join(source_bits) or "—",
            ]
        )
    skill_table = Table(skill_rows, colWidths=[1.8 * inch, 1.2 * inch, 1.0 * inch, 1.6 * inch, 0.9 * inch])
    skill_table.setStyle(
        TableStyle(
            [
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#f1f5f9")),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
                ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.HexColor("#cbd5f5")),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    story.append(skill_table)

    # Interview Q&A
    answered = [q for q in session.questions if q.answered]
    if answered:
        story.append(Paragraph("Interview Highlights", styles["SectionHeader"]))
        for q in answered:
            story.append(Paragraph(f"<b>{q.skill_name}</b>: {q.question}", styles["BodyTight"]))
            quality = (
                f"Answer quality: {q.quality_score:.0%}" if q.quality_score is not None else "Answer recorded"
            )
            story.append(Paragraph(quality, styles["BodyMuted"]))
            story.append(Paragraph(q.answer or "", styles["BodyTight"]))
            story.append(Spacer(1, 6))

    # Learning plan
    if session.learning_plan:
        story.append(PageBreak())
        story.append(Paragraph("Personalized Learning Plan", styles["SectionHeader"]))
        story.append(
            Paragraph(
                f"{session.learning_plan.horizon_days}-day plan • "
                f"{session.learning_plan.total_hours}h total • "
                f"{session.learning_plan.weekly_hours_target}h / week target",
                styles["BodyMuted"],
            )
        )
        story.append(Paragraph(session.learning_plan.summary, styles["BodyTight"]))
        for milestone in session.learning_plan.milestones:
            story.append(Spacer(1, 6))
            story.append(Paragraph(milestone.title, styles["SectionHeader"]))
            story.append(Paragraph(f"~{milestone.estimated_hours}h • {milestone.summary}", styles["BodyMuted"]))
            for task in milestone.tasks:
                story.append(
                    Paragraph(
                        f"<b>{task.skill_name}</b> ({task.focus}) — ~{task.estimated_hours}h",
                        styles["BodyTight"],
                    )
                )
                story.append(Paragraph(task.rationale, styles["BodyMuted"]))
                for resource in task.resources:
                    story.append(
                        Paragraph(
                            f"• <link href='{resource.url}' color='#2563eb'>{resource.title}</link> "
                            f"({resource.type}, {resource.duration_hours}h, {resource.difficulty})",
                            styles["BodyTight"],
                        )
                    )
                    story.append(Paragraph(resource.reason, styles["BodyMuted"]))

    doc.build(story)
    return buffer.getvalue()
