# AirAware AI

> **Understand the air. Make smarter choices. Breathe better.**

AirAware AI is a GenAI-powered environmental decision-support platform designed to help individuals, families, and communities navigate severe winter smog and urban air pollution. Rather than merely displaying an Air Quality Index (AQI) number, AirAware AI combines verified environmental telemetry, personal lifestyle context, deterministic decision logic, and Gemini generative AI to deliver personalized low-emission daily routines, indoor air quality guidance, sustainable alternatives, and transparent environmental impact explanations.

## Key Differentiators

- **Hybrid Grounded Intelligence**: *Rules decide. Live data supports. AI explains. Validation checks.*
- **Contextual Environmental Decision Engine**: A 6-step pipeline (`Context collection → Data validation → Situation classification → Deterministic recommendations → AI explanation → Safety gates`) ensuring every recommendation carries explicit `Evidence`, `Reason`, `Confidence`, `Limitation`, and `Alternative`.
- **No Synthetic AQI Fabrication**: Preserves upstream US EPA AQI values from Open-Meteo and displays individual pollutant readings (`PM2.5`, `PM10`, `NO₂`, `SO₂`, `O₃`, `CO`) with WHO 2021 guidelines when AQI is unavailable.
- **Winter Smog & Inversion Awareness**: Evaluates calm wind, temperature, humidity, and pressure to surface atmospheric stagnation risk.
- **Multilingual Accessibility**: Grounded explanations in **English (`en`)**, **Hindi (`hi`)**, and **Telugu (`te`)**, plus deterministic offline fallback when `GEMINI_API_KEY` is omitted.
- **Transparent Scope Disclosures**: Explicitly informs users when home indoor PM2.5 sensors are absent and clarifies that personal travel CO₂e reductions do not measurably change city-wide ambient AQI on their own.

## Architecture & Modules

- **Overview Dashboard**: Live radial AQI card, 6-pollutant WHO benchmark grid, winter stagnation weather card, 48h Recharts trajectory, 24h exposure heatmap, global city watchlist, interactive Leaflet preview, and explainable decision cards.
- **Air Quality Analytics**: Deep-dive pollutant breakdown, plain-language explainers, and authoritative standard references.
- **Smart Location Intelligence**: Global city search (Open-Meteo Geocoding + curated urban smog hotspots), optional browser geolocation, interactive Leaflet dark map with spatial grid markers, and multi-city comparison.
- **AI Personalized Daily Routine Planner**: Persona-adaptive (`student`, `family`, `working_professional`, `older_adult`, `community_organizer`) time-slotted routines aligned to live pollution peaks and commute schedules.
- **Indoor Air Quality Assistant**: Household-specific guidance on window timing, HEPA filtration, kitchen exhaust, damp dusting, and indoor combustion sources.
- **Sustainable Living & Environmental Impact Calculator**: Actionable low-cost alternatives across transport, household energy, and community initiatives, plus a transparent comparator (`Estimated emissions = Distance × Emission factor`) backed by DEFRA 2024 & WRI/IPCC benchmarks.
- **Conversational GenAI Assistant**: 6-part structured answers backed by RAG citations (`WHO`, `US EPA`, `CPCB`, `DEFRA`), IME-safe keyboard submission, and strict anti-hallucination verification.

## Tech Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, Recharts, Leaflet, Vitest, ESLint
- **Backend**: FastAPI, SQLAlchemy 2.0, Pydantic v2, HTTPX, Google GenAI SDK (`google-genai`), Pytest, Ruff
- **Data & Persistence**: Open-Meteo Air Quality, Weather & Geocoding APIs; PostgreSQL (Render production) / SQLite (local default); Optional Redis + in-memory TTL cache
- **Deployment**: Unified Render Blueprint (`render.yaml`) + multi-stage `Dockerfile` & `docker-compose.yml`

## Local Development Setup

### 1. Configure Environment

```bash
cp .env.example .env
```

Add `GEMINI_API_KEY` to `.env` if you want live Gemini generation (the app works out-of-the-box in deterministic fallback mode without credentials).

### 2. Run Both Backend & Frontend Together (Recommended)

```bash
./scripts/dev.sh
```

Or run them in two separate terminals:

#### Terminal 1 — Backend (FastAPI on port 8000)

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

#### Terminal 2 — Frontend (React + Vite on port 5173)

```bash
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. Vite proxies `/api` and `/health` to `http://127.0.0.1:8000` (so the backend must be running).

## Deploying on Render (Unified Web Service + PostgreSQL)

1. Push this repository to GitHub (`https://github.com/NaniToka/AirAware`).
2. In the [Render Dashboard](https://dashboard.render.com/), choose **New → Blueprint** and select this repository.
3. Render automatically reads [`render.yaml`](./render.yaml) to provision:
   - Free **Render PostgreSQL** (`airaware-db`)
   - **Web Service** (`airaware-ai`) building `frontend/dist` and serving both the React SPA and FastAPI `/api/v1/*` routes from a single origin.
4. Provide your `GEMINI_API_KEY` when prompted during Blueprint setup (or leave blank to run with deterministic fallback).
5. Verify live readiness at `https://<your-render-app>.onrender.com/health`.

## Quality Verification Commands

```bash
# Backend checks
ruff check backend
cd backend && pytest -q

# Frontend checks
cd frontend && npm test && npm run lint && npm run type-check && npm run build
```

## Documentation

- [System Architecture](docs/architecture.md)
- [Data Sources & Limitations](docs/data_sources.md)
- [AI Safety & Grounding](docs/ai_safety.md)
- [REST API Reference](docs/api_documentation.md)
