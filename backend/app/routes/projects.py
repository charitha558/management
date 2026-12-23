"""Projects CRUD, search/filter, and Construction Progress Monitoring endpoints."""

from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.entities import Project, ProjectProgress, User
from app.schemas.schemas import (
    ProgressCreate,
    ProgressResponse,
    ProjectCreate,
    ProjectResponse,
    ProjectUpdate,
)
from app.utils.security import get_optional_user

router = APIRouter(prefix="/projects", tags=["Projects"])


@router.get("", response_model=List[ProjectResponse])
def list_projects(
    search: Optional[str] = Query(default=None),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    building_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    query = db.query(Project)
    if search:
        term = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Project.name.ilike(term),
                Project.project_code.ilike(term),
                Project.location.ilike(term),
                Project.manager_name.ilike(term),
            )
        )
    if status_filter and status_filter != "All":
        query = query.filter(Project.status == status_filter)
    if building_type and building_type != "All":
        query = query.filter(Project.building_type == building_type)

    return query.order_by(Project.updated_at.desc()).all()


@router.get("/{project_id}", response_model=ProjectResponse)
def get_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    return project


@router.post("", response_model=ProjectResponse, status_code=status.HTTP_201_CREATED)
def create_project(
    payload: ProjectCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    existing = db.query(Project).filter(Project.project_code == payload.project_code.strip()).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Project ID '{payload.project_code}' already exists.",
        )
    if payload.expected_completion_date < payload.start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expected completion date cannot be earlier than start date.",
        )
    project = Project(**payload.model_dump(), manager_id=current_user.id if current_user else None)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


@router.put("/{project_id}", response_model=ProjectResponse)
def update_project(
    project_id: int,
    payload: ProjectUpdate,
    db: Session = Depends(get_db),
):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    updates = payload.model_dump(exclude_unset=True)
    for key, val in updates.items():
        setattr(project, key, val)
    if project.expected_completion_date < project.start_date:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Expected completion date cannot be earlier than start date.",
        )
    db.commit()
    db.refresh(project)
    return project


@router.delete("/{project_id}", status_code=status.HTTP_200_OK)
def delete_project(project_id: int, db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")
    name = project.name
    db.delete(project)
    db.commit()
    return {"message": f"Project '{name}' deleted successfully.", "id": project_id}


# --- Progress Monitoring ---
@router.get("/{project_id}/progress", response_model=List[ProgressResponse])
def list_project_progress(project_id: int, db: Session = Depends(get_db)):
    return (
        db.query(ProjectProgress)
        .filter(ProjectProgress.project_id == project_id)
        .order_by(ProjectProgress.milestone_date.asc(), ProjectProgress.recorded_at.asc())
        .all()
    )


@router.get("/progress/all", response_model=List[ProgressResponse])
def list_all_progress(db: Session = Depends(get_db)):
    return db.query(ProjectProgress).order_by(ProjectProgress.recorded_at.desc()).all()


@router.post("/progress", response_model=ProgressResponse, status_code=status.HTTP_201_CREATED)
def add_progress_entry(
    payload: ProgressCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    project = db.query(Project).filter(Project.id == payload.project_id).first()
    if not project:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Project not found.")

    entry = ProjectProgress(
        **payload.model_dump(),
        updated_by=current_user.id if current_user else None,
    )
    db.add(entry)
    db.flush()

    # Recompute overall project progress from logged phase entries
    entries = db.query(ProjectProgress).filter(ProjectProgress.project_id == project.id).all()
    if entries:
        avg_progress = sum(e.actual_progress for e in entries) / len(entries)
        project.progress_pct = round(avg_progress, 1)
        if project.progress_pct >= 100:
            project.status = "Completed"
    db.commit()
    db.refresh(entry)
    return entry
