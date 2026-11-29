# AirAware AI REST API Documentation

Base prefix: `/api/v1`

## Health

- `GET /health` and `GET /api/v1/health` — Returns service readiness, environment, and GenAI configuration status (boolean only, never leaks keys).

## Authentication & Isolated Workspaces

- `POST /api/v1/auth/session` — Creates an isolated guest workspace and returns a signed HMAC bearer token.
- `POST /api/v1/auth/register` — Registers an email + scrypt-hashed password account.
- `POST /api/v1/auth/login` — Authenticates an account and returns a bearer token.
- `GET /api/v1/auth/me` — Returns current session metadata (requires `Authorization: Bearer <token>`).

## Environmental Telemetry & Location Intelligence

- `GET /api/v1/air-quality?latitude=...&longitude=...` — Current US AQI (or `null` when unavailable), 6 pollutants, WHO 24h benchmark flags, observation timestamp, freshness status, and spatial grid nodes.
- `GET /api/v1/weather?latitude=...&longitude=...` — Temperature, humidity, wind speed, surface pressure, and winter smog stagnation diagnostics.
- `GET /api/v1/locations/search?q=...` — Searches curated urban hotspots + Open-Meteo Geocoding API.
- `GET /api/v1/locations/compare?cities=delhi,mumbai,...` — Compares live AQI and weather across cities.
- `GET /api/v1/trends?latitude=...&longitude=...&hours=48` — Hourly history/forecast trajectory plus lowest-exposure and peak-pollution windows.
- `GET /api/v1/decision-evaluate?latitude=...&longitude=...` — Runs the 6-step deterministic Contextual Environmental Decision Engine.
- `GET /api/v1/knowledge/search?q=...` — Queries authoritative environmental reference citations.

## Personalization, Planning, Indoor & Impact

- `GET /api/v1/preferences` & `PUT /api/v1/preferences` — Reads/updates the authenticated user's preferences (isolated per `user_id`).
- `POST /api/v1/planner/generate` — Generates and saves an adaptive daily routine tailored to persona, work/study hours, commute mode, and live telemetry.
- `GET /api/v1/planner/today` — Retrieves today's saved daily routine for the active user.
- `POST /api/v1/indoor/guidance` — Evaluates household resources against outdoor smog to recommend ventilation timing, HEPA use, cooking exhaust, and dust habits (with non-sensor disclaimer).
- `GET /api/v1/impact/factors` — Lists all transport emission factors and sources.
- `GET /api/v1/impact/alternatives?domain=all|transport|household|community` — Lists actionable sustainable alternatives.
- `POST /api/v1/impact/calculate` — Computes `Estimated emissions = Distance × Emission factor` between two travel modes.
- `GET /api/v1/impact/history` — Returns saved emission comparisons for the authenticated user.

## Conversational GenAI Assistant

- `POST /api/v1/assistant/chat` — Answers natural-language environmental questions in EN/HI/TE with 6-section grounded structure, RAG citations, and safety verification.
- `GET /api/v1/assistant/sessions` & `GET /api/v1/assistant/sessions/{session_id}` — User-isolated chat history retrieval (`403 Forbidden` for cross-user access).
