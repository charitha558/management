"""Labour / Worker management and attendance tracking routes."""

from datetime import date, timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import Attendance, Worker
from app.schemas.schemas import AttendanceCreate, WorkerCreate, WorkerResponse

router = APIRouter(prefix="/workers", tags=["Labour Management"])


@router.get("", response_model=List[WorkerResponse])
def list_workers(
    category: Optional[str] = Query(default=None),
    availability: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    q = db.query(Worker)
    if category and category != "All":
        q = q.filter(Worker.category == category)
    if availability and availability != "All":
        q = q.filter(Worker.availability_status == availability)
    return q.order_by(Worker.worker_code.asc()).all()


@router.post("", response_model=WorkerResponse, status_code=status.HTTP_201_CREATED)
def create_worker(payload: WorkerCreate, db: Session = Depends(get_db)):
    existing = db.query(Worker).filter(Worker.worker_code == payload.worker_code.strip()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Worker code '{payload.worker_code}' already exists.",
        )
    worker = Worker(
        **payload.model_dump(exclude={"joined_date"}),
        joined_date=payload.joined_date or date.today(),
    )
    db.add(worker)
    db.commit()
    db.refresh(worker)
    return worker


@router.delete("/{worker_id}")
def delete_worker(worker_id: int, db: Session = Depends(get_db)):
    worker = db.query(Worker).filter(Worker.id == worker_id).first()
    if not worker:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Worker not found.")
    db.delete(worker)
    db.commit()
    return {"message": f"Worker '{worker.full_name}' removed.", "id": worker_id}


@router.post("/attendance", status_code=status.HTTP_201_CREATED)
def mark_attendance(payload: AttendanceCreate, db: Session = Depends(get_db)):
    worker = db.query(Worker).filter(Worker.id == payload.worker_id).first()
    if not worker:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Worker not found.")

    multiplier = {"Present": 1.0, "Half-Day": 0.5, "Absent": 0.0, "Leave": 0.0}.get(payload.status, 1.0)
    overtime_pay = (worker.daily_wage / 8.0) * 1.25 * payload.overtime_hours
    wage_earned = round(worker.daily_wage * multiplier + overtime_pay, 2)

    existing = (
        db.query(Attendance)
        .filter(Attendance.worker_id == payload.worker_id, Attendance.attendance_date == payload.attendance_date)
        .first()
    )
    if existing:
        existing.status = payload.status
        existing.hours_worked = payload.hours_worked
        existing.overtime_hours = payload.overtime_hours
        existing.wage_earned = wage_earned
        existing.notes = payload.notes
        record = existing
    else:
        record = Attendance(
            worker_id=payload.worker_id,
            project_id=payload.project_id or worker.assigned_project_id,
            attendance_date=payload.attendance_date,
            status=payload.status,
            hours_worked=payload.hours_worked,
            overtime_hours=payload.overtime_hours,
            wage_earned=wage_earned,
            notes=payload.notes,
        )
        db.add(record)

    db.commit()
    db.refresh(record)
    return {
        "id": record.id,
        "worker_id": record.worker_id,
        "worker_name": worker.full_name,
        "attendance_date": str(record.attendance_date),
        "status": record.status,
        "hours_worked": record.hours_worked,
        "overtime_hours": record.overtime_hours,
        "wage_earned": record.wage_earned,
    }


@router.get("/stats/overview")
def get_labour_stats(db: Session = Depends(get_db)):
    workers = db.query(Worker).all()
    today = date.today()
    week_ago = today - timedelta(days=6)
    records = db.query(Attendance).filter(Attendance.attendance_date >= week_ago).all()

    by_category = {}
    for w in workers:
        by_category[w.category] = by_category.get(w.category, 0) + 1

    daily_trend = {}
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        daily_trend[str(d)] = {"date": d.strftime("%d %b"), "Present": 0, "HalfDay": 0, "Absent": 0}

    total_payroll_7d = 0.0
    for r in records:
        key = str(r.attendance_date)
        total_payroll_7d += r.wage_earned
        if key in daily_trend:
            if r.status == "Present":
                daily_trend[key]["Present"] += 1
            elif r.status == "Half-Day":
                daily_trend[key]["HalfDay"] += 1
            else:
                daily_trend[key]["Absent"] += 1

    return {
        "total_workers": len(workers),
        "available": sum(1 for w in workers if w.availability_status == "Available"),
        "assigned": sum(1 for w in workers if w.availability_status == "Assigned"),
        "on_leave": sum(1 for w in workers if w.availability_status == "On Leave"),
        "payroll_last_7_days": round(total_payroll_7d, 2),
        "category_distribution": [{"name": k, "count": v} for k, v in by_category.items()],
        "attendance_trend": list(daily_trend.values()),
    }
