"""PDF Report Generation & Download endpoints using ReportLab."""

from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from app.config import REPORTS_DIR
from app.database import get_db
from app.models.entities import (
    CostEstimation,
    DelayPrediction,
    GeneratedReport,
    Material,
    Project,
    ProjectProgress,
    User,
    Worker,
)
from app.schemas.schemas import ReportGenerateRequest
from app.services.report_generator import generate_project_pdf_report
from app.utils.security import get_optional_user

router = APIRouter(prefix="/reports", tags=["Reports"])


@router.get("")
def list_reports(db: Session = Depends(get_db)):
    rows = db.query(GeneratedReport).order_by(GeneratedReport.generated_at.desc()).limit(20).all()
    return [
        {
            "id": r.id,
            "project_id": r.project_id,
            "report_title": r.report_title,
            "report_filename": r.report_filename,
            "file_size_bytes": r.file_size_bytes,
            "download_url": f"/api/reports/{r.id}/download",
            "generated_at": r.generated_at.isoformat(),
        }
        for r in rows
    ]


@router.post("/generate", status_code=status.HTTP_201_CREATED)
def generate_report(
    payload: ReportGenerateRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    project_obj = None
    project_dict = None
    if payload.project_id:
        project_obj = db.query(Project).filter(Project.id == payload.project_id).first()
        if not project_obj:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Selected project not found.")
        project_dict = {
            "project_code": project_obj.project_code,
            "name": project_obj.name,
            "location": project_obj.location,
            "building_type": project_obj.building_type,
            "floors": project_obj.floors,
            "area_sqft": project_obj.area_sqft,
            "start_date": str(project_obj.start_date),
            "expected_completion_date": str(project_obj.expected_completion_date),
            "total_budget": project_obj.total_budget,
            "spent_budget": project_obj.spent_budget,
            "manager_name": project_obj.manager_name,
            "status": project_obj.status,
            "progress_pct": project_obj.progress_pct,
        }

    # Gather related records
    pq = db.query(ProjectProgress)
    mq = db.query(Material)
    wq = db.query(Worker)
    dq = db.query(DelayPrediction)
    cq = db.query(CostEstimation)

    if project_obj:
        pq = pq.filter(ProjectProgress.project_id == project_obj.id)
        mq = mq.filter((Material.project_id == project_obj.id) | (Material.project_id.is_(None)))
        wq = wq.filter((Worker.assigned_project_id == project_obj.id) | (Worker.assigned_project_id.is_(None)))
        dq = dq.filter(DelayPrediction.project_id == project_obj.id)
        cq = cq.filter(CostEstimation.project_id == project_obj.id)

    progress_rows = [
        {
            "phase_name": e.phase_name,
            "planned_progress": e.planned_progress,
            "actual_progress": e.actual_progress,
            "remarks": e.remarks,
        }
        for e in pq.order_by(ProjectProgress.recorded_at.desc()).limit(10).all()
    ]
    materials_rows = [
        {
            "name": m.name,
            "category": m.category,
            "available_quantity": m.available_quantity,
            "reorder_level": m.reorder_level,
            "unit": m.unit,
            "unit_price": m.unit_price,
        }
        for m in mq.all()
    ]
    workers_rows = [
        {
            "worker_code": w.worker_code,
            "full_name": w.full_name,
            "category": w.category,
            "skill_level": w.skill_level,
            "daily_wage": w.daily_wage,
            "availability_status": w.availability_status,
        }
        for w in wq.all()
    ]

    latest_delay_obj = dq.order_by(DelayPrediction.created_at.desc()).first()
    latest_delay = None
    if latest_delay_obj:
        latest_delay = {
            "risk_level": latest_delay_obj.risk_level,
            "risk_score": latest_delay_obj.risk_score,
            "estimated_delay_days": latest_delay_obj.estimated_delay_days,
            "model_mode": latest_delay_obj.model_mode,
            "factors_json": latest_delay_obj.factors_json or [],
            "recommendations_json": latest_delay_obj.recommendations_json or [],
        }

    latest_cost_obj = cq.order_by(CostEstimation.created_at.desc()).first()
    latest_cost = None
    if latest_cost_obj:
        latest_cost = {
            "cement_cost": latest_cost_obj.cement_cost,
            "steel_cost": latest_cost_obj.steel_cost,
            "sand_cost": latest_cost_obj.sand_cost,
            "labour_cost": latest_cost_obj.labour_cost,
            "other_expenses": latest_cost_obj.other_expenses,
            "total_estimated_cost": latest_cost_obj.total_estimated_cost,
        }

    recommendations = []
    for m in materials_rows:
        if m["available_quantity"] <= m["reorder_level"]:
            recommendations.append(
                f"Replenish {m['name']} immediately ({m['available_quantity']:g} {m['unit']} remaining vs reorder {m['reorder_level']:g})."
            )
    if latest_delay:
        recommendations.extend(latest_delay.get("recommendations_json", [])[:4])
    if not recommendations:
        recommendations.append("Maintain current schedule reviews and weekly site safety inspections.")

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    safe_code = project_obj.project_code if project_obj else "PORTFOLIO"
    filename = f"Construction_Report_{safe_code}_{stamp}.pdf"
    title = payload.report_title or (
        f"Project Intelligence Report — {project_obj.name}" if project_obj else "Construction Portfolio Intelligence Report"
    )

    try:
        file_meta = generate_project_pdf_report(
            output_path=str(REPORTS_DIR / filename),
            report_title=title,
            project=project_dict,
            progress_entries=progress_rows,
            materials=materials_rows,
            workers=workers_rows,
            latest_delay=latest_delay,
            latest_cost=latest_cost,
            recommendations=recommendations,
            generated_by=current_user.full_name if current_user else "Construction AI System",
        )
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {exc}")

    rec = GeneratedReport(
        project_id=project_obj.id if project_obj else None,
        generated_by=current_user.id if current_user else None,
        report_title=title,
        report_filename=file_meta["filename"],
        file_path=file_meta["file_path"],
        file_size_bytes=file_meta["file_size_bytes"],
        includes_sections_json=payload.include_sections or [
            "project_details", "budget_analysis", "progress", "materials", "labour", "delay_prediction", "recommendations"
        ],
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    return {
        "id": rec.id,
        "report_title": rec.report_title,
        "report_filename": rec.report_filename,
        "file_size_bytes": rec.file_size_bytes,
        "download_url": f"/api/reports/{rec.id}/download",
        "generated_at": rec.generated_at.isoformat(),
    }


@router.get("/{report_id}/download")
def download_report(report_id: int, db: Session = Depends(get_db)):
    rec = db.query(GeneratedReport).filter(GeneratedReport.id == report_id).first()
    if not rec:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report not found.")
    path = Path(rec.file_path)
    if not path.exists():
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Report PDF file not found on disk.")
    return FileResponse(
        path=str(path),
        media_type="application/pdf",
        filename=rec.report_filename,
    )
