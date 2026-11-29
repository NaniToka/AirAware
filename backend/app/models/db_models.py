"""SQLAlchemy database models matching the AirAware AI relational schema."""

import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from sqlalchemy import (
    JSON,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def utcnow() -> datetime:
    """Return timezone-aware UTC timestamp."""
    return datetime.now(timezone.utc)


def new_uuid() -> str:
    """Generate a compact UUID string primary key."""
    return str(uuid.uuid4())


class User(Base):
    """Application user account or isolated anonymous workspace profile."""

    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    email: Mapped[Optional[str]] = mapped_column(String(255), unique=True, nullable=True)
    password_hash: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    display_name: Mapped[str] = mapped_column(String(120), default="Community Member")
    preferred_language: Mapped[str] = mapped_column(String(10), default="en")
    is_anonymous: Mapped[bool] = mapped_column(default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    preferences: Mapped[Optional["UserPreference"]] = relationship(
        back_populates="user",
        uselist=False,
        cascade="all, delete-orphan",
    )
    daily_plans: Mapped[List["DailyPlan"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    chat_sessions: Mapped[List["ChatSession"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )
    impact_estimates: Mapped[List["ImpactEstimate"]] = relationship(
        back_populates="user",
        cascade="all, delete-orphan",
    )


class UserPreference(Base):
    """Personalized lifestyle, commute, schedule, and indoor context preferences."""

    __tablename__ = "user_preferences"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), unique=True
    )
    preferred_location: Mapped[Dict[str, Any]] = mapped_column(
        JSON,
        default=lambda: {
            "id": "delhi",
            "name": "New Delhi",
            "country": "India",
            "latitude": 28.6139,
            "longitude": 77.209,
        },
    )
    persona: Mapped[str] = mapped_column(String(40), default="family")
    commute_mode: Mapped[str] = mapped_column(String(40), default="public_bus")
    commute_duration_minutes: Mapped[int] = mapped_column(Integer, default=35)
    work_schedule: Mapped[Dict[str, Any]] = mapped_column(
        JSON,
        default=lambda: {"start_hour": 9, "end_hour": 17, "days": "mon-fri"},
    )
    activity_preferences: Mapped[Dict[str, Any]] = mapped_column(
        JSON,
        default=lambda: {
            "outdoor_frequency": "daily",
            "preferred_window": "morning",
            "intensity": "moderate",
            "household_size": 3,
        },
    )
    indoor_resources: Mapped[Dict[str, Any]] = mapped_column(
        JSON,
        default=lambda: {
            "has_air_purifier": False,
            "has_kitchen_exhaust": True,
            "housing_type": "apartment",
            "can_control_windows": True,
            "cooking_smoke_level": "moderate",
            "uses_incense_or_candles": False,
        },
    )
    accessibility_preferences: Mapped[Dict[str, Any]] = mapped_column(
        JSON,
        default=lambda: {"simple_language": True, "high_contrast_charts": False},
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )

    user: Mapped["User"] = relationship(back_populates="preferences")


class Location(Base):
    """Supported or user-searched geographic location coordinates."""

    __tablename__ = "locations"

    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(120), index=True)
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    country: Mapped[str] = mapped_column(String(80))
    region: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    timezone_name: Mapped[str] = mapped_column(String(64), default="UTC")

    records: Mapped[List["AirQualityRecord"]] = relationship(
        back_populates="location",
        cascade="all, delete-orphan",
    )


class AirQualityRecord(Base):
    """Normalized historical or cached pollutant observation linked to source provenance."""

    __tablename__ = "air_quality_records"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    location_id: Mapped[str] = mapped_column(
        String(64), ForeignKey("locations.id", ondelete="CASCADE"), index=True
    )
    pollutant: Mapped[str] = mapped_column(String(32), index=True)
    concentration: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    unit: Mapped[str] = mapped_column(String(24))
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    source: Mapped[str] = mapped_column(String(100))
    source_reference: Mapped[str] = mapped_column(String(255))

    location: Mapped["Location"] = relationship(back_populates="records")


class DailyPlan(Base):
    """Persisted personalized daily exposure-reduction and low-emission routine."""

    __tablename__ = "daily_plans"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    plan_date: Mapped[str] = mapped_column(String(16), index=True)
    location_name: Mapped[str] = mapped_column(String(120))
    recommendations: Mapped[Dict[str, Any]] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="daily_plans")


class ChatSession(Base):
    """Conversational GenAI assistant session owned by a user."""

    __tablename__ = "chat_sessions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    title: Mapped[str] = mapped_column(String(120), default="AirAware Session")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="chat_sessions")
    messages: Mapped[List["ChatMessage"]] = relationship(
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="ChatMessage.created_at",
    )


class ChatMessage(Base):
    """Individual user or assistant turn within a chat session."""

    __tablename__ = "chat_messages"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    session_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("chat_sessions.id", ondelete="CASCADE"), index=True
    )
    role: Mapped[str] = mapped_column(String(16))
    content: Mapped[str] = mapped_column(Text)
    structured_payload: Mapped[Optional[Dict[str, Any]]] = mapped_column(
        JSON, nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    session: Mapped["ChatSession"] = relationship(back_populates="messages")


class ImpactEstimate(Base):
    """Saved sustainable transport emissions comparison calculation."""

    __tablename__ = "impact_estimates"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    transport_mode: Mapped[str] = mapped_column(String(64))
    alternative_mode: Mapped[str] = mapped_column(String(64))
    distance: Mapped[float] = mapped_column(Float)
    emission_factor: Mapped[float] = mapped_column(Float)
    estimated_emissions: Mapped[float] = mapped_column(Float)
    estimated_savings_kg: Mapped[float] = mapped_column(Float)
    assumptions: Mapped[Dict[str, Any]] = mapped_column(JSON)
    calculated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    user: Mapped["User"] = relationship(back_populates="impact_estimates")
