"""
ReportLab PDF Report Generator for Construction Intelligence Reports.
Builds polished multi-section executive PDFs containing:
- Project details
- Project progress breakdown
- Budget analysis
- Material inventory & low-stock alerts
- Labour & attendance summary
- Delay prediction results
- AI / rule-based recommendations
"""

from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import inch
    from reportlab.platypus import (
        Paragraph,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


def _inr(value: float) -> str:
    v = round(float(value or 0))
    return f"INR {v:,.0f}"


def generate_project_pdf_report(
    output_path: str,
    report_title: str,
    project: Dict[str, Any] | None,
    progress_entries: List[Dict[str, Any]],
    materials: List[Dict[str, Any]],
    workers: List[Dict[str, Any]],
    latest_delay: Dict[str, Any] | None,
    latest_cost: Dict[str, Any] | None,
    recommendations: List[str],
    generated_by: str = "System Administrator",
) -> Dict[str, Any]:
    """Generate a structured PDF report using ReportLab and return file metadata."""
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    if not REPORTLAB_AVAILABLE:
        raise RuntimeError(
            "ReportLab is not installed. Run `pip install reportlab` in the backend environment."
        )

    doc = SimpleDocTemplate(
        str(out),
        pagesize=A4,
        leftMargin=0.55 * inch,
        rightMargin=0.55 * inch,
        topMargin=0.6 * inch,
        bottomMargin=0.55 * inch,
        title=report_title,
    )

    styles = getSampleStyleSheet()
    primary = colors.HexColor("#0F2942")
    accent = colors.HexColor("#1D6FE2")
    light_bg = colors.HexColor("#F1F6FC")
    border_clr = colors.HexColor("#CBD5E1")
    text_muted = colors.HexColor("#475569")

    title_style = ParagraphStyle(
        "BannerTitle", parent=styles["Heading1"], fontSize=18, leading=22,
        textColor=colors.white, spaceAfter=4,
    )
    sub_style = ParagraphStyle(
        "BannerSub", parent=styles["Normal"], fontSize=9.5, leading=13,
        textColor=colors.HexColor("#CFE2FA"),
    )
    section_style = ParagraphStyle(
        "SectionHeader", parent=styles["Heading2"], fontSize=12.5, leading=16,
        textColor=primary, spaceBefore=14, spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "Body", parent=styles["Normal"], fontSize=9.5, leading=13.5, textColor=colors.HexColor("#1E293B"),
    )
    muted_style = ParagraphStyle(
        "Muted", parent=styles["Normal"], fontSize=8.5, leading=12, textColor=text_muted,
    )

    elements = []

    # Header banner
    banner_data = [
        [Paragraph(report_title, title_style)],
        [Paragraph(
            f"AI-Powered Construction Management &amp; Intelligence System  |  "
            f"Generated: {datetime.now().strftime('%d %b %Y, %I:%M %p')}  |  Prepared by: {generated_by}",
            sub_style,
        )],
    ]
    banner = Table(banner_data, colWidths=[7.1 * inch])
    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), primary),
        ("LEFTPADDING", (0, 0), (-1, -1), 16),
        ("RIGHTPADDING", (0, 0), (-1, -1), 16),
        ("TOPPADDING", (0, 0), (0, 0), 14),
        ("BOTTOMPADDING", (0, 1), (0, 1), 12),
    ]))
    elements.append(banner)
    elements.append(Spacer(1, 10))

    # 1. Project Details
    elements.append(Paragraph("1. Project Details &amp; Budget Summary", section_style))
    if project:
        total_b = float(project.get("total_budget") or 0)
        spent_b = float(project.get("spent_budget") or 0)
        rem_b = max(0.0, total_b - spent_b)
        util_pct = (spent_b / total_b * 100) if total_b else 0.0
        p_rows = [
            ["Project Name", str(project.get("name", "-")), "Project ID", str(project.get("project_code", "-"))],
            ["Location", str(project.get("location", "-")), "Building Type", str(project.get("building_type", "-"))],
            ["Floors / Area", f"{project.get('floors', 1)} floors / {project.get('area_sqft', 0):,.0f} sq.ft", "Status", str(project.get("status", "-"))],
            ["Start Date", str(project.get("start_date", "-")), "Target Completion", str(project.get("expected_completion_date", "-"))],
            ["Project Manager", str(project.get("manager_name", "-")), "Progress", f"{project.get('progress_pct', 0)}%"],
            ["Total Budget", _inr(total_b), "Spent / Utilization", f"{_inr(spent_b)} ({util_pct:.1f}%)"],
            ["Remaining Budget", _inr(rem_b), "Data Mode", "Academic Demo System"],
        ]
        t = Table(p_rows, colWidths=[1.35 * inch, 2.2 * inch, 1.45 * inch, 2.1 * inch])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (0, -1), light_bg),
            ("BACKGROUND", (2, 0), (2, -1), light_bg),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1E293B")),
            ("GRID", (0, 0), (-1, -1), 0.5, border_clr),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ("RIGHTPADDING", (0, 0), (-1, -1), 7),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        elements.append(t)
    else:
        elements.append(Paragraph("Portfolio-wide summary report covering all tracked projects.", body_style))

    # 2. Cost Estimation snapshot (if present)
    if latest_cost:
        elements.append(Paragraph("2. Latest Cost Estimation Snapshot", section_style))
        c_rows = [
            ["Component", "Amount", "Component", "Amount"],
            ["Cement Cost", _inr(latest_cost.get("cement_cost", 0)), "Steel Cost", _inr(latest_cost.get("steel_cost", 0))],
            ["Sand Cost", _inr(latest_cost.get("sand_cost", 0)), "Labour Cost", _inr(latest_cost.get("labour_cost", 0))],
            ["Other Expenses", _inr(latest_cost.get("other_expenses", 0)), "Total Estimated", _inr(latest_cost.get("total_estimated_cost", 0))],
        ]
        ct = Table(c_rows, colWidths=[1.6 * inch, 1.95 * inch, 1.6 * inch, 1.95 * inch])
        ct.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), accent),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTNAME", (2, 3), (3, 3), "Helvetica-Bold"),
            ("BACKGROUND", (2, 3), (3, 3), light_bg),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("GRID", (0, 0), (-1, -1), 0.5, border_clr),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        elements.append(ct)

    # 3. Project Progress
    elements.append(Paragraph("3. Construction Progress Milestones", section_style))
    if progress_entries:
        pr_rows = [["Phase / Milestone", "Planned %", "Actual %", "Variance", "Remarks"]]
        for entry in progress_entries[:10]:
            pl = float(entry.get("planned_progress") or 0)
            ac = float(entry.get("actual_progress") or 0)
            diff = ac - pl
            pr_rows.append([
                str(entry.get("phase_name", ""))[:36],
                f"{pl:.0f}%",
                f"{ac:.0f}%",
                f"{diff:+.0f}%",
                str(entry.get("remarks") or "-")[:42],
            ])
        pt = Table(pr_rows, colWidths=[2.3 * inch, 0.8 * inch, 0.8 * inch, 0.8 * inch, 2.4 * inch])
        pt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), primary),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, light_bg]),
            ("GRID", (0, 0), (-1, -1), 0.5, border_clr),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        elements.append(pt)
    else:
        elements.append(Paragraph("No milestone progress records logged yet.", body_style))

    # 4. Material Inventory
    elements.append(Paragraph("4. Material Inventory &amp; Stock Alerts", section_style))
    if materials:
        m_rows = [["Material", "Category", "Available", "Reorder", "Unit Price", "Status"]]
        for m in materials[:12]:
            avail = float(m.get("available_quantity") or 0)
            reorder = float(m.get("reorder_level") or 0)
            status_lbl = "LOW STOCK" if avail <= reorder else "OK"
            m_rows.append([
                str(m.get("name", ""))[:26],
                str(m.get("category", "")),
                f"{avail:,.1f} {m.get('unit', '')}"[:18],
                f"{reorder:,.1f}",
                _inr(m.get("unit_price", 0)),
                status_lbl,
            ])
        mt = Table(m_rows, colWidths=[1.85 * inch, 0.9 * inch, 1.3 * inch, 0.8 * inch, 1.2 * inch, 1.05 * inch])
        mt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), primary),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, light_bg]),
            ("GRID", (0, 0), (-1, -1), 0.5, border_clr),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        elements.append(mt)
    else:
        elements.append(Paragraph("No materials recorded.", body_style))

    # 5. Workforce Summary
    elements.append(Paragraph("5. Labour &amp; Workforce Allocation", section_style))
    if workers:
        w_rows = [["Code", "Worker Name", "Category", "Skill Level", "Daily Wage", "Status"]]
        for w in workers[:12]:
            w_rows.append([
                str(w.get("worker_code", "")),
                str(w.get("full_name", ""))[:24],
                str(w.get("category", "")),
                str(w.get("skill_level", "")),
                _inr(w.get("daily_wage", 0)),
                str(w.get("availability_status", "")),
            ])
        wt = Table(w_rows, colWidths=[0.85 * inch, 1.85 * inch, 1.15 * inch, 1.0 * inch, 1.15 * inch, 1.1 * inch])
        wt.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), primary),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, light_bg]),
            ("GRID", (0, 0), (-1, -1), 0.5, border_clr),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]))
        elements.append(wt)
    else:
        elements.append(Paragraph("No worker records available.", body_style))

    # 6. Delay Prediction
    elements.append(Paragraph("6. Delay Risk Assessment", section_style))
    if latest_delay:
        elements.append(Paragraph(
            f"<b>Risk Level:</b> {latest_delay.get('risk_level', 'N/A')}  |  "
            f"<b>Risk Score:</b> {latest_delay.get('risk_score', 0)}/100  |  "
            f"<b>Estimated Delay:</b> {latest_delay.get('estimated_delay_days', 0)} days",
            body_style,
        ))
        elements.append(Paragraph(
            f"<i>Source: {latest_delay.get('model_mode', 'Demo Prediction')}</i>",
            muted_style,
        ))
        for factor in (latest_delay.get("factors_json") or latest_delay.get("potential_delay_factors") or [])[:5]:
            elements.append(Paragraph(f"• {factor}", body_style))
    else:
        elements.append(Paragraph("No delay risk assessment has been recorded for this project yet.", body_style))

    # 7. Recommendations
    elements.append(Paragraph("7. Recommendations &amp; Next Actions", section_style))
    if recommendations:
        for rec in recommendations[:8]:
            elements.append(Paragraph(f"• {rec}", body_style))
    else:
        elements.append(Paragraph("• Continue weekly progress tracking and proactive material replenishment.", body_style))

    elements.append(Spacer(1, 14))
    elements.append(Paragraph(
        "Disclaimer: This report is generated by an academic B.Tech demonstration system. "
        "Delay risk scores using the rule-based model are labeled as demo predictions and are not validated statistical forecasts.",
        muted_style,
    ))

    doc.build(elements)
    return {
        "file_path": str(out),
        "filename": out.name,
        "file_size_bytes": out.stat().st_size,
    }
