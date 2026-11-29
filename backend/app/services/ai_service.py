"""Gemini GenAI orchestration service with structured validation and deterministic fallback."""

import asyncio
import json
import logging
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


def _invoke_gemini_sync(prompt: str, api_key: str, model_name: str) -> str:
    """Invoke Google GenAI SDK synchronously (run in worker thread under timeout)."""
    from google import genai
    from google.genai import types

    client = genai.Client(api_key=api_key)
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
        fallback = build_deterministic_reply(
            user_question=user_question,
            language=language,
            air_quality=air_quality,
            weather=weather,
            decision=decision,
            user_context=user_context,
        )
        passed, _ = validate_ai_reply(fallback, air_quality)
        return fallback, docs, "deterministic-decision-engine", True, passed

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
            fallback = build_deterministic_reply(
                user_question=user_question,
                language=language,
                air_quality=air_quality,
                weather=weather,
                decision=decision,
                user_context=user_context,
            )
            return fallback, docs, "deterministic-safety-fallback", True, True
        return candidate, docs, settings.gemini_model, False, True
    except Exception as exc:
        logger.warning(
            "Gemini generation failed or timed out (%s); using deterministic fallback.",
            type(exc).__name__,
        )
        fallback = build_deterministic_reply(
            user_question=user_question,
            language=language,
            air_quality=air_quality,
            weather=weather,
            decision=decision,
            user_context=user_context,
        )
        passed, _ = validate_ai_reply(fallback, air_quality)
        return fallback, docs, "deterministic-fallback", True, passed
