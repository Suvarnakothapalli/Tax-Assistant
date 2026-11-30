"""Downloadable PDF tax summary report generator using ReportLab."""

from __future__ import annotations

import io
from datetime import datetime
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


def _inr(value: float | int) -> str:
    return f"Rs. {round(float(value or 0)):,}"


def generate_tax_report_pdf(
    profile: dict[str, Any],
    income: dict[str, Any],
    comparison: dict[str, Any],
    opportunities: list[dict[str, Any]],
) -> bytes:
    """Render a clean executive PDF report with income, deductions, regime comparison, and recommendations."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
        title=f"Tax Planning Report - {comparison['financial_year']}",
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor("#1E3A8A")
    indigo = colors.HexColor("#4F46E5")
    slate_bg = colors.HexColor("#F8FAFC")
    border_col = colors.HexColor("#CBD5E1")

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontSize=18,
        textColor=navy,
        spaceAfter=4,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontSize=9.5,
        textColor=colors.HexColor("#475569"),
        spaceAfter=12,
    )
    section_style = ParagraphStyle(
        "SectionTitle",
        parent=styles["Heading2"],
        fontSize=12,
        textColor=navy,
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "BodySmall",
        parent=styles["Normal"],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#1E293B"),
    )

    old_r = comparison["old_regime"]
    new_r = comparison["new_regime"]

    elements: list[Any] = []
    elements.append(Paragraph("AI-Powered Tax Planning & Optimisation Report", title_style))
    elements.append(
        Paragraph(
            f"Financial Year: <b>{comparison['financial_year']}</b> ({comparison['assessment_year']}) &nbsp;|&nbsp; "
            f"Generated on: {datetime.now().strftime('%d %b %Y, %I:%M %p')}",
            subtitle_style,
        )
    )

    # Taxpayer Details
    elements.append(Paragraph("1. Taxpayer Profile", section_style))
    profile_rows = [
        ["Taxpayer Name", profile.get("full_name", "-"), "Residential Status", profile.get("residential_status", "Resident")],
        ["Email", profile.get("email", "-"), "Age / Category", f"{profile.get('age', 30)} yrs ({profile.get('employment_type', 'Salaried')})"],
        ["PAN", profile.get("pan") or "Not Provided", "Recommended Regime", comparison["recommended_label"]],
    ]
    profile_table = Table(profile_rows, colWidths=[34 * mm, 56 * mm, 36 * mm, 48 * mm])
    profile_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, -1), slate_bg),
                ("BACKGROUND", (2, 0), (2, -1), slate_bg),
                ("GRID", (0, 0), (-1, -1), 0.5, border_col),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(profile_table)

    # Regime Comparison Summary
    elements.append(Paragraph("2. Old vs New Tax Regime Comparison", section_style))
    comp_rows = [
        ["Metric", "Old Tax Regime", "New Tax Regime"],
        ["Gross Total Income", _inr(old_r["gross_total_income"]), _inr(new_r["gross_total_income"])],
        ["Total Deductions & Exemptions", _inr(old_r["total_deductions"]), _inr(new_r["total_deductions"])],
        ["Total Taxable Income", _inr(old_r["total_taxable_income"]), _inr(new_r["total_taxable_income"])],
        ["Slab + Capital Gains Tax", _inr(old_r["slab_tax"] + old_r["special_cg_tax"]), _inr(new_r["slab_tax"] + new_r["special_cg_tax"])],
        ["Section 87A Rebate & Relief", f"- {_inr(old_r['rebate_87a'] + old_r['marginal_relief_87a'])}", f"- {_inr(new_r['rebate_87a'] + new_r['marginal_relief_87a'])}"],
        ["Surcharge", _inr(old_r["surcharge"]), _inr(new_r["surcharge"])],
        ["Tax Before Cess", _inr(old_r["tax_before_cess"]), _inr(new_r["tax_before_cess"])],
        ["Health & Education Cess (4%)", _inr(old_r["cess"]), _inr(new_r["cess"])],
        ["Total Estimated Tax Liability", _inr(old_r["total_tax"]), _inr(new_r["total_tax"])],
    ]
    comp_table = Table(comp_rows, colWidths=[80 * mm, 47 * mm, 47 * mm])
    comp_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), navy),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#EEF2FF")),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("TEXTCOLOR", (0, -1), (-1, -1), indigo),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.5, border_col),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("PADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(comp_table)
    elements.append(Spacer(1, 6))
    elements.append(
        Paragraph(
            f"<b>Verdict:</b> {comparison['recommended_label']} is optimal, yielding potential savings of "
            f"<b>{_inr(comparison['potential_savings'])}</b>.",
            body_style,
        )
    )

    # Income Head Summary
    elements.append(Paragraph("3. Income Breakdown by Head", section_style))
    inc_b = old_r["income_breakdown"]
    income_rows = [
        ["Income Head", "Gross Amount"],
        ["Salary Income (Gross)", _inr(inc_b["gross_salary"])],
        ["House Property Rental Income", _inr(inc_b["house_property"]["rental_income"])],
        ["Business / Profession Income", _inr(inc_b["business_income"])],
        ["Capital Gains (STCG + LTCG)", _inr(inc_b["capital_gains"]["total"])],
        ["Other Sources (Interest, Dividend, Other)", _inr(inc_b["other_sources"]["total"])],
        ["Gross Total Income", _inr(old_r["gross_total_income"])],
    ]
    income_table = Table(income_rows, colWidths=[120 * mm, 54 * mm])
    income_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), navy),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
                ("BACKGROUND", (0, -1), (-1, -1), slate_bg),
                ("ALIGN", (1, 0), (1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.5, border_col),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("PADDING", (0, 0), (-1, -1), 5.5),
            ]
        )
    )
    elements.append(income_table)

    # Deductions Breakdown
    elements.append(Paragraph("4. Chapter VI-A Deductions Comparison", section_style))
    new_map = {item["section"]: item["allowed"] for item in new_r["chapter_via_breakdown"]}
    ded_rows = [["Section", "Description", "Claimed", "Old Allowed", "New Allowed"]]
    for item in old_r["chapter_via_breakdown"]:
        sec = item["section"]
        ded_rows.append(
            [
                sec,
                item["label"],
                _inr(item["claimed"]),
                _inr(item["allowed"]),
                _inr(new_map.get(sec, 0)),
            ]
        )
    ded_table = Table(ded_rows, colWidths=[24 * mm, 66 * mm, 28 * mm, 28 * mm, 28 * mm])
    ded_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), navy),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (2, 0), (-1, -1), "RIGHT"),
                ("GRID", (0, 0), (-1, -1), 0.5, border_col),
                ("FONTSIZE", (0, 0), (-1, -1), 8),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(ded_table)

    # Tax-Saving Opportunities
    if opportunities:
        elements.append(Paragraph("5. Identified Tax-Saving Opportunities", section_style))
        for idx, opp in enumerate(opportunities[:6], start=1):
            sav_text = (
                f" (Est. Savings: {_inr(opp['estimated_savings'])})"
                if opp.get("savings_calculable") and opp.get("estimated_savings")
                else ""
            )
            elements.append(
                Paragraph(
                    f"<b>{idx}. {opp['title']}</b> [{opp['applicable_regime']}]{sav_text}<br/>{opp['reason']}",
                    body_style,
                )
            )
            elements.append(Spacer(1, 4))

    elements.append(Spacer(1, 8))
    elements.append(
        Paragraph(
            "Disclaimer: Calculations are deterministic based on configured Indian Income Tax rules for the selected "
            "financial year and user-provided figures. Consult a Chartered Accountant before filing your ITR.",
            subtitle_style,
        )
    )

    doc.build(elements)
    pdf_bytes = buffer.getvalue()
    buffer.close()
    return pdf_bytes
