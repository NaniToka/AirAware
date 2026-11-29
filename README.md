# AirAware AI

> **Understand the air. Make smarter choices. Breathe better.**

**Live Application**: https://airaware-1ihz.onrender.com/

AirAware AI is a GenAI-powered environmental decision-support platform designed to help individuals, families, and communities navigate severe winter smog and urban air pollution. Rather than merely displaying an Air Quality Index (AQI) number, AirAware AI combines verified environmental telemetry, personal lifestyle context, deterministic decision logic, and Google Gemini generative AI to deliver personalized low-emission daily routines, indoor air quality hacks, sustainable alternatives, and transparent environmental impact explanations.

## Chosen Vertical

**PromptWars Challenge 6 — Urban Air Quality Assistant**

- **Target Problem**: Residents, families, students, older adults, and commuters facing severe winter smog and urban pollution often see raw AQI numbers without knowing when to exercise, open windows, ventilate kitchens, or switch travel modes.
- **Core Goal**: Translate live air-quality and meteorological data into tailored, low-emission daily decisions across English (`en`), Hindi (`hi`), and Telugu (`te`) while clearly explaining the environmental tradeoffs of each choice.

## Approach and Logic

AirAware AI follows a **Hybrid Grounded Intelligence** design: *Rules decide. Live data supports. AI explains. Validation checks.*

1. **Deterministic Contextual Environmental Decision Engine (`decision_engine.py`)**: Evaluates US EPA AQI, pollutant drivers (`PM2.5`, `PM10`, `NO₂`, `SO₂`, `O₃`, `CO`), winter stagnation indicators (calm wind speed, temperature, humidity, surface pressure), 48-hour modeled low-exposure windows, and user lifestyle preferences (`persona`, `commute_mode`, `intensity`, `has_air_purifier`, `cooking_smoke_level`) before calling GenAI.
2. **Retrieval-Augmented Grounding (`knowledge_base.py`)**: Attaches authoritative references (`WHO 2021 Air Quality Guidelines`, `US EPA AQI`, `CPCB NAQI`, `DEFRA 2024`, `WRI/IPCC`) to ground every recommendation and source citation.
3. **Structured GenAI & Deterministic Fallback (`ai_service.py`, `ai_prompts.py`)**: Routes greetings naturally in conversational mode (`reply_mode: "conversational"`) and uses Google Gemini (`gemini-2.5-flash` via `google-genai`) with JSON schema constraints and `<untrusted_user_query>` prompt-injection delimiters for advisory queries, falling back seamlessly to deterministic multilingual templates if `GEMINI_API_KEY` is omitted or times out.
4. **Anti-Hallucination Safety Gate (`ai_safety.py`)**: Inspects generated responses against live readings, rejecting fabricated AQI numbers, unsupported medical diagnoses, empty advisories, or exaggerated claims (`"pollution-free route"`).

## How the Solution Works

1. **Telemetry Collection**: The frontend requests `/api/v1/air-quality`, `/api/v1/weather`, `/api/v1/trends`, `/api/v1/decision-evaluate`, and `/api/v1/locations/compare` using `AbortController` cancellation. Backend services fetch Open-Meteo APIs over a pooled `httpx.AsyncClient` with bounded LRU caching (`HybridTTLCache`) and stale-fallback freshness classification (`current`, `delayed`, `stale`, `unavailable`, `estimated`).
2. **Personalization Without Invasive Data**: Isolated workspace sessions (`POST /api/v1/auth/session`) store role, commute mode, schedule, language, and indoor equipment without collecting medical diagnoses.
3. **Actionable Modules**: Users explore live maps & pollutants, generate persona-adaptive time-slotted routines (`/api/v1/planner/generate`), evaluate indoor ventilation vs filtration (`/api/v1/indoor/guidance`), browse realistic low-emission swaps, calculate commute CO₂e tradeoffs (`/api/v1/impact/calculate`), and chat with the grounded AI Assistant (`/api/v1/assistant/chat`).

## Assumptions Made

- **No Synthetic AQI Fabrication**: AirAware AI preserves Open-Meteo `us_aqi` values directly and never averages raw concentrations into synthetic AQI numbers. When `us_aqi` is unavailable, it displays `—` alongside individual pollutant readings and explicit notices.
- **Spatial Model Resolution**: Open-Meteo provides neighborhood/urban atmospheric grid telemetry (`CAMS` / global models), which may differ slightly from immediate curbside exhaust plumes beside heavy traffic.
- **No Indoor Sensor Assumption**: Without a physical home PM2.5 monitor connected, the platform does not claim to measure exact indoor PM2.5 concentrations and labels indoor advice as guidance only.
- **Emission Factor Boundaries**: Travel savings use operational passenger-km factors (`Estimated emissions = Distance × Emission factor`) from DEFRA 2024 & WRI/IPCC benchmarks and do not claim that individual trips measurably lower city-wide ambient AQI.
- **Non-Medical Guidance**: All recommendations are educational decision support, not medical diagnosis or treatment advice.

## Architecture & Modules

- **Overview Dashboard**: Live radial AQI card, 6-pollutant WHO benchmark grid, winter stagnation weather card, 48h Recharts trajectory, 24h exposure heatmap, global city watchlist, interactive Leaflet preview, and explainable decision cards.
- **Air Quality Analytics**: Deep-dive pollutant breakdown, plain-language explainers, and authoritative standard references.
- **Smart Location Intelligence**: Global city search (Open-Meteo Geocoding + curated urban smog hotspots), optional browser geolocation, interactive Leaflet map with spatial grid markers, and multi-city comparison.
- **AI Personalized Daily Routine Planner**: Persona-adaptive (`student`, `family`, `working_professional`, `older_adult`, `community_organizer`) time-slotted routines aligned to live pollution peaks and commute schedules.
- **Indoor Air Quality Assistant**: Household-specific guidance on window timing, HEPA filtration, kitchen exhaust, damp dusting, and indoor combustion sources.
- **Sustainable Living & Environmental Impact Calculator**: Actionable low-cost alternatives across transport, household energy, and community initiatives, plus a transparent comparator (`Estimated emissions = Distance × Emission factor`).
- **Conversational GenAI Assistant**: 6-part structured answers backed by RAG citations, IME-safe keyboard submission, and strict anti-hallucination verification.

## Tech Stack

- **Frontend**: React 18, TypeScript, Vite, Tailwind CSS, Framer Motion, Recharts, Leaflet, Vitest, ESLint
- **Backend**: FastAPI, SQLAlchemy 2.0, Pydantic v2, HTTPX, Google GenAI SDK (`google-genai`), Pytest, Ruff
- **Data & Persistence**: Open-Meteo Air Quality, Weather & Geocoding APIs; PostgreSQL (Render production) / SQLite (local default); Optional Redis + bounded in-memory LRU/TTL cache
- **Deployment**: Unified Render Blueprint (`render.yaml`) + non-root multi-stage `Dockerfile` & `docker-compose.yml`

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

Open `http://localhost:5173`. Vite proxies `/api` and `/health` to `http://127.0.0.1:8000`.

## Deploying on Render (Unified Web Service + PostgreSQL)

1. Push this repository to GitHub (`https://github.com/NaniToka/AirAware`).
2. In the [Render Dashboard](https://dashboard.render.com/), choose **New → Blueprint** and select this repository (or deploy directly via **Docker** using [`Dockerfile`](./Dockerfile)).
3. Render automatically reads [`render.yaml`](./render.yaml) to provision:
   - Free **Render PostgreSQL** (`airaware-db`)
   - **Web Service** (`airaware-ai`) serving both `frontend/dist` and FastAPI `/api/v1/*` routes from a single origin.
4. Provide your `GEMINI_API_KEY` when prompted (or leave blank to run with deterministic fallback).
5. Verify live readiness at `/health`.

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
