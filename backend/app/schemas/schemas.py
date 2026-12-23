"""
Pydantic request & response schemas for API validation and documentation.
"""

from datetime import date, datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator


# --- Auth ---
class UserRegisterRequest(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=120)
    email: str = Field(..., min_length=5, max_length=160)
    password: str = Field(..., min_length=6, max_length=128)
    role: str = Field(default="project_manager")
    phone: Optional[str] = None
    department: Optional[str] = "Civil Engineering"

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        val = v.strip().lower()
        if "@" not in val or "." not in val.split("@")[-1]:
            raise ValueError("Please provide a valid email address.")
        return val

    @field_validator("role")
    @classmethod
    def validate_role(cls, v: str) -> str:
        if v not in ("admin", "project_manager"):
            raise ValueError("Role must be 'admin' or 'project_manager'.")
        return v


class UserLoginRequest(BaseModel):
    email: str
    password: str


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    role: str
    phone: Optional[str] = None
    department: Optional[str] = None
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


# --- Projects ---
class ProjectBase(BaseModel):
    project_code: str = Field(..., min_length=2, max_length=40)
    name: str = Field(..., min_length=2, max_length=180)
    location: str = Field(..., min_length=2, max_length=180)
    building_type: str = Field(..., min_length=2, max_length=80)
    floors: int = Field(default=1, ge=1, le=200)
    area_sqft: float = Field(default=0.0, ge=0)
    start_date: date
    expected_completion_date: date
    total_budget: float = Field(..., ge=0)
    spent_budget: float = Field(default=0.0, ge=0)
    manager_name: str = Field(..., min_length=2, max_length=120)
    status: str = Field(default="Ongoing")
    progress_pct: float = Field(default=0.0, ge=0, le=100)
    description: Optional[str] = None


class ProjectCreate(ProjectBase):
    pass


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    location: Optional[str] = None
    building_type: Optional[str] = None
    floors: Optional[int] = Field(default=None, ge=1, le=200)
    area_sqft: Optional[float] = Field(default=None, ge=0)
    start_date: Optional[date] = None
    expected_completion_date: Optional[date] = None
    total_budget: Optional[float] = Field(default=None, ge=0)
    spent_budget: Optional[float] = Field(default=None, ge=0)
    manager_name: Optional[str] = None
    status: Optional[str] = None
    progress_pct: Optional[float] = Field(default=None, ge=0, le=100)
    description: Optional[str] = None


class ProjectResponse(ProjectBase):
    id: int
    manager_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# --- Progress ---
class ProgressCreate(BaseModel):
    project_id: int
    phase_name: str = Field(..., min_length=2, max_length=140)
    milestone_date: Optional[date] = None
    planned_progress: float = Field(..., ge=0, le=100)
    actual_progress: float = Field(..., ge=0, le=100)
    completed_activities: Optional[str] = None
    pending_activities: Optional[str] = None
    remarks: Optional[str] = None


class ProgressResponse(ProgressCreate):
    id: int
    recorded_at: datetime

    class Config:
        from_attributes = True


# --- Materials ---
class MaterialCreate(BaseModel):
    project_id: Optional[int] = None
    name: str = Field(..., min_length=2, max_length=120)
    category: str = Field(..., min_length=2, max_length=80)
    unit: str = Field(..., min_length=1, max_length=40)
    available_quantity: float = Field(..., ge=0)
    used_quantity: float = Field(default=0.0, ge=0)
    reorder_level: float = Field(default=50.0, ge=0)
    unit_price: float = Field(..., ge=0)
    supplier: Optional[str] = None
    last_restocked: Optional[date] = None


class MaterialUpdate(BaseModel):
    project_id: Optional[int] = None
    name: Optional[str] = None
    category: Optional[str] = None
    unit: Optional[str] = None
    available_quantity: Optional[float] = Field(default=None, ge=0)
    used_quantity: Optional[float] = Field(default=None, ge=0)
    reorder_level: Optional[float] = Field(default=None, ge=0)
    unit_price: Optional[float] = Field(default=None, ge=0)
    supplier: Optional[str] = None
    last_restocked: Optional[date] = None
    transaction_note: Optional[str] = None


class MaterialResponse(BaseModel):
    id: int
    project_id: Optional[int] = None
    name: str
    category: str
    unit: str
    available_quantity: float
    used_quantity: float
    reorder_level: float
    unit_price: float
    supplier: Optional[str] = None
    last_restocked: Optional[date] = None
    is_low_stock: bool = False
    inventory_value: float = 0.0
    updated_at: datetime

    class Config:
        from_attributes = True


# --- Workers & Attendance ---
class WorkerCreate(BaseModel):
    worker_code: str = Field(..., min_length=2, max_length=40)
    full_name: str = Field(..., min_length=2, max_length=120)
    category: str = Field(..., min_length=2, max_length=80)
    phone: Optional[str] = None
    daily_wage: float = Field(..., ge=0)
    availability_status: str = Field(default="Available")
    assigned_project_id: Optional[int] = None
    skill_level: str = Field(default="Skilled")
    joined_date: Optional[date] = None


class WorkerResponse(WorkerCreate):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class AttendanceCreate(BaseModel):
    worker_id: int
    project_id: Optional[int] = None
    attendance_date: date
    status: str = Field(default="Present")  # Present | Absent | Half-Day | Leave
    hours_worked: float = Field(default=8.0, ge=0, le=24)
    overtime_hours: float = Field(default=0.0, ge=0, le=12)
    notes: Optional[str] = None


# --- Cost Estimation ---
class CostEstimationRequest(BaseModel):
    project_id: Optional[int] = None
    building_area_sqft: float = Field(..., gt=0)
    floors: int = Field(..., ge=1, le=200)
    construction_type: str = Field(default="Residential")
    cement_qty: float = Field(..., ge=0)
    cement_rate: float = Field(..., ge=0)
    steel_qty: float = Field(..., ge=0)
    steel_rate: float = Field(..., ge=0)
    sand_qty: float = Field(..., ge=0)
    sand_rate: float = Field(..., ge=0)
    labour_cost: float = Field(..., ge=0)
    other_expenses_override: Optional[float] = Field(default=None, ge=0)
    other_expenses_pct: Optional[float] = Field(default=None, ge=0, le=100)


# --- Delay Prediction ---
class DelayPredictionRequest(BaseModel):
    project_id: Optional[int] = None
    planned_duration_days: int = Field(..., gt=0)
    current_progress_pct: float = Field(..., ge=0, le=100)
    elapsed_days: Optional[int] = Field(default=None, ge=0)
    labour_availability: str = Field(default="Medium")
    material_availability: str = Field(default="Medium")
    weather_condition: str = Field(default="Clear")
    project_complexity: str = Field(default="Medium")


# --- Documents ---
class DocumentAnalyzeRequest(BaseModel):
    document_id: int
    question: Optional[str] = ""


# --- Chatbot ---
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[str] = "default-session"
    project_id: Optional[int] = None


# --- Reports ---
class ReportGenerateRequest(BaseModel):
    project_id: Optional[int] = None
    report_title: Optional[str] = None
    include_sections: Optional[List[str]] = None
