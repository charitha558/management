"""Dashboard analytics & summary routes (clearly separates demo headline stats vs live DB counts)."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.config import settings
from app.database import ACTIVE_DB_ENGINE, get_db
from app.models.entities import (
    DelayPrediction,
    ImageAnalysis,
    Material,
    Project,
    UploadedDocument,
    Worker,
)

router = APIRouter(prefix="/dashboard", tags=["Dashboard"])


@router.get("/summary")
def get_dashboard_summary(db: Session = Depends(get_db)):
    projects = db.query(Project).order_by(Project.updated_at.desc()).all()
    materials = db.query(Material).all()
    workers = db.query(Worker).all()
    docs = db.query(UploadedDocument).order_by(UploadedDocument.uploaded_at.desc()).limit(5).all()
    imgs = db.query(ImageAnalysis).order_by(ImageAnalysis.analyzed_at.desc()).limit(5).all()
    delays = db.query(DelayPrediction).order_by(DelayPrediction.created_at.desc()).limit(5).all()

    low_stock = [m for m in materials if m.available_quantity <= m.reorder_level]

    live_total_budget = sum(p.total_budget for p in projects)
    live_spent_budget = sum(p.spent_budget for p in projects)
    live_utilization = round((live_spent_budget / live_total_budget * 100), 1) if live_total_budget else 0.0

    # Requested B.Tech academic demo headline statistics (explicitly labeled as demo data)
    demo_kpis = {
        "is_demo_data": True,
        "label": "Demo Sample Statistics",
        "total_projects": 24,
        "ongoing_projects": 12,
        "completed_projects": 8,
        "delayed_projects": 4,
        "total_budget_inr": 55000000,
        "total_budget_label": "₹5.5 Crore",
        "budget_utilization_pct": 68,
    }

    live_kpis = {
        "total_projects": len(projects),
        "ongoing_projects": sum(1 for p in projects if p.status == "Ongoing"),
        "completed_projects": sum(1 for p in projects if p.status == "Completed"),
        "delayed_projects": sum(1 for p in projects if p.status == "Delayed"),
        "planned_projects": sum(1 for p in projects if p.status == "Planned"),
        "total_budget_inr": round(live_total_budget, 2),
        "spent_budget_inr": round(live_spent_budget, 2),
        "budget_utilization_pct": live_utilization,
        "low_stock_count": len(low_stock),
        "total_workers": len(workers),
        "active_workers": sum(1 for w in workers if w.availability_status in ("Available", "Assigned")),
    }

    # Chart data: project progress comparison
    progress_chart = [
        {
            "name": p.name[:22] + ("…" if len(p.name) > 22 else ""),
            "code": p.project_code,
            "progress": round(p.progress_pct, 1),
            "planned": min(100, round(p.progress_pct + (18 if p.status == "Delayed" else 4), 1)),
            "status": p.status,
        }
        for p in projects[:6]
    ]

    # Chart data: budget analytics (INR Lakhs)
    budget_chart = [
        {
            "name": p.name[:16] + ("…" if len(p.name) > 16 else ""),
            "budgetLakhs": round(p.total_budget / 100000, 1),
            "spentLakhs": round(p.spent_budget / 100000, 1),
        }
        for p in projects[:6]
    ]

    # Status distribution matching the requested demo overview
    demo_status_distribution = [
        {"name": "Ongoing", "value": 12, "color": "#2563EB"},
        {"name": "Completed", "value": 8, "color": "#10B981"},
        {"name": "Delayed", "value": 4, "color": "#EF4444"},
    ]

    # Recent activities feed
    activities = []
    for p in projects[:3]:
        activities.append({
            "type": "project",
            "title": f"{p.name} updated ({p.progress_pct:.0f}%)",
            "subtitle": f"{p.project_code} · {p.status} · {p.manager_name}",
            "time": p.updated_at.isoformat(),
        })
    for d in docs[:2]:
        activities.append({
            "type": "document",
            "title": f"Document processed: {d.original_filename}",
            "subtitle": f"{d.page_count} pages · {d.chunk_count} searchable chunks",
            "time": d.uploaded_at.isoformat(),
        })
    for im in imgs[:2]:
        activities.append({
            "type": "image",
            "title": f"Site image analyzed: {im.original_filename}",
            "subtitle": im.analysis_mode,
            "time": im.analyzed_at.isoformat(),
        })
    for dl in delays[:2]:
        activities.append({
            "type": "delay",
            "title": f"Delay risk check: {dl.risk_level} ({dl.risk_score}/100)",
            "subtitle": "Demo risk assessment logged",
            "time": dl.created_at.isoformat(),
        })
    activities.sort(key=lambda x: x["time"], reverse=True)

    # Notifications
    notifications = []
    for m in low_stock:
        notifications.append({
            "severity": "warning",
            "title": f"Low Stock: {m.name}",
            "message": f"Only {m.available_quantity:g} {m.unit} left (reorder level: {m.reorder_level:g}).",
        })
    for p in projects:
        if p.status == "Delayed":
            notifications.append({
                "severity": "danger",
                "title": f"Delayed Project: {p.name}",
                "message": f"Currently at {p.progress_pct:.0f}% progress. Review delay mitigation actions.",
            })
    if not settings.gemini_configured:
        notifications.append({
            "severity": "info",
            "title": "Gemini API Not Configured",
            "message": "AI Assistant, Image Vision, and Document Summarization are running in transparent Demo Mode.",
        })

    return {
        "demo_kpis": demo_kpis,
        "live_kpis": live_kpis,
        "progress_chart": progress_chart,
        "budget_chart": budget_chart,
        "status_distribution": demo_status_distribution,
        "recent_projects": [
            {
                "id": p.id,
                "project_code": p.project_code,
                "name": p.name,
                "location": p.location,
                "building_type": p.building_type,
                "floors": p.floors,
                "total_budget": p.total_budget,
                "spent_budget": p.spent_budget,
                "manager_name": p.manager_name,
                "status": p.status,
                "progress_pct": p.progress_pct,
                "expected_completion_date": str(p.expected_completion_date),
            }
            for p in projects[:6]
        ],
        "recent_activities": activities[:8],
        "notifications": notifications[:8],
        "system_status": {
            "database_engine": ACTIVE_DB_ENGINE,
            "gemini_configured": settings.gemini_configured,
            "gemini_model": settings.GEMINI_MODEL if settings.gemini_configured else None,
        },
    }
