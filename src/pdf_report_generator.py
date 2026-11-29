import os
import re
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    KeepTogether,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Palette
NAVY = colors.HexColor("#0f172a")
SLATE = colors.HexColor("#334155")
MUTED = colors.HexColor("#64748b")
INDIGO = colors.HexColor("#4338ca")
INDIGO_LIGHT = colors.HexColor("#eef2ff")
SURFACE = colors.HexColor("#f8fafc")
BORDER = colors.HexColor("#e2e8f0")
GREEN = colors.HexColor("#059669")
GREEN_BG = colors.HexColor("#ecfdf5")
AMBER = colors.HexColor("#d97706")
AMBER_BG = colors.HexColor("#fffbeb")


def _escape_xml(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _clean_bullet(text):
    """Strip any leading bullet characters so we never render double bullets."""
    return re.sub(r"^[\s•\-*·]+", "", str(text)).strip()


def _draw_footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    width, _ = A4
    canvas.drawString(
        doc.leftMargin,
        0.38 * inch,
        "ResumeIQ  |  Rule-Based ATS & Career Intelligence Report",
    )
    canvas.drawRightString(
        width - doc.rightMargin,
        0.38 * inch,
        f"Page {doc.page}",
    )
    canvas.restoreState()


def generate_pdf_report(report, output_path):
    os.makedirs(
        os.path.dirname(os.path.abspath(output_path)),
        exist_ok=True,
    )

    page_width, _ = A4
    margin = 0.55 * inch
    usable_width = page_width - (2 * margin)

    document = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=margin,
        leftMargin=margin,
        topMargin=0.5 * inch,
        bottomMargin=0.6 * inch,
    )

    base_styles = getSampleStyleSheet()

    banner_title = ParagraphStyle(
        "BannerTitle",
        parent=base_styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=19,
        leading=23,
        textColor=colors.white,
        spaceAfter=2,
    )
    banner_sub = ParagraphStyle(
        "BannerSub",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor("#cbd5e1"),
    )
    section_heading = ParagraphStyle(
        "SectionHeading",
        parent=base_styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=11.5,
        leading=15,
        textColor=NAVY,
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body",
        parent=base_styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.2,
        leading=13,
        textColor=SLATE,
    )
    small_muted = ParagraphStyle(
        "SmallMuted",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=8.5,
        leading=12,
        textColor=MUTED,
    )
    table_header_style = ParagraphStyle(
        "TableHeader",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=8.8,
        leading=12,
        textColor=colors.white,
    )
    cell_style = ParagraphStyle(
        "Cell",
        parent=base_styles["Normal"],
        fontName="Helvetica",
        fontSize=8.8,
        leading=12,
        textColor=SLATE,
    )
    cell_bold = ParagraphStyle(
        "CellBold",
        parent=cell_style,
        fontName="Helvetica-Bold",
        textColor=NAVY,
    )
    kpi_label_style = ParagraphStyle(
        "KPILabel",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=7.8,
        leading=10,
        textColor=MUTED,
        alignment=1,
    )
    kpi_value_style = ParagraphStyle(
        "KPIValue",
        parent=base_styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=17,
        leading=21,
        textColor=INDIGO,
        alignment=1,
    )

    story = []

    details = report.get("resume_details", {})
    candidate_name = _escape_xml(details.get("name") or "Candidate")
    candidate_email = _escape_xml(details.get("email") or "Not identified")
    candidate_phone = _escape_xml(details.get("phone") or "Not identified")
    generated_date = datetime.now().strftime("%b %d, %Y")

    # 1. Branded Header Banner
    banner_data = [
        [
            Paragraph("ResumeIQ Analysis Report", banner_title),
            Paragraph(f"Generated {generated_date}", banner_sub),
        ],
        [
            Paragraph(
                f"<b>{candidate_name}</b>  &bull;  {candidate_email}  &bull;  {candidate_phone}",
                banner_sub,
            ),
            "",
        ],
    ]
    banner = Table(
        banner_data,
        colWidths=[usable_width * 0.72, usable_width * 0.28],
    )
    banner.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), NAVY),
            ("SPAN", (0, 1), (1, 1)),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("ALIGN", (1, 0), (1, 0), "RIGHT"),
            ("TOPPADDING", (0, 0), (-1, 0), 14),
            ("BOTTOMPADDING", (0, 0), (-1, 0), 2),
            ("TOPPADDING", (0, 1), (-1, 1), 2),
            ("BOTTOMPADDING", (0, 1), (-1, 1), 14),
            ("LEFTPADDING", (0, 0), (-1, -1), 16),
            ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ])
    )
    story.append(banner)
    story.append(Spacer(1, 12))

    # 2. Executive KPI Summary Cards
    ats_score = report.get("ats_score", 0)
    quality = report.get("quality_result", {})
    quality_score = quality.get("quality_score", 0)
    skills = report.get("skills", [])

    kpi_table = Table(
        [
            [
                [
                    Paragraph("ATS COMPATIBILITY", kpi_label_style),
                    Spacer(1, 3),
                    Paragraph(f"{ats_score} / 100", kpi_value_style),
                ],
                [
                    Paragraph("QUALITY SCORE", kpi_label_style),
                    Spacer(1, 3),
                    Paragraph(f"{quality_score} / 100", kpi_value_style),
                ],
                [
                    Paragraph("SKILLS IDENTIFIED", kpi_label_style),
                    Spacer(1, 3),
                    Paragraph(str(len(skills)), kpi_value_style),
                ],
            ]
        ],
        colWidths=[usable_width / 3.0] * 3,
    )
    kpi_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
            ("BOX", (0, 0), (0, 0), 0.75, BORDER),
            ("BOX", (1, 0), (1, 0), 0.75, BORDER),
            ("BOX", (2, 0), (2, 0), 0.75, BORDER),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ])
    )
    story.append(kpi_table)
    story.append(Spacer(1, 8))

    def add_section_title(title):
        story.append(Paragraph(_escape_xml(title), section_heading))
        story.append(
            HRFlowable(
                width="100%",
                thickness=0.75,
                color=BORDER,
                spaceBefore=0,
                spaceAfter=6,
            )
        )

    def add_bullets(items):
        if not items:
            story.append(Paragraph("Not available.", small_muted))
            return
        for item in items:
            cleaned = _clean_bullet(item)
            if not cleaned:
                continue
            story.append(
                Paragraph(f"&bull;&nbsp; {_escape_xml(cleaned)}", body_style)
            )
            story.append(Spacer(1, 3))

    # 3. ATS Breakdown Table
    breakdown = report.get("ats_breakdown", {})
    if breakdown:
        ats_rows = [[
            Paragraph("Category", table_header_style),
            Paragraph("Score", table_header_style),
            Paragraph("Status", table_header_style),
        ]]
        for category, score_data in breakdown.items():
            if isinstance(score_data, dict):
                s = score_data.get("score", 0)
                m = score_data.get("max_score", 0)
                formatted = f"{s} / {m}"
                ratio = (s / m) if m else 0
                status_text = (
                    "Strong" if ratio >= 0.8 else ("Partial" if ratio > 0 else "Missing")
                )
            else:
                formatted = str(score_data)
                status_text = "-"
            ats_rows.append([
                Paragraph(
                    _escape_xml(str(category).replace("_", " ").title()),
                    cell_bold,
                ),
                Paragraph(_escape_xml(formatted), cell_style),
                Paragraph(_escape_xml(status_text), cell_style),
            ])

        ats_table = Table(
            ats_rows,
            colWidths=[usable_width * 0.54, usable_width * 0.23, usable_width * 0.23],
        )
        ats_style = [
            ("BACKGROUND", (0, 0), (-1, 0), INDIGO),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 10),
            ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ]
        for idx in range(1, len(ats_rows)):
            if idx % 2 == 0:
                ats_style.append(("BACKGROUND", (0, idx), (-1, idx), SURFACE))
        ats_table.setStyle(TableStyle(ats_style))

        story.append(
            KeepTogether([
                Paragraph("1. ATS Score Breakdown", section_heading),
                HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=6),
                ats_table,
            ])
        )
        story.append(Spacer(1, 4))

    # 4. Identified Skills (4-column compact grid)
    add_section_title("2. Identified Technical Skills")
    if skills:
        cols = 4
        skill_rows = []
        for i in range(0, len(skills), cols):
            chunk = skills[i:i + cols]
            row = [
                Paragraph(_escape_xml(s), cell_bold) for s in chunk
            ]
            while len(row) < cols:
                row.append("")
            skill_rows.append(row)

        skill_table = Table(
            skill_rows,
            colWidths=[usable_width / cols] * cols,
        )
        skill_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), INDIGO_LIGHT),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.white),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ])
        )
        story.append(skill_table)
    else:
        story.append(Paragraph("No technical skills identified.", small_muted))

    # 5. Quality Checker Table
    if quality and quality.get("checks"):
        q_rows = [[
            Paragraph("Quality Check", table_header_style),
            Paragraph("Status", table_header_style),
            Paragraph("Details", table_header_style),
        ]]
        q_style = [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]
        for idx, chk in enumerate(quality.get("checks", []), start=1):
            status_val = chk.get("status", "Unknown")
            is_pass = status_val.lower() == "passed"
            status_color = GREEN if is_pass else AMBER
            status_bg = GREEN_BG if is_pass else AMBER_BG

            status_para_style = ParagraphStyle(
                f"Status{idx}",
                parent=cell_bold,
                textColor=status_color,
            )
            q_rows.append([
                Paragraph(_escape_xml(chk.get("name", "Check")), cell_bold),
                Paragraph(_escape_xml(status_val.upper()), status_para_style),
                Paragraph(_escape_xml(chk.get("details", "")), cell_style),
            ])
            q_style.append(("BACKGROUND", (1, idx), (1, idx), status_bg))
            if idx % 2 == 0:
                q_style.append(("BACKGROUND", (0, idx), (0, idx), SURFACE))
                q_style.append(("BACKGROUND", (2, idx), (2, idx), SURFACE))

        q_table = Table(
            q_rows,
            colWidths=[usable_width * 0.28, usable_width * 0.22, usable_width * 0.50],
        )
        q_table.setStyle(TableStyle(q_style))
        story.append(
            KeepTogether([
                Paragraph("3. Resume Quality Assessment", section_heading),
                HRFlowable(width="100%", thickness=0.75, color=BORDER, spaceAfter=6),
                q_table,
            ])
        )

    # 6. Education
    add_section_title("4. Education")
    add_bullets(report.get("education", []))

    # 7. Experience
    add_section_title("5. Work Experience")
    add_bullets(report.get("experience", []))

    # 8. Recommended Job Roles (Compact Table)
    recommendations = report.get("job_role_recommendations", [])
    add_section_title("6. Recommended Job Roles")
    if recommendations:
        role_rows = [[
            Paragraph("Role", table_header_style),
            Paragraph("Match", table_header_style),
            Paragraph("Matched Skills", table_header_style),
        ]]
        for role in recommendations:
            matched_str = ", ".join(role.get("matched_skills", [])) or "None"
            role_rows.append([
                Paragraph(_escape_xml(role.get("role", "Unknown")), cell_bold),
                Paragraph(
                    f"{role.get('match_percentage', 0)}%",
                    cell_bold,
                ),
                Paragraph(_escape_xml(matched_str), cell_style),
            ])
        role_table = Table(
            role_rows,
            colWidths=[usable_width * 0.28, usable_width * 0.14, usable_width * 0.58],
        )
        role_style = [
            ("BACKGROUND", (0, 0), (-1, 0), INDIGO),
            ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("LEFTPADDING", (0, 0), (-1, -1), 8),
            ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ]
        for idx in range(1, len(role_rows)):
            if idx % 2 == 0:
                role_style.append(("BACKGROUND", (0, idx), (-1, idx), SURFACE))
        role_table.setStyle(TableStyle(role_style))
        story.append(role_table)
    else:
        story.append(Paragraph("No matching roles identified.", small_muted))

    # 9. Improvement Suggestions
    all_suggestions = list(report.get("suggestions", []))
    for qs in quality.get("suggestions", []):
        if qs not in all_suggestions:
            all_suggestions.append(qs)
    add_section_title("7. Improvement Suggestions")
    add_bullets(all_suggestions)

    # 10. Optional Job Description Match & Multi-Job Comparison (only if provided)
    job_match = report.get("job_match")
    if job_match:
        add_section_title("8. Target Job Description Match")
        match_table = Table(
            [
                [
                    Paragraph("Match Score", cell_bold),
                    Paragraph(f"{job_match.get('match_percentage', 0)}%", cell_bold),
                ],
                [
                    Paragraph("Matched Skills", cell_bold),
                    Paragraph(
                        _escape_xml(
                            ", ".join(job_match.get("matched_skills", [])) or "None"
                        ),
                        cell_style,
                    ),
                ],
                [
                    Paragraph("Missing Skills", cell_bold),
                    Paragraph(
                        _escape_xml(
                            ", ".join(job_match.get("missing_skills", [])) or "None"
                        ),
                        cell_style,
                    ),
                ],
            ],
            colWidths=[usable_width * 0.25, usable_width * 0.75],
        )
        match_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, -1), SURFACE),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ])
        )
        story.append(match_table)

    multi_comparison = report.get("multi_job_comparison", {})
    comparisons = multi_comparison.get("comparisons", [])
    if comparisons:
        add_section_title("9. Multi-Job Description Comparison")
        comp_rows = [[
            Paragraph("Rank", table_header_style),
            Paragraph("Job", table_header_style),
            Paragraph("Match", table_header_style),
            Paragraph("Matched / Missing Skills", table_header_style),
        ]]
        for job in comparisons:
            matched = ", ".join(job.get("matched_skills", [])) or "None"
            missing = ", ".join(job.get("missing_skills", [])) or "None"
            comp_rows.append([
                Paragraph(f"#{job.get('rank', '-')}", cell_bold),
                Paragraph(f"Job {job.get('job_number', '-')}", cell_bold),
                Paragraph(f"{job.get('match_percentage', 0)}%", cell_bold),
                Paragraph(
                    _escape_xml(f"Matched: {matched} | Missing: {missing}"),
                    cell_style,
                ),
            ])
        comp_table = Table(
            comp_rows,
            colWidths=[
                usable_width * 0.1,
                usable_width * 0.14,
                usable_width * 0.12,
                usable_width * 0.64,
            ],
        )
        comp_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("GRID", (0, 0), (-1, -1), 0.5, BORDER),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
            ])
        )
        story.append(comp_table)

    document.build(
        story,
        onFirstPage=_draw_footer,
        onLaterPages=_draw_footer,
    )

    return output_path
