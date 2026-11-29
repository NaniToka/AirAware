"""Gemini GenAI orchestration service with structured validation and deterministic fallback."""

import asyncio
import hashlib
import json
import logging
import threading
from typing import Any, Dict, List, Tuple

from app.core.config import get_settings
from app.schemas.common import SupportedLanguage
from app.schemas.decision import DecisionEngineOutput
from app.schemas.environment import AirQualityResponse, WeatherResponse
from app.schemas.user import StructuredAssistantReply
from app.services.ai_prompts import (
    SYSTEM_PROMPT,
    build_deterministic_reply,
    build_rag_user_prompt,
    detect_conversational_intent,
)
from app.services.ai_safety import validate_ai_reply
from app.services.knowledge_base import KnowledgeDocument, retrieve_knowledge

logger = logging.getLogger(__name__)

_genai_clients: Dict[str, Any] = {}
_genai_lock = threading.Lock()


def _get_genai_client(api_key: str):
    """Reuse a single GenAI client per API key to avoid per-call session construction."""
    key_digest = hashlib.sha256(api_key.encode("utf-8")).hexdigest()
    with _genai_lock:
        client = _genai_clients.get(key_digest)
        if client is None:
            from google import genai

            client = genai.Client(api_key=api_key)
            _genai_clients[key_digest] = client
        return client


def _invoke_gemini_sync(prompt: str, api_key: str, model_name: str) -> str:
    """Invoke Google GenAI SDK synchronously (run in worker thread under timeout)."""
    from google.genai import types

    client = _get_genai_client(api_key)
    response = client.models.generate_content(
        model=model_name,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            temperature=0.25,
            response_mime_type="application/json",
            response_schema=StructuredAssistantReply,
        ),
    )
    return response.text or ""


def _build_validated_fallback(
    *,
    user_question: str,
    language: SupportedLanguage,
    air_quality: AirQualityResponse,
    weather: WeatherResponse,
    decision: DecisionEngineOutput,
    user_context: Dict[str, Any],
    docs: List[KnowledgeDocument],
    model_label: str,
) -> Tuple[StructuredAssistantReply, List[KnowledgeDocument], str, bool, bool]:
    """Generate and safety-validate the deterministic fallback response."""
    fallback = build_deterministic_reply(
        user_question=user_question,
        language=language,
        air_quality=air_quality,
        weather=weather,
        decision=decision,
        user_context=user_context,
    )
    passed, _ = validate_ai_reply(fallback, air_quality)
    return fallback, docs, model_label, True, passed


async def generate_grounded_assistant_reply(
    user_question: str,
    language: SupportedLanguage,
    air_quality: AirQualityResponse,
    weather: WeatherResponse,
    decision: DecisionEngineOutput,
    user_context: Dict[str, Any],
) -> Tuple[StructuredAssistantReply, List[KnowledgeDocument], str, bool, bool]:
    """Generate a grounded, safety-verified response, falling back deterministically if needed.

    Returns:
        (structured_reply, retrieved_docs, model_used, used_fallback, safety_passed)
    """
    conv_intent = detect_conversational_intent(user_question)
    docs = [] if conv_intent is not None else retrieve_knowledge(user_question, top_k=3)
    settings = get_settings()

    if conv_intent is not None or not settings.gemini_api_key.strip():
        return _build_validated_fallback(
            user_question=user_question,
            language=language,
            air_quality=air_quality,
            weather=weather,
            decision=decision,
            user_context=user_context,
            docs=docs,
            model_label="deterministic-decision-engine",
        )

    prompt = build_rag_user_prompt(
        user_question=user_question,
        language=language,
        air_quality=air_quality,
        weather=weather,
        decision=decision,
        user_context=user_context,
        docs=docs,
    )

    try:
        raw_text = await asyncio.wait_for(
            asyncio.to_thread(
                _invoke_gemini_sync,
                prompt,
                settings.gemini_api_key.strip(),
                settings.gemini_model,
            ),
            timeout=settings.gemini_timeout_seconds,
        )
        parsed = json.loads(raw_text)
        candidate = StructuredAssistantReply(**parsed)
        passed, violations = validate_ai_reply(candidate, air_quality)
        if not passed:
            logger.warning("Gemini reply failed safety verification: %s", violations)
            return _build_validated_fallback(
                user_question=user_question,
                language=language,
                air_quality=air_quality,
                weather=weather,
                decision=decision,
                user_context=user_context,
                docs=docs,
                model_label="deterministic-safety-fallback",
            )
        return candidate, docs, settings.gemini_model, False, True
    except Exception as exc:
        logger.warning(
            "Gemini generation failed or timed out (%s); using deterministic fallback.",
            type(exc).__name__,
        )
        return _build_validated_fallback(
            user_question=user_question,
            language=language,
            air_quality=air_quality,
            weather=weather,
            decision=decision,
            user_context=user_context,
            docs=docs,
            model_label="deterministic-fallback",
        )
