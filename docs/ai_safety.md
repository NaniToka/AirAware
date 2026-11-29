# AI Safety, Grounding & Prompt Engineering Architecture

## 1. Grounded GenAI Workflow

AirAware AI prevents environmental hallucinations by enforcing a strict data-to-prose boundary:

1. Environmental readings (`air_quality`, `weather`, `trends`) are retrieved and validated first.
2. `run_decision_engine()` generates deterministic, traceable recommendations (`ExplainableRecommendation`).
3. `retrieve_knowledge()` fetches relevant authoritative citations (WHO 2021 AQG, US EPA AQI, India CPCB NAQI, DEFRA 2024).
4. `generate_grounded_assistant_reply()` prompts Gemini (`google-genai`) with `response_schema=StructuredAssistantReply` and `temperature=0.25`.
5. `validate_ai_reply()` checks every response before rendering.

## 2. Automated Safety & Grounding Gates (`backend/app/services/ai_safety.py`)

Every GenAI response is rejected (and replaced with the verified deterministic fallback) if it:
- Cites any AQI number while live `aqi` is `null` / `unavailable`.
- Cites an AQI number differing by more than 2 points from verified live `aqi`.
- Uses medical diagnosis language (e.g., *"you have asthma"*).
- Promises a *"pollution-free route"* or *"100% safety"*.
- Claims to have measured indoor PM2.5 inside a home without a sensor.
- Claims that an individual trip shift directly lowers city-wide ambient AQI.
- Omits `direct_answer` or `data_limitations`.

## 3. Multilingual & Offline Resilience

- Supports **English (`en`)**, **Hindi (`hi`)**, and **Telugu (`te`)** with technical pollutant names (`PM2.5`, `PM10`, `NO₂`) and units (`µg/m³`) preserved accurately.
- If `GEMINI_API_KEY` is unset, invalid, or exceeds the configured timeout (`GEMINI_TIMEOUT_SECONDS`), the backend cleanly returns a deterministic multilingual structured reply without interrupting the user.
