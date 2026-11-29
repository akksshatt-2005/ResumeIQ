
import os

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)


def generate_pdf_report(report, output_path):

    os.makedirs(
        os.path.dirname(os.path.abspath(output_path)),
        exist_ok=True
    )

    document = SimpleDocTemplate(
        output_path,
        pagesize=A4,
        rightMargin=0.6 * inch,
        leftMargin=0.6 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.6 * inch
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#4338ca"),
        fontSize=22,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#3730a3"),
        spaceBefore=14,
        spaceAfter=8
    )

    normal_style = styles["BodyText"]

    story = []

    def _escape_xml(text):
        return (
            str(text)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )

    def add_heading(text):
        story.append(Paragraph(_escape_xml(text), heading_style))

    def add_item(label, value):
        story.append(
            Paragraph(
                f"<b>{_escape_xml(label)}:</b> {_escape_xml(value)}",
                normal_style
            )
        )
        story.append(Spacer(1, 6))

    def add_list(items):
        if not items:
            story.append(
                Paragraph("Not available.", normal_style)
            )
            return

        for item in items:
            safe_item = (
                str(item)
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
            )

            story.append(
                Paragraph(f"&bull; {safe_item}", normal_style)
            )
            story.append(Spacer(1, 5))

    # 1. Title
    story.append(
        Paragraph("ResumeIQ Analysis Report", title_style)
    )

    story.append(
        Paragraph(
            "Resume analysis and career recommendations",
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    # 2. Resume Details
    add_heading("1. Resume Details")

    details = report.get("resume_details", {})

    add_item("Name", details.get("name") or "Not identified")
    add_item("Email", details.get("email") or "Not identified")
    add_item("Phone", details.get("phone") or "Not identified")

    # 3. ATS Score
    add_heading("2. ATS Score")

    add_item(
        "ATS Score",
        f"{report.get('ats_score', 0)}/100"
    )

    breakdown = report.get("ats_breakdown", {})

    if breakdown:

        table_data = [["Category", "Score"]]

        for category, score_data in breakdown.items():

            if isinstance(score_data, dict):
                score = score_data.get("score", 0)
                max_score = score_data.get("max_score", 0)
                formatted_score = f"{score}/{max_score}"
            else:
                formatted_score = str(score_data)

            table_data.append([
                str(category).replace("_", " ").title(),
                formatted_score
            ])

        table = Table(
            table_data,
            colWidths=[3.5 * inch, 2 * inch]
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4338ca")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7),
        ]))

        story.append(table)

    # 4. Skills
    add_heading("3. Identified Skills")
    add_list(report.get("skills", []))

    # 5. Education
    add_heading("4. Education")
    add_list(report.get("education", []))

    # 6. Experience
    add_heading("5. Experience")
    add_list(report.get("experience", []))

    # 7. Suggestions
    add_heading("6. Resume Improvement Suggestions")
    add_list(report.get("suggestions", []))

    # 8. Quality Checker
    quality = report.get("quality_result", {})

    add_heading("7. Resume Quality Checker")

    if quality:

        add_item(
            "Quality Score",
            f"{quality.get('quality_score', 0)}/100"
        )

        for check in quality.get("checks", []):

            add_item(
                check.get("name", "Check"),
                f"{check.get('status', 'Unknown')} - "
                f"{check.get('details', '')}"
            )

        add_heading("Quality Improvement Suggestions")
        add_list(quality.get("suggestions", []))

    # 9. Job Role Recommendations
    add_heading("8. Recommended Job Roles")

    recommendations = report.get(
        "job_role_recommendations", []
    )

    if recommendations:

        for role in recommendations:

            add_item(
                role.get("role", "Unknown"),
                f"{role.get('match_percentage', 0)}% match"
            )

            add_list(role.get("matched_skills", []))

    else:
        add_item(
            "Recommendations",
            "No matching roles identified."
        )

    # 10. Single Job Description Match
    add_heading("9. Job Description Match")

    job_match = report.get("job_match")

    if job_match:

        add_item(
            "Match Percentage",
            f"{job_match.get('match_percentage', 0)}%"
        )

        add_item(
            "Matched Skills",
            ", ".join(job_match.get("matched_skills", [])) or "None"
        )

        add_item(
            "Missing Skills",
            ", ".join(job_match.get("missing_skills", [])) or "None"
        )

    else:

        add_item(
            "Job Matching",
            "No job description was provided."
        )

    # 11. Multiple Job Description Comparison
    add_heading("10. Multiple Job Description Comparison")

    multi_comparison = report.get(
        "multi_job_comparison", {}
    )

    comparisons = multi_comparison.get(
        "comparisons", []
    )

    if comparisons:

        add_item(
            "Total Jobs Compared",
            multi_comparison.get("total_jobs_compared", len(comparisons))
        )

        best_match = multi_comparison.get("best_match")

        if best_match:

            add_heading("Best Matching Job")

            add_item(
                "Job Description",
                best_match.get("job_number", "Unknown")
            )

            add_item(
                "Match Percentage",
                f"{best_match.get('match_percentage', 0)}%"
            )

        add_heading("Job Comparison Rankings")

        table_data = [
            ["Rank", "Job Description", "Match"]
        ]

        for job in comparisons:

            table_data.append([
                str(job.get("rank", "-")),
                f"Job {job.get('job_number', '-')}",
                f"{job.get('match_percentage', 0)}%"
            ])

        comparison_table = Table(
            table_data,
            colWidths=[
                1 * inch,
                2.5 * inch,
                1.5 * inch
            ]
        )

        comparison_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4338ca")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7),
        ]))

        story.append(comparison_table)

        for job in comparisons:

            add_heading(
                f"Job Description {job.get('job_number', '-')}"
            )

            add_item(
                "Match Percentage",
                f"{job.get('match_percentage', 0)}%"
            )

            add_item(
                "Matched Skills",
                ", ".join(job.get("matched_skills", [])) or "None"
            )

            add_item(
                "Missing Skills",
                ", ".join(job.get("missing_skills", [])) or "None"
            )

    else:

        add_item(
            "Comparison",
            "No multiple job descriptions were provided."
        )

    # Build PDF
    document.build(story)

    return output_path
