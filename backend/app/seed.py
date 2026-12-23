"""
Seed realistic demo data for the B.Tech academic demonstration.
All sample records are idempotent (inserted only when tables are empty).
"""

from datetime import date, datetime, timedelta
from sqlalchemy.orm import Session

from app.models.entities import (
    Attendance,
    CostEstimation,
    DelayPrediction,
    Material,
    MaterialTransaction,
    Project,
    ProjectProgress,
    User,
    Worker,
)
from app.utils.security import hash_password


def seed_database(db: Session):
    """Populate initial demo data if database is empty."""
    # 1. Users (Admin + Project Manager)
    if db.query(User).count() == 0:
        admin = User(
            full_name="Arjun Mehta",
            email="admin@constructai.demo",
            password_hash=hash_password("Admin@123"),
            role="admin",
            phone="+91 98765 43210",
            department="Executive Management",
        )
        pm1 = User(
            full_name="Priya Sharma",
            email="manager@constructai.demo",
            password_hash=hash_password("Manager@123"),
            role="project_manager",
            phone="+91 98450 11223",
            department="Structural Operations",
        )
        pm2 = User(
            full_name="Karthik Reddy",
            email="karthik@constructai.demo",
            password_hash=hash_password("Manager@123"),
            role="project_manager",
            phone="+91 99001 44556",
            department="Commercial Projects",
        )
        db.add_all([admin, pm1, pm2])
        db.commit()
    else:
        pm1 = db.query(User).filter(User.role == "project_manager").first()
        pm2 = db.query(User).filter(User.email == "karthik@constructai.demo").first() or pm1

    admin = db.query(User).filter(User.role == "admin").first()

    # 2. Projects
    if db.query(Project).count() == 0:
        today = date.today()
        projects = [
            Project(
                project_code="CAI-2026-001",
                name="Skyline Tech Park Block A",
                location="HITEC City, Hyderabad",
                building_type="Commercial",
                floors=12,
                area_sqft=68000,
                start_date=today - timedelta(days=180),
                expected_completion_date=today + timedelta(days=140),
                total_budget=18500000,
                spent_budget=13100000,
                manager_name="Priya Sharma",
                manager_id=pm1.id if pm1 else None,
                status="Ongoing",
                progress_pct=72.0,
                description="12-floor Grade-A commercial office tower with basement parking and smart HVAC.",
            ),
            Project(
                project_code="CAI-2026-002",
                name="Greenview Residency Tower B",
                location="Whitefield, Bengaluru",
                building_type="Residential",
                floors=9,
                area_sqft=42000,
                start_date=today - timedelta(days=140),
                expected_completion_date=today + timedelta(days=95),
                total_budget=12000000,
                spent_budget=8400000,
                manager_name="Karthik Reddy",
                manager_id=pm2.id if pm2 else None,
                status="Ongoing",
                progress_pct=64.0,
                description="Modern residential apartment complex featuring rainwater harvesting and solar roof.",
            ),
            Project(
                project_code="CAI-2026-003",
                name="Metro Junction Civic Flyover",
                location="Madhapur, Hyderabad",
                building_type="Infrastructure",
                floors=2,
                area_sqft=31500,
                start_date=today - timedelta(days=260),
                expected_completion_date=today + timedelta(days=45),
                total_budget=9500000,
                spent_budget=7800000,
                manager_name="Priya Sharma",
                manager_id=pm1.id if pm1 else None,
                status="Delayed",
                progress_pct=58.0,
                description="Two-lane reinforced concrete grade separator easing arterial junction congestion.",
            ),
            Project(
                project_code="CAI-2026-004",
                name="Apollo Diagnostics Campus",
                location="Gachibowli, Hyderabad",
                building_type="Institutional",
                floors=5,
                area_sqft=26000,
                start_date=today - timedelta(days=340),
                expected_completion_date=today - timedelta(days=20),
                total_budget=8200000,
                spent_budget=7950000,
                manager_name="Karthik Reddy",
                manager_id=pm2.id if pm2 else None,
                status="Completed",
                progress_pct=100.0,
                description="Five-storey diagnostic medical facility completed ahead of audit sign-off.",
            ),
            Project(
                project_code="CAI-2026-005",
                name="Nova Logistics Smart Warehouse",
                location="Sri City, Andhra Pradesh",
                building_type="Industrial",
                floors=2,
                area_sqft=55000,
                start_date=today - timedelta(days=90),
                expected_completion_date=today + timedelta(days=190),
                total_budget=6800000,
                spent_budget=2100000,
                manager_name="Priya Sharma",
                manager_id=pm1.id if pm1 else None,
                status="Ongoing",
                progress_pct=34.0,
                description="Pre-engineered steel warehouse with automated dock bays and fire suppression.",
            ),
            Project(
                project_code="CAI-2026-006",
                name="Riverside Community Auditorium",
                location="Vijayawada, Andhra Pradesh",
                building_type="Institutional",
                floors=3,
                area_sqft=19000,
                start_date=today - timedelta(days=200),
                expected_completion_date=today + timedelta(days=30),
                total_budget=5400000,
                spent_budget=3900000,
                manager_name="Karthik Reddy",
                manager_id=pm2.id if pm2 else None,
                status="Delayed",
                progress_pct=49.0,
                description="Acoustic auditorium and seminar halls impacted by steel supply lead-times.",
            ),
        ]
        db.add_all(projects)
        db.commit()

    all_projects = db.query(Project).order_by(Project.id).all()
    p1, p2, p3 = all_projects[0], all_projects[1], all_projects[2]

    # 3. Project Progress Milestones
    if db.query(ProjectProgress).count() == 0:
        today = date.today()
        entries = [
            ProjectProgress(
                project_id=p1.id, phase_name="Site Excavation & Soil Testing", milestone_date=today - timedelta(days=160),
                planned_progress=100, actual_progress=100, completed_activities="Soil bore test, site grading, trenching",
                pending_activities="None", remarks="Completed 2 days ahead of baseline.", updated_by=admin.id if admin else None
            ),
            ProjectProgress(
                project_id=p1.id, phase_name="Foundation & Basement RCC", milestone_date=today - timedelta(days=110),
                planned_progress=100, actual_progress=100, completed_activities="Raft foundation, waterproofing, retaining walls",
                pending_activities="None", remarks="Concrete cube strength tests passed.", updated_by=pm1.id if pm1 else None
            ),
            ProjectProgress(
                project_id=p1.id, phase_name="Superstructure Floors 1–10", milestone_date=today - timedelta(days=20),
                planned_progress=85, actual_progress=78, completed_activities="Columns & slabs up to Floor 8",
                pending_activities="Floor 9 & 10 shuttering and slab pour", remarks="Minor curing delay due to rain.", updated_by=pm1.id if pm1 else None
            ),
            ProjectProgress(
                project_id=p1.id, phase_name="MEP & Facade Glazing", milestone_date=today + timedelta(days=60),
                planned_progress=40, actual_progress=28, completed_activities="Electrical conduits floors 1–5",
                pending_activities="HVAC ducts, glass curtain wall, fire risers", remarks="Vendor delivery scheduled next week.", updated_by=pm1.id if pm1 else None
            ),
            ProjectProgress(
                project_id=p2.id, phase_name="RCC Frame & Brick Masonry", milestone_date=today - timedelta(days=15),
                planned_progress=70, actual_progress=64, completed_activities="RCC frame complete to Floor 7, AAC blocks to Floor 5",
                pending_activities="Plastering Floor 6–9, terrace waterproofing", remarks="Steady pace with 28 active workers.", updated_by=pm2.id if pm2 else None
            ),
            ProjectProgress(
                project_id=p3.id, phase_name="Pier Casting & Girder Launching", milestone_date=today - timedelta(days=10),
                planned_progress=82, actual_progress=58, completed_activities="10 of 14 piers cast, 4 PSC girders placed",
                pending_activities="Remaining 4 piers, deck slab, approach ramps", remarks="Traffic diversion approval delayed work.", updated_by=pm1.id if pm1 else None
            ),
        ]
        db.add_all(entries)
        db.commit()

    # 4. Materials (All 7 requested categories: Cement, Steel, Sand, Bricks, Gravel, Paint, Tiles)
    if db.query(Material).count() == 0:
        today = date.today()
        materials = [
            Material(project_id=p1.id, name="OPC 53 Grade Cement", category="Cement", unit="Bags (50kg)", available_quantity=420, used_quantity=1580, reorder_level=500, unit_price=385, supplier="UltraTech Distributors", last_restocked=today - timedelta(days=12)),
            Material(project_id=p1.id, name="Fe-550D TMT Steel Bars", category="Steel", unit="Tonnes", available_quantity=18.5, used_quantity=64.0, reorder_level=25.0, unit_price=64500, supplier="Tata Tiscon Hub", last_restocked=today - timedelta(days=18)),
            Material(project_id=p2.id, name="River Sand (Zone II)", category="Sand", unit="Cubic Ft", available_quantity=3200, used_quantity=8400, reorder_level=1500, unit_price=58, supplier="Deccan Aggregates", last_restocked=today - timedelta(days=6)),
            Material(project_id=p2.id, name="Red Clay & AAC Bricks", category="Bricks", unit="Units", available_quantity=12500, used_quantity=48000, reorder_level=15000, unit_price=9.5, supplier="Sri Balaji Brickworks", last_restocked=today - timedelta(days=20)),
            Material(project_id=p3.id, name="20mm Crushed Gravel", category="Gravel", unit="Cubic Ft", available_quantity=4800, used_quantity=9100, reorder_level=1800, unit_price=46, supplier="Deccan Aggregates", last_restocked=today - timedelta(days=4)),
            Material(project_id=p1.id, name="WeatherShield Exterior Paint", category="Paint", unit="Litres", available_quantity=280, used_quantity=420, reorder_level=300, unit_price=340, supplier="Asian Paints Trade", last_restocked=today - timedelta(days=15)),
            Material(project_id=p2.id, name="Vitrified Floor Tiles (2x2ft)", category="Tiles", unit="Sq Ft", available_quantity=7400, used_quantity=12600, reorder_level=2000, unit_price=62, supplier="Kajaria Ceramics", last_restocked=today - timedelta(days=9)),
        ]
        db.add_all(materials)
        db.commit()

        # Seed initial material transactions
        mats = db.query(Material).all()
        txs = [
            MaterialTransaction(material_id=mats[0].id, project_id=p1.id, transaction_type="IN", quantity=600, unit_cost=385, total_cost=231000, reference_note="PO-4401 initial lot", performed_by=admin.id if admin else None),
            MaterialTransaction(material_id=mats[0].id, project_id=p1.id, transaction_type="OUT", quantity=180, unit_cost=385, total_cost=69300, reference_note="Floor 8 slab pour", performed_by=pm1.id if pm1 else None),
            MaterialTransaction(material_id=mats[1].id, project_id=p1.id, transaction_type="OUT", quantity=6.5, unit_cost=64500, total_cost=419250, reference_note="Column reinforcement cage", performed_by=pm1.id if pm1 else None),
        ]
        db.add_all(txs)
        db.commit()

    # 5. Workers & Attendance
    if db.query(Worker).count() == 0:
        today = date.today()
        workers = [
            Worker(worker_code="WRK-101", full_name="Ramesh Kumar", category="Mason", phone="9848011101", daily_wage=850, availability_status="Assigned", assigned_project_id=p1.id, skill_level="Skilled", joined_date=today - timedelta(days=150)),
            Worker(worker_code="WRK-102", full_name="Suresh Yadav", category="Bar Bender", phone="9848011102", daily_wage=900, availability_status="Assigned", assigned_project_id=p1.id, skill_level="Skilled", joined_date=today - timedelta(days=120)),
            Worker(worker_code="WRK-103", full_name="Mahesh Goud", category="Electrician", phone="9848011103", daily_wage=950, availability_status="Assigned", assigned_project_id=p2.id, skill_level="Skilled", joined_date=today - timedelta(days=180)),
            Worker(worker_code="WRK-104", full_name="Ravi Teja", category="Plumber", phone="9848011104", daily_wage=900, availability_status="Assigned", assigned_project_id=p2.id, skill_level="Skilled", joined_date=today - timedelta(days=110)),
            Worker(worker_code="WRK-105", full_name="Venkatesh Rao", category="Site Supervisor", phone="9848011105", daily_wage=1450, availability_status="Assigned", assigned_project_id=p1.id, skill_level="Supervisor", joined_date=today - timedelta(days=260)),
            Worker(worker_code="WRK-106", full_name="Anil Naik", category="Carpenter", phone="9848011106", daily_wage=880, availability_status="Available", assigned_project_id=None, skill_level="Skilled", joined_date=today - timedelta(days=95)),
            Worker(worker_code="WRK-107", full_name="Prakash Das", category="Helper", phone="9848011107", daily_wage=550, availability_status="Assigned", assigned_project_id=p3.id, skill_level="Unskilled", joined_date=today - timedelta(days=80)),
            Worker(worker_code="WRK-108", full_name="Santosh Verma", category="Painter", phone="9848011108", daily_wage=780, availability_status="On Leave", assigned_project_id=p2.id, skill_level="Semi-Skilled", joined_date=today - timedelta(days=130)),
            Worker(worker_code="WRK-109", full_name="Deepak Singh", category="Mason", phone="9848011109", daily_wage=850, availability_status="Assigned", assigned_project_id=p3.id, skill_level="Skilled", joined_date=today - timedelta(days=140)),
            Worker(worker_code="WRK-110", full_name="Nagaraju M", category="Welder", phone="9848011110", daily_wage=980, availability_status="Assigned", assigned_project_id=p1.id, skill_level="Skilled", joined_date=today - timedelta(days=100)),
        ]
        db.add_all(workers)
        db.commit()

        all_workers = db.query(Worker).all()
        att_records = []
        for d_offset in range(6, -1, -1):
            att_date = today - timedelta(days=d_offset)
            for idx, w in enumerate(all_workers):
                if (idx + d_offset) % 11 == 0:
                    st, hrs = "Absent", 0.0
                elif (idx + d_offset) % 9 == 0:
                    st, hrs = "Half-Day", 4.0
                else:
                    st, hrs = "Present", 8.0
                wage = w.daily_wage if st == "Present" else (w.daily_wage * 0.5 if st == "Half-Day" else 0.0)
                att_records.append(
                    Attendance(
                        worker_id=w.id,
                        project_id=w.assigned_project_id or p1.id,
                        attendance_date=att_date,
                        status=st,
                        hours_worked=hrs,
                        overtime_hours=1.0 if st == "Present" and idx % 4 == 0 else 0.0,
                        wage_earned=wage,
                    )
                )
        db.add_all(att_records)
        db.commit()

    # 6. Sample Cost Estimation
    if db.query(CostEstimation).count() == 0:
        est = CostEstimation(
            project_id=p1.id,
            created_by=admin.id if admin else None,
            building_area_sqft=4500,
            floors=3,
            construction_type="Commercial",
            cement_qty=1800,
            cement_rate=385,
            steel_qty=16.5,
            steel_rate=64500,
            sand_qty=5800,
            sand_rate=58,
            cement_cost=693000,
            steel_cost=1064250,
            sand_cost=336400,
            labour_cost=1250000,
            other_expenses=501548,
            total_estimated_cost=3845198,
            breakdown_json={
                "note": "Deterministic calculation based on entered rates and quantities",
                "other_expenses_pct": 15.0,
                "cost_per_sqft": 854.49,
            },
        )
        db.add(est)
        db.commit()

    # 7. Sample Delay Prediction
    if db.query(DelayPrediction).count() == 0:
        dp = DelayPrediction(
            project_id=p3.id,
            created_by=admin.id if admin else None,
            planned_duration_days=305,
            current_progress_pct=58.0,
            elapsed_days=260,
            labour_availability="Medium",
            material_availability="Low",
            weather_condition="Heavy Rain",
            project_complexity="High",
            risk_level="High",
            risk_score=78.5,
            estimated_delay_days=48,
            factors_json=[
                "Schedule lag: Actual progress (58.0%) trails elapsed time ratio (85.2%).",
                "Low material availability increases critical-path wait times.",
                "Adverse weather (Heavy Rain) restricts outdoor concreting and steel erection.",
                "High structural complexity amplifies coordination risk.",
            ],
            recommendations_json=[
                "Fast-track procurement of steel and cement from secondary pre-approved vendors.",
                "Deploy a second parallel shift for non-weather-sensitive interior/fabrication tasks.",
                "Add covered curing and dewatering provisions ahead of forecasted rain windows.",
                "Conduct daily stand-up tracking on delayed critical-path piers.",
            ],
            model_mode="Rule-Based Demo Model + Scikit-learn Synthetic Scoring (Not a validated ML prediction)",
        )
        db.add(dp)
        db.commit()
