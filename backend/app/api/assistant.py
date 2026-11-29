"""Conversational GenAI assistant routes with strict session ownership."""

import asyncio
from datetime import datetime, timezone
from typing import Any, Dict, List

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import ensure_user_preferences, get_current_user
from app.core.database import get_db
from app.core.exceptions import AirAwareError
from app.core.security import assert_resource_owner
from app.models.db_models import ChatMessage, ChatSession, User
from app.schemas.common import SupportedLanguage
from app.schemas.user import AssistantChatRequest, AssistantChatResponse
from app.services.ai_prompts import format_reply_text
from app.services.ai_service import generate_grounded_assistant_reply
from app.services.air_quality import get_air_quality
from app.services.decision_engine import run_decision_engine
from app.services.locations import resolve_location
from app.services.trends import get_trends
from app.services.weather import get_weather

router = APIRouter(prefix="/assistant", tags=["assistant"])


@router.post("/chat", response_model=AssistantChatResponse)
async def chat_with_assistant(
    body: AssistantChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> AssistantChatResponse:
    """Answer a user question grounded in live telemetry, preferences, and RAG citations."""
    pref = ensure_user_preferences(db, current_user)
    pref_loc = pref.preferred_location or {}

    if body.session_id:
        session = db.get(ChatSession, body.session_id)
        if session is None:
            raise AirAwareError(
                "Chat session not found.",
                code="not_found",
                status_code=404,
            )
        assert_resource_owner(session.user_id, current_user.id)
    else:
        title_preview = body.message.strip()[:60]
        session = ChatSession(user_id=current_user.id, title=title_preview or "AirAware Chat")
        db.add(session)
        db.commit()
        db.refresh(session)

    lat = body.latitude if body.latitude is not None else pref_loc.get("latitude")
    lon = body.longitude if body.longitude is not None else pref_loc.get("longitude")
    loc_name = body.location_name or pref_loc.get("name")
    location = resolve_location(latitude=lat, longitude=lon, location_name=loc_name)

    lang = body.language
    if lang is None:
        try:
            lang = SupportedLanguage(current_user.preferred_language)
        except ValueError:
            lang = SupportedLanguage.EN

    aq, wx, trends = await asyncio.gather(
        get_air_quality(location, include_stations=False),
        get_weather(location),
        get_trends(location, hours=48),
    )

    user_context: Dict[str, Any] = {
        "persona": pref.persona,
        "commute_mode": pref.commute_mode,
        "commute_duration_minutes": pref.commute_duration_minutes,
        "work_schedule": pref.work_schedule,
        "intensity": (pref.activity_preferences or {}).get("intensity", "moderate"),
        "has_air_purifier": (pref.indoor_resources or {}).get("has_air_purifier", False),
        "cooking_smoke_level": (pref.indoor_resources or {}).get("cooking_smoke_level", "moderate"),
    }

    decision = run_decision_engine(aq, wx, user_context=user_context, trends=trends)
    structured_reply, docs, model_used, used_fallback, safety_passed = (
        await generate_grounded_assistant_reply(
            user_question=body.message.strip(),
            language=lang,
            air_quality=aq,
            weather=wx,
            decision=decision,
            user_context=user_context,
        )
    )
    formatted_text = format_reply_text(structured_reply)

    user_msg = ChatMessage(
        session_id=session.id,
        role="user",
        content=body.message.strip(),
    )
    assistant_msg = ChatMessage(
        session_id=session.id,
        role="assistant",
        content=formatted_text,
        structured_payload=structured_reply.model_dump(),
    )
    db.add(user_msg)
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return AssistantChatResponse(
        session_id=session.id,
        message_id=assistant_msg.id,
        language=lang,
        structured_reply=structured_reply,
        formatted_text=formatted_text,
        sources=[doc.to_citation() for doc in docs],
        decision_output=decision,
        model_used=model_used,
        used_fallback=used_fallback,
        safety_checks_passed=safety_passed,
        created_at=datetime.now(timezone.utc).isoformat(),
    )


@router.get("/sessions")
def list_chat_sessions(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> List[Dict[str, Any]]:
    """List chat sessions belonging solely to the authenticated user."""
    sessions = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.created_at.desc())
        .limit(25)
        .all()
    )
    return [
        {
            "id": s.id,
            "title": s.title,
            "created_at": s.created_at.isoformat(),
        }
        for s in sessions
    ]


@router.get("/sessions/{session_id}")
def get_chat_session_messages(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Dict[str, Any]:
    """Return message history for a session after verifying ownership."""
    session = db.get(ChatSession, session_id)
    if session is None:
        raise AirAwareError("Chat session not found.", code="not_found", status_code=404)
    assert_resource_owner(session.user_id, current_user.id)

    return {
        "id": session.id,
        "title": session.title,
        "created_at": session.created_at.isoformat(),
        "messages": [
            {
                "id": msg.id,
                "role": msg.role,
                "content": msg.content,
                "structured_payload": msg.structured_payload,
                "created_at": msg.created_at.isoformat(),
            }
            for msg in session.messages
        ],
    }
