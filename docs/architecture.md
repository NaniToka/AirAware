# AirAware AI — System Architecture

## 1. Core Design Philosophy

AirAware AI follows a **hybrid grounded intelligence** architecture:

> **Rules decide. Data supports. AI explains. Validation checks.**

Rather than wrapping a generic LLM prompt around guessed pollution numbers, AirAware AI separates environmental telemetry ingestion, deterministic decision logic, generative explanation, and safety verification into auditable layers.

## 2. High-Level Topology

```
Browser (React 18 + TypeScript + Tailwind + Recharts + Leaflet)
   │
   ▼ HTTPS (Same-Origin Unified Render Service)
FastAPI Backend (/api/v1/* + SPA Static Hosting)
   ├── Security & RateLimit Middleware (Headers, Request IDs, Sliding Window)
   ├── Session & Isolation Layer (Signed HMAC Tokens + User Ownership Checks)
   ├── Environmental Adapters (Open-Meteo Air Quality, Weather, Geocoding + TTL Cache)
   ├── Contextual Environmental Decision Engine (6-Step Deterministic Pipeline)
   ├── Lifestyle Engines (Daily Routine Planner, Indoor Guidance, Impact Calculator)
   ├── RAG Knowledge Base (WHO, US EPA, CPCB, DEFRA Citations)
   ├── Gemini GenAI Service + Safety Verifier + Multilingual Fallback (EN / HI / TE)
   └── SQLAlchemy ORM (Render PostgreSQL in prod / SQLite locally)
```

## 3. Contextual Environmental Decision Engine (6 Steps)

1. **Context Collection**: Aggregates user persona, commute mode, schedule, indoor setup, and location coordinates.
2. **Data Validation**: Checks ISO observation timestamps, marks freshness (`current`, `delayed`, `stale`, `unavailable`), and tracks missing pollutants without fabricating synthetic averages.
3. **Situation Classification**: Applies source-reported US EPA AQI breakpoints (or clearly disclosed PM2.5 fallback bands when source AQI is unavailable) alongside winter smog stagnation diagnostics (`wind_speed < 7 km/h`, cool/humid air).
4. **Deterministic Recommendation Generation**: Emits structured `ExplainableRecommendation` records containing `recommendation`, `evidence`, `reason`, `confidence`, `limitation`, and `alternative`.
5. **GenAI Explanation Handoff**: Supplies the validated telemetry + decision output + retrieved RAG citations to Gemini with strict schema constraints.
6. **Safety Validation**: Inspects generated text for contradictory live numbers, fabricated AQI when telemetry is unavailable, medical diagnoses, or unsupported claims (e.g., "pollution-free route", indoor sensor claims without hardware, or city-wide AQI reduction claims).

## 4. Database Schema

The relational layer (`backend/app/models/db_models.py`) defines 8 core tables:
- `users` & `user_preferences`
- `locations` & `air_quality_records`
- `daily_plans`
- `chat_sessions` & `chat_messages`
- `impact_estimates`
