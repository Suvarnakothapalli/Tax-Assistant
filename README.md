# TaxNova — AI-Powered Tax Planning & Optimisation System (Tax Saving Assistant)

A full-stack Indian Income Tax planning, comparison, and optimisation web application built with **React + Vite + Tailwind CSS + Recharts** on the frontend and **Python Flask + SQLite + ReportLab** on the backend.

---

## Key Features

- **Landing Page & Auth**: Responsive product landing page, user registration, login, logout, Werkzeug password hashing, JWT authentication, and protected routes.
- **Taxpayer Profile**: Stores name, email, PAN (optional), age category (below 60, senior 60–80, super senior 80+), residential status (Resident / RNOR / NRI), employment type, and active Financial Year.
- **5-Head Income Details**: Salary (with Basic+DA, HRA received, rent paid, metro/non-metro, LTA, professional tax), House Property (let-out & self-occupied loan interest), Business/Profession, Capital Gains (STCG 111A, Other STCG, LTCG 112A, Other LTCG), and Other Sources.
- **Regime-Aware Deductions & Exemptions**: Clearly separates deductions allowed in **Both Regimes** (`80CCD(2)` Employer NPS, Standard Deduction) vs **Old Regime Only** (`80C`, `80CCD(1B)`, `80D`, `80E`, `80G`, `80TTA/80TTB`, HRA u/s `10(13A)`, Self-occupied Home Loan Interest u/s `24(b)`).
- **Deterministic Financial-Year Tax Engine**: Modular Python calculation engine (`tax_engine/`) driven by externalized FY rule configurations (`tax_config/fy_*.json`):
  - Verified rules for **FY 2023-24**, **FY 2024-25**, and **FY 2025-26**.
  - Unverified future years (e.g., **FY 2026-27**) display an explicit configuration notice rather than inventing tax numbers.
  - Handles progressive slabs, special-rate capital gains, Section 87A rebates & marginal relief, surcharge & marginal relief, and 4% Health & Education Cess.
- **Old vs New Regime Comparison**: Evaluates both regimes on identical inputs, visualizes taxable income & tax liability via Recharts, and recommends the lower-tax regime with exact rupee savings.
- **Tax-Saving Opportunity Engine**: Deterministically simulates unused deduction headroom to show calculable savings.
- **AI Tax Advisor (Isolated Mock Layer)**: Conversational interface powered by `backend/services/ai_advisor_service.py` (`get_tax_recommendations()`), running in transparent offline mock mode with an isolated environment-variable hook (`AI_PROVIDER`, `AI_API_KEY`, `AI_MODEL`) for future LLM integration.
- **PDF Summary Reports & History**: Export executive PDF reports via ReportLab and manage private calculation snapshots per authenticated user.

---

## Project Structure

```
tax-saving-assistant/
├── .env.example
├── README.md
├── backend/
│   ├── app.py
│   ├── config.py
│   ├── init_db.py
│   ├── requirements.txt
│   ├── database/
│   │   ├── db.py
│   │   └── models.py
│   ├── tax_config/
│   │   ├── rules_registry.py
│   │   ├── fy_2023_24.json
│   │   ├── fy_2024_25.json
│   │   ├── fy_2025_26.json
│   │   └── fy_2026_27.json
│   ├── tax_engine/
│   │   ├── income_aggregator.py
│   │   ├── deductions.py
│   │   ├── slabs.py
│   │   ├── rebates.py
│   │   ├── surcharge.py
│   │   ├── cess.py
│   │   ├── comparator.py
│   │   └── optimizer.py
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── ai_advisor_service.py
│   │   └── pdf_report_service.py
│   ├── routes/
│   │   ├── auth_routes.py
│   │   ├── profile_routes.py
│   │   ├── tax_routes.py
│   │   ├── advisor_routes.py
│   │   └── report_routes.py
│   └── tests/
│       ├── test_tax_engine.py
│       └── test_api.py
└── frontend/
    ├── package.json
    ├── vite.config.js
    ├── tailwind.config.js
    └── src/
        ├── context/AuthContext.jsx
        ├── services/api.js
        ├── utils/formatters.js
        ├── components/
        └── pages/
```

---

## Setup & Execution Instructions

### 1. Backend Setup (Flask + SQLite)

```bash
cd backend
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
copy .env.example .env   # or cp .env.example .env
python init_db.py        # Creates SQLite schema + optional demo user
python app.py            # Starts Flask API at http://127.0.0.1:5000
```

### 2. Frontend Setup (React + Vite + Tailwind CSS)

```bash
cd frontend
npm install
copy .env.example .env   # optional; Vite proxies /api to http://127.0.0.1:5000 in dev
npm run dev              # Starts Vite dev server at http://localhost:5173
```

### 3. Running Tests

```bash
cd backend
.\.venv\Scripts\python.exe -m pytest -v
```

### Optional Demo Account

`init_db.py` (and `app.py` on non-test startup) seeds an optional demonstration account:
- **Email:** `demo@taxassistant.in`
- **Password:** `Demo@1234`

Newly registered accounts start with empty financial records isolated to their own `user_id`.

---

## Connecting a Future External AI Provider

No external AI API key is required. When ready to connect an LLM provider:
1. Set `AI_PROVIDER`, `AI_API_KEY`, and `AI_MODEL` in `backend/.env`.
2. Implement `_call_external_ai_provider` inside `backend/services/ai_advisor_service.py`.
3. Never place API keys in `frontend/`—all AI requests route through `/api/advisor/ask`.
