"""
SQLAlchemy ORM models for all 13 required tables:
1. users
2. projects
3. project_progress
4. materials
5. material_transactions
6. workers
7. attendance
8. cost_estimations
9. delay_predictions
10. uploaded_documents
11. image_analyses
12. chat_history
13. generated_reports
"""

from datetime import datetime, date
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String(120), nullable=False)
    email = Column(String(160), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(30), nullable=False, default="project_manager")  # admin | project_manager
    phone = Column(String(30), nullable=True)
    department = Column(String(100), nullable=True, default="Civil Engineering")
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    managed_projects = relationship("Project", back_populates="manager")


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    project_code = Column(String(40), unique=True, index=True, nullable=False)
    name = Column(String(180), nullable=False)
    location = Column(String(180), nullable=False)
    building_type = Column(String(80), nullable=False)
    floors = Column(Integer, nullable=False, default=1)
    area_sqft = Column(Float, nullable=False, default=0.0)
    start_date = Column(Date, nullable=False, default=date.today)
    expected_completion_date = Column(Date, nullable=False, default=date.today)
    total_budget = Column(Float, nullable=False, default=0.0)
    spent_budget = Column(Float, nullable=False, default=0.0)
    manager_name = Column(String(120), nullable=False)
    manager_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(30), nullable=False, default="Ongoing")  # Planned | Ongoing | Delayed | Completed | On Hold
    progress_pct = Column(Float, nullable=False, default=0.0)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    manager = relationship("User", back_populates="managed_projects")
    progress_entries = relationship("ProjectProgress", back_populates="project", cascade="all, delete-orphan")
    materials = relationship("Material", back_populates="project")
    workers = relationship("Worker", back_populates="assigned_project")
    cost_estimations = relationship("CostEstimation", back_populates="project")
    delay_predictions = relationship("DelayPrediction", back_populates="project")
    documents = relationship("UploadedDocument", back_populates="project")
    image_analyses = relationship("ImageAnalysis", back_populates="project")
    reports = relationship("GeneratedReport", back_populates="project")


class ProjectProgress(Base):
    __tablename__ = "project_progress"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=False, index=True)
    phase_name = Column(String(140), nullable=False)
    milestone_date = Column(Date, nullable=True)
    planned_progress = Column(Float, nullable=False, default=0.0)
    actual_progress = Column(Float, nullable=False, default=0.0)
    completed_activities = Column(Text, nullable=True)
    pending_activities = Column(Text, nullable=True)
    remarks = Column(Text, nullable=True)
    updated_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    recorded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="progress_entries")


class Material(Base):
    __tablename__ = "materials"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True, index=True)
    name = Column(String(120), nullable=False)
    category = Column(String(80), nullable=False)
    unit = Column(String(40), nullable=False)
    available_quantity = Column(Float, nullable=False, default=0.0)
    used_quantity = Column(Float, nullable=False, default=0.0)
    reorder_level = Column(Float, nullable=False, default=50.0)
    unit_price = Column(Float, nullable=False, default=0.0)
    supplier = Column(String(140), nullable=True)
    last_restocked = Column(Date, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="materials")
    transactions = relationship("MaterialTransaction", back_populates="material", cascade="all, delete-orphan")


class MaterialTransaction(Base):
    __tablename__ = "material_transactions"

    id = Column(Integer, primary_key=True, index=True)
    material_id = Column(Integer, ForeignKey("materials.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    transaction_type = Column(String(20), nullable=False)  # IN | OUT | ADJUSTMENT
    quantity = Column(Float, nullable=False)
    unit_cost = Column(Float, nullable=False, default=0.0)
    total_cost = Column(Float, nullable=False, default=0.0)
    reference_note = Column(String(255), nullable=True)
    performed_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    transaction_date = Column(DateTime, default=datetime.utcnow, nullable=False)

    material = relationship("Material", back_populates="transactions")


class Worker(Base):
    __tablename__ = "workers"

    id = Column(Integer, primary_key=True, index=True)
    worker_code = Column(String(40), unique=True, index=True, nullable=False)
    full_name = Column(String(120), nullable=False)
    category = Column(String(80), nullable=False)  # Mason, Electrician, Plumber, Carpenter, Helper, etc.
    phone = Column(String(30), nullable=True)
    daily_wage = Column(Float, nullable=False, default=0.0)
    availability_status = Column(String(30), nullable=False, default="Available")  # Available | Assigned | On Leave | Inactive
    assigned_project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    skill_level = Column(String(30), nullable=False, default="Skilled")
    joined_date = Column(Date, nullable=True, default=date.today)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    assigned_project = relationship("Project", back_populates="workers")
    attendance_records = relationship("Attendance", back_populates="worker", cascade="all, delete-orphan")


class Attendance(Base):
    __tablename__ = "attendance"
    __table_args__ = (UniqueConstraint("worker_id", "attendance_date", name="uq_worker_date"),)

    id = Column(Integer, primary_key=True, index=True)
    worker_id = Column(Integer, ForeignKey("workers.id", ondelete="CASCADE"), nullable=False, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    attendance_date = Column(Date, nullable=False, default=date.today)
    status = Column(String(20), nullable=False, default="Present")  # Present | Absent | Half-Day | Leave
    hours_worked = Column(Float, nullable=False, default=8.0)
    overtime_hours = Column(Float, nullable=False, default=0.0)
    wage_earned = Column(Float, nullable=False, default=0.0)
    notes = Column(String(255), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    worker = relationship("Worker", back_populates="attendance_records")


class CostEstimation(Base):
    __tablename__ = "cost_estimations"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    building_area_sqft = Column(Float, nullable=False)
    floors = Column(Integer, nullable=False)
    construction_type = Column(String(80), nullable=False)
    cement_qty = Column(Float, nullable=False)
    cement_rate = Column(Float, nullable=False)
    steel_qty = Column(Float, nullable=False)
    steel_rate = Column(Float, nullable=False)
    sand_qty = Column(Float, nullable=False)
    sand_rate = Column(Float, nullable=False)
    cement_cost = Column(Float, nullable=False)
    steel_cost = Column(Float, nullable=False)
    sand_cost = Column(Float, nullable=False)
    labour_cost = Column(Float, nullable=False)
    other_expenses = Column(Float, nullable=False)
    total_estimated_cost = Column(Float, nullable=False)
    breakdown_json = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="cost_estimations")


class DelayPrediction(Base):
    __tablename__ = "delay_predictions"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    created_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    planned_duration_days = Column(Integer, nullable=False)
    current_progress_pct = Column(Float, nullable=False)
    elapsed_days = Column(Integer, nullable=False, default=0)
    labour_availability = Column(String(40), nullable=False)
    material_availability = Column(String(40), nullable=False)
    weather_condition = Column(String(60), nullable=False)
    project_complexity = Column(String(40), nullable=False)
    risk_level = Column(String(20), nullable=False)  # Low | Medium | High
    risk_score = Column(Float, nullable=False)
    estimated_delay_days = Column(Integer, nullable=False, default=0)
    factors_json = Column(JSON, nullable=True)
    recommendations_json = Column(JSON, nullable=True)
    model_mode = Column(String(120), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="delay_predictions")


class UploadedDocument(Base):
    __tablename__ = "uploaded_documents"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    uploaded_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, nullable=False, default=0)
    page_count = Column(Integer, nullable=False, default=0)
    extracted_text = Column(Text, nullable=True)
    chunk_count = Column(Integer, nullable=False, default=0)
    summary = Column(Text, nullable=True)
    key_details_json = Column(JSON, nullable=True)
    embeddings_json = Column(Text, nullable=True)
    analysis_mode = Column(String(120), nullable=False, default="pending")
    uploaded_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="documents")


class ImageAnalysis(Base):
    __tablename__ = "image_analyses"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    uploaded_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    analysis_mode = Column(String(140), nullable=False)
    detected_objects_json = Column(JSON, nullable=True)
    observations_json = Column(JSON, nullable=True)
    safety_concerns_json = Column(JSON, nullable=True)
    activities_json = Column(JSON, nullable=True)
    summary = Column(Text, nullable=True)
    recommendations_json = Column(JSON, nullable=True)
    image_metrics_json = Column(JSON, nullable=True)
    analyzed_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="image_analyses")


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    session_id = Column(String(80), nullable=False, index=True)
    role = Column(String(20), nullable=False)  # user | assistant
    message = Column(Text, nullable=False)
    source_mode = Column(String(100), nullable=False, default="demo")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class GeneratedReport(Base):
    __tablename__ = "generated_reports"

    id = Column(Integer, primary_key=True, index=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="SET NULL"), nullable=True)
    generated_by = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    report_title = Column(String(200), nullable=False)
    report_filename = Column(String(255), nullable=False)
    file_path = Column(String(500), nullable=False)
    file_size_bytes = Column(Integer, nullable=False, default=0)
    includes_sections_json = Column(JSON, nullable=True)
    generated_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    project = relationship("Project", back_populates="reports")
