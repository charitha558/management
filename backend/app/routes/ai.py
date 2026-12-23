"""
AI Intelligence Routes:
- POST /api/ai/analyze-image      (OpenCV + optional YOLO + optional Gemini Vision)
- POST /api/ai/cost-estimation    (Deterministic calculation strictly from inputs)
- POST /api/ai/delay-prediction   (Transparent rule-based demo + Scikit-learn normalization)
- POST /api/ai/chat               (Construction AI Assistant: Gemini or Demo fallback)
"""

import shutil
import uuid
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from ai_engine.chatbot.assistant import generate_assistant_response
from ai_engine.cost_estimation.estimator import estimate_construction_cost
from ai_engine.delay_prediction.predictor import predict_delay_risk
from ai_engine.image_analysis.analyzer import analyze_construction_image
from app.config import IMAGES_DIR, settings
from app.database import get_db
from app.models.entities import (
    ChatHistory,
    CostEstimation,
    DelayPrediction,
    ImageAnalysis,
    Material,
    Project,
    UploadedDocument,
    User,
    Worker,
)
from app.schemas.schemas import ChatRequest, CostEstimationRequest, DelayPredictionRequest
from app.utils.security import get_optional_user

router = APIRouter(prefix="/ai", tags=["AI Intelligence"])

ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


@router.post("/analyze-image")
async def analyze_image(
    file: UploadFile = File(...),
    project_id: Optional[int] = Form(default=None),
    notes: str = Form(default=""),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    ext = Path(file.filename or "image.jpg").suffix.lower()
    if ext not in ALLOWED_IMAGE_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported image format '{ext}'. Allowed: JPG, JPEG, PNG, WEBP, BMP.",
        )

    stored_name = f"{uuid.uuid4().hex}{ext}"
    dest = IMAGES_DIR / stored_name
    with dest.open("wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    try:
        result = analyze_construction_image(
            image_path=str(dest),
            api_key=settings.GEMINI_API_KEY,
            gemini_model=settings.GEMINI_MODEL,
            yolo_model_path=settings.YOLO_MODEL_PATH,
            user_notes=notes,
        )
    except Exception as exc:
        if dest.exists():
            dest.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Image analysis failed: {exc}")

    record = ImageAnalysis(
        project_id=project_id,
        uploaded_by=current_user.id if current_user else None,
        original_filename=file.filename or stored_name,
        stored_filename=stored_name,
        file_path=str(dest),
        analysis_mode=result["analysis_mode"],
        detected_objects_json=result["detected_objects"],
        observations_json=result["observations"],
        safety_concerns_json=result["safety_concerns"],
        activities_json=result["activities"],
        summary=result["summary"],
        recommendations_json=result["recommendations"],
        image_metrics_json=result["image_metrics"],
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "image_url": f"/uploads/images/{stored_name}",
        "filename": record.original_filename,
        "analyzed_at": record.analyzed_at.isoformat(),
        **result,
    }


@router.get("/image-analyses")
def list_image_analyses(db: Session = Depends(get_db)):
    items = db.query(ImageAnalysis).order_by(ImageAnalysis.analyzed_at.desc()).limit(15).all()
    return [
        {
            "id": i.id,
            "filename": i.original_filename,
            "image_url": f"/uploads/images/{i.stored_filename}",
            "analysis_mode": i.analysis_mode,
            "detected_objects": i.detected_objects_json or [],
            "observations": i.observations_json or [],
            "safety_concerns": i.safety_concerns_json or [],
            "activities": i.activities_json or [],
            "summary": i.summary,
            "recommendations": i.recommendations_json or [],
            "image_metrics": i.image_metrics_json or {},
            "analyzed_at": i.analyzed_at.isoformat(),
        }
        for i in items
    ]


@router.post("/cost-estimation")
def create_cost_estimation(
    payload: CostEstimationRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    result = estimate_construction_cost(
        building_area_sqft=payload.building_area_sqft,
        floors=payload.floors,
        construction_type=payload.construction_type,
        cement_qty=payload.cement_qty,
        cement_rate=payload.cement_rate,
        steel_qty=payload.steel_qty,
        steel_rate=payload.steel_rate,
        sand_qty=payload.sand_qty,
        sand_rate=payload.sand_rate,
        labour_cost=payload.labour_cost,
        other_expenses_override=payload.other_expenses_override,
        other_expenses_pct=payload.other_expenses_pct,
    )

    rec = CostEstimation(
        project_id=payload.project_id,
        created_by=current_user.id if current_user else None,
        building_area_sqft=payload.building_area_sqft,
        floors=payload.floors,
        construction_type=payload.construction_type,
        cement_qty=payload.cement_qty,
        cement_rate=payload.cement_rate,
        steel_qty=payload.steel_qty,
        steel_rate=payload.steel_rate,
        sand_qty=payload.sand_qty,
        sand_rate=payload.sand_rate,
        cement_cost=result["cement_cost"],
        steel_cost=result["steel_cost"],
        sand_cost=result["sand_cost"],
        labour_cost=result["labour_cost"],
        other_expenses=result["other_expenses"],
        total_estimated_cost=result["total_estimated_cost"],
        breakdown_json=result,
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    return {"id": rec.id, "created_at": rec.created_at.isoformat(), **result}


@router.get("/cost-estimations")
def list_cost_estimations(db: Session = Depends(get_db)):
    items = db.query(CostEstimation).order_by(CostEstimation.created_at.desc()).limit(15).all()
    return [
        {
            "id": e.id,
            "project_id": e.project_id,
            "building_area_sqft": e.building_area_sqft,
            "floors": e.floors,
            "construction_type": e.construction_type,
            "total_estimated_cost": e.total_estimated_cost,
            "cement_cost": e.cement_cost,
            "steel_cost": e.steel_cost,
            "sand_cost": e.sand_cost,
            "labour_cost": e.labour_cost,
            "other_expenses": e.other_expenses,
            "created_at": e.created_at.isoformat(),
        }
        for e in items
    ]


@router.post("/delay-prediction")
def run_delay_prediction(
    payload: DelayPredictionRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    result = predict_delay_risk(
        planned_duration_days=payload.planned_duration_days,
        current_progress_pct=payload.current_progress_pct,
        elapsed_days=payload.elapsed_days,
        labour_availability=payload.labour_availability,
        material_availability=payload.material_availability,
        weather_condition=payload.weather_condition,
        project_complexity=payload.project_complexity,
    )

    rec = DelayPrediction(
        project_id=payload.project_id,
        created_by=current_user.id if current_user else None,
        planned_duration_days=payload.planned_duration_days,
        current_progress_pct=payload.current_progress_pct,
        elapsed_days=payload.elapsed_days or 0,
        labour_availability=payload.labour_availability,
        material_availability=payload.material_availability,
        weather_condition=payload.weather_condition,
        project_complexity=payload.project_complexity,
        risk_level=result["risk_level"],
        risk_score=result["risk_score"],
        estimated_delay_days=result["estimated_delay_days"],
        factors_json=result["potential_delay_factors"],
        recommendations_json=result["suggested_corrective_actions"],
        model_mode=result["model_mode"],
    )
    db.add(rec)
    db.commit()
    db.refresh(rec)

    return {"id": rec.id, "created_at": rec.created_at.isoformat(), **result}


@router.get("/delay-predictions")
def list_delay_predictions(db: Session = Depends(get_db)):
    items = db.query(DelayPrediction).order_by(DelayPrediction.created_at.desc()).limit(15).all()
    return [
        {
            "id": d.id,
            "project_id": d.project_id,
            "planned_duration_days": d.planned_duration_days,
            "current_progress_pct": d.current_progress_pct,
            "labour_availability": d.labour_availability,
            "material_availability": d.material_availability,
            "weather_condition": d.weather_condition,
            "project_complexity": d.project_complexity,
            "risk_level": d.risk_level,
            "risk_score": d.risk_score,
            "estimated_delay_days": d.estimated_delay_days,
            "potential_delay_factors": d.factors_json or [],
            "suggested_corrective_actions": d.recommendations_json or [],
            "model_mode": d.model_mode,
            "created_at": d.created_at.isoformat(),
        }
        for d in items
    ]


@router.post("/chat")
def chat_with_assistant(
    payload: ChatRequest,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_user),
):
    projects = db.query(Project).order_by(Project.updated_at.desc()).all()
    materials = db.query(Material).all()
    workers = db.query(Worker).all()
    docs = db.query(UploadedDocument).order_by(UploadedDocument.uploaded_at.desc()).limit(3).all()

    context = {
        "projects": [
            {
                "project_code": p.project_code,
                "name": p.name,
                "status": p.status,
                "progress_pct": p.progress_pct,
                "total_budget": p.total_budget,
                "spent_budget": p.spent_budget,
                "area_sqft": p.area_sqft,
                "floors": p.floors,
            }
            for p in projects
        ],
        "low_stock_materials": [
            {
                "name": m.name,
                "category": m.category,
                "available_quantity": m.available_quantity,
                "unit": m.unit,
                "reorder_level": m.reorder_level,
            }
            for m in materials if m.available_quantity <= m.reorder_level
        ],
        "worker_stats": {
            "total": len(workers),
            "available": sum(1 for w in workers if w.availability_status == "Available"),
            "assigned": sum(1 for w in workers if w.availability_status == "Assigned"),
        },
        "recent_documents": [
            {"filename": d.original_filename, "summary": d.summary or ""}
            for d in docs
        ],
    }

    result = generate_assistant_response(
        question=payload.message,
        context=context,
        api_key=settings.GEMINI_API_KEY,
        gemini_model=settings.GEMINI_MODEL,
    )

    session_id = payload.session_id or "default-session"
    db.add(ChatHistory(
        user_id=current_user.id if current_user else None,
        project_id=payload.project_id,
        session_id=session_id,
        role="user",
        message=payload.message,
        source_mode="user",
    ))
    db.add(ChatHistory(
        user_id=current_user.id if current_user else None,
        project_id=payload.project_id,
        session_id=session_id,
        role="assistant",
        message=result["reply"],
        source_mode=result["source_mode"],
    ))
    db.commit()

    return {
        "session_id": session_id,
        **result,
    }


@router.get("/chat/history")
def get_chat_history(session_id: str = "default-session", db: Session = Depends(get_db)):
    rows = (
        db.query(ChatHistory)
        .filter(ChatHistory.session_id == session_id)
        .order_by(ChatHistory.created_at.asc())
        .limit(60)
        .all()
    )
    return [
        {
            "id": r.id,
            "role": r.role,
            "message": r.message,
            "source_mode": r.source_mode,
            "created_at": r.created_at.isoformat(),
        }
        for r in rows
    ]
