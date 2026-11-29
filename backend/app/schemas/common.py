"""Shared enums, coordinate validation, and provenance schemas."""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class DataStatus(str, Enum):
    """Freshness and availability classification for environmental readings."""

    CURRENT = "current"
    DELAYED = "delayed"
    STALE = "stale"
    UNAVAILABLE = "unavailable"
    ESTIMATED = "estimated"


class AqiCategory(str, Enum):
    """Standardized air quality severity classification."""

    GOOD = "good"
    MODERATE = "moderate"
    SENSITIVE = "sensitive"
    POOR = "poor"
    VERY_POOR = "very_poor"
    SEVERE = "severe"
    UNKNOWN = "unknown"


class SupportedLanguage(str, Enum):
    """Supported conversational and UI output languages."""

    EN = "en"
    HI = "hi"
    TE = "te"


class LocationRef(BaseModel):
    """Validated geographic location descriptor."""

    id: str = Field(default="custom", max_length=80)
    name: str = Field(..., min_length=1, max_length=120)
    country: str = Field(default="", max_length=80)
    region: Optional[str] = Field(default=None, max_length=120)
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    timezone_name: str = Field(default="UTC", max_length=64)
    population: Optional[int] = Field(default=None, ge=0)


class StationReading(BaseModel):
    """Nearby monitoring zone or spatial grid reference point."""

    station_id: str
    name: str
    latitude: float = Field(..., ge=-90.0, le=90.0)
    longitude: float = Field(..., ge=-180.0, le=180.0)
    us_aqi: Optional[int] = None
    pm25: Optional[float] = None
    category: AqiCategory = AqiCategory.UNKNOWN
    source_type: str = "model_grid_zone"
    distance_km: Optional[float] = None
