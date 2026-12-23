# AI-Powered Construction Management and Intelligence System

A complete, responsive, full-stack B.Tech academic demonstration platform built with **React + Vite + Recharts + FastAPI + SQLAlchemy (MySQL / SQLite fallback) + Scikit-learn + OpenCV / optional YOLO + PyMuPDF + LangChain Text Splitters + Google Gemini API + ReportLab**.

---

## Key Features & Modules (All 12 Implemented)

1. **Login & Authentication** — Registration, Login, Admin & Project Manager roles, bcrypt password hashing, JWT bearer tokens, logout, quick demo login autofill.
2. **Admin Dashboard** — Clearly labeled demo headline statistics (`Total Projects: 24`, `Ongoing: 12`, `Completed: 8`, `Delayed: 4`, `Total Budget: ₹5.5 Crore`, `Budget Utilization: 68%`), plus live database charts, recent projects, activities, and notifications.
3. **Project Management** — Create, view, edit, delete, search, filter by status/building type, and track progress.
4. **AI Construction Image Analysis** — Image upload, live preview, honest OpenCV diagnostics (resolution, brightness, contrast, sharpness, edge density), optional local YOLO detection (`ultralytics`), and optional Google Gemini multimodal vision. Never fabricates detections.
5. **AI Construction Cost Estimation** — Interactive deterministic calculator based strictly on user-entered quantities, unit rates, and labour cost, with INR breakdown and Recharts distribution chart.
6. **Project Delay Prediction** — Transparent rule-based demo risk model with Scikit-learn `MinMaxScaler` normalization. Explicitly labeled as a *demo prediction, not a validated ML prediction*.
7. **Construction Progress Monitoring** — Planned vs. actual phase tracking, Recharts comparison chart, variance calculation, and automatic project completion percentage recalculation.
8. **Material Management** — Full CRUD across all 7 categories (Cement, Steel, Sand, Bricks, Gravel, Paint, Tiles), reorder low-stock alerts, stock transaction history, and inventory valuation.
9. **Labour Management** — Worker directory, categories, daily wages, attendance marking (Present / Half-Day / Absent), 7-day payroll total, and Recharts attendance/category charts.
10. **Document Intelligence** — PDF/TXT/MD/CSV upload, text extraction via PyMuPDF (`fitz`), chunking via LangChain `RecursiveCharacterTextSplitter`, TF-IDF cosine vector retrieval, key detail extraction, and Gemini summarization/Q&A (with extractive demo fallback).
11. **Construction AI Assistant** — Interactive chatbot backed by live database context using Google Gemini API when `GEMINI_API_KEY` is configured, with a clearly tagged database-grounded demo fallback when offline.
12. **Report Generation** — Downloadable multi-section executive PDF reports generated with ReportLab.

---

## Folder Structure

```text
construction-ai-system/
├── frontend/
│   ├── public/
│   ├── src/
│   │   ├── components/         # StatusBadge, shared UI
│   │   ├── context/            # AuthContext (JWT session)
│   │   ├── hooks/
│   │   ├── layouts/            # DashboardLayout (navy sidebar + responsive topbar)
│   │   ├── pages/              # All 11 full-featured pages (Login + 10 modules)
│   │   ├── services/           # Centralized REST API client
│   │   ├── styles/             # Complete modern SaaS CSS design system
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
├── backend/
│   ├── app/
│   │   ├── models/             # SQLAlchemy ORM models (all 13 tables)
│   │   ├── schemas/            # Pydantic request/response schemas
│   │   ├── routes/             # REST APIs (auth, dashboard, projects, materials, workers, ai, documents, reports)
│   │   ├── services/           # ReportLab PDF generator
│   │   ├── utils/              # bcrypt + JWT auth utilities
│   │   ├── config.py
│   │   ├── database.py         # MySQL with optional SQLite demo fallback
│   │   ├── seed.py             # Idempotent demo data seeding
│   │   └── main.py
│   ├── uploads/
│   └── requirements.txt
├── ai_engine/
│   ├── image_analysis/         # OpenCV + optional YOLO + optional Gemini Vision
│   ├── cost_estimation/        # Deterministic INR cost estimator
│   ├── delay_prediction/       # Transparent rule-based + Scikit-learn demo scorer
│   ├── document_analysis/      # PyMuPDF + LangChain splitter + TF-IDF search + Gemini
│   └── chatbot/                # Construction AI Assistant (Gemini + DB demo fallback)
├── database/
│   └── schema.sql              # Complete MySQL 8.0+ DDL for all 13 tables
├── reports/                    # Generated ReportLab PDFs
├── .env.example
├── .gitignore
├── setup.ps1
├── start_backend.ps1
├── start_frontend.ps1
└── README.md
```

---

## Default Demo Credentials (Seeded Automatically)

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `admin@constructai.demo` | `Admin@123` |
| **Project Manager** | `manager@constructai.demo` | `Manager@123` |

---

## Installation & Setup

### Prerequisites (with internet access)
- **Python 3.10+** (or Anaconda Python 3.12)
- **Node.js 18+ LTS** (`npm`)
- **MySQL 8.0+** (optional — SQLite fallback is enabled by default for instant local demos)

### 1. Environment Variables
Copy `.env.example` to `.env`:
```powershell
Copy-Item .env.example .env
```
Edit `.env` to optionally configure:
- `DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/construction_ai_db`
- `GEMINI_API_KEY=your_google_gemini_api_key` *(Backend only — never placed in frontend!)*
- `YOLO_MODEL_PATH=path/to/yolov8n.pt` *(optional, requires `pip install ultralytics`)*

### 2. MySQL Database Setup (Optional)
Run [schema.sql](./database/schema.sql) in MySQL Workbench or CLI:
```sql
SOURCE database/schema.sql;
```
Or leave `DATABASE_URL` as SQLite for zero-config academic demonstration — SQLAlchemy automatically creates all 13 tables and seeds demo data on first startup.

### 3. Install Dependencies
Run the helper script:
```powershell
.\setup.ps1
```
Or manually:
```powershell
# Backend
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Frontend
cd ..\frontend
npm install
```

### 4. Start Backend & Frontend
In **Terminal 1**:
```powershell
.\start_backend.ps1
# Backend API: http://localhost:8000
# Interactive Swagger Docs: http://localhost:8000/docs
```

In **Terminal 2**:
```powershell
.\start_frontend.ps1
# Frontend UI: http://localhost:5173
```

---

## Key REST API Endpoints

| Module | Endpoint |
| :--- | :--- |
| Auth | `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me` |
| Dashboard | `GET /api/dashboard/summary` |
| Projects | `GET/POST /api/projects`, `PUT/DELETE /api/projects/{id}` |
| Progress | `GET /api/projects/{id}/progress`, `POST /api/projects/progress` |
| Materials | `GET/POST /api/materials`, `PUT/DELETE /api/materials/{id}` |
| Labour | `GET/POST /api/workers`, `DELETE /api/workers/{id}`, `POST /api/workers/attendance` |
| Image Analysis | `POST /api/ai/analyze-image`, `GET /api/ai/image-analyses` |
| Cost Estimation | `POST /api/ai/cost-estimation`, `GET /api/ai/cost-estimations` |
| Delay Prediction | `POST /api/ai/delay-prediction`, `GET /api/ai/delay-predictions` |
| Documents | `POST /api/documents/upload`, `POST /api/documents/analyze`, `GET /api/documents` |
| Chatbot | `POST /api/ai/chat`, `GET /api/ai/chat/history` |
| Reports | `POST /api/reports/generate`, `GET /api/reports`, `GET /api/reports/{id}/download` |

---

## Academic Transparency Notes
- **Admin Dashboard KPIs**: Headline counts (24 projects, ₹5.5 Crore, 68% utilization) are explicitly badged as **Demo Data** alongside real database metrics.
- **Image Analysis**: OpenCV reports objective pixel diagnostics only; semantic object and safety claims require Gemini Vision (`GEMINI_API_KEY`) or local YOLO weights.
- **Delay Prediction**: Transparent rule-based demo scoring normalized with Scikit-learn `MinMaxScaler`, explicitly labeled as **not a validated ML prediction**.
- **AI Assistant & Document Intelligence**: Full Google Gemini API integration when `GEMINI_API_KEY` is present; clearly labeled database-grounded/extractive demo fallbacks when absent.
