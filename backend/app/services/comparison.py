"""Multi-city watchlist comparison service for regional environmental context."""

import asyncio
from typing import List, Optional

import httpx

from app.schemas.common import LocationRef
from app.schemas.environment import CityComparisonItem
from app.services.air_quality import get_air_quality
from app.services.city_catalog import CITY_BY_ID, CURATED_CITIES
from app.services.weather import get_weather


async def _fetch_city_row(
    city: LocationRef,
    client: Optional[httpx.AsyncClient] = None,
) -> CityComparisonItem:
    aq, wx = await asyncio.gather(
        get_air_quality(city, include_stations=False, client=client),
        get_weather(city, client=client),
    )
    pm25 = next((p.value for p in aq.pollutants if p.code == "pm2_5"), None)
    pm10 = next((p.value for p in aq.pollutants if p.code == "pm10"), None)
    return CityComparisonItem(
        location=city,
        aqi=aq.aqi,
        aqi_standard=aq.aqi_standard,
        aqi_category=aq.aqi_category,
        category_label=aq.category_label,
        pm25=pm25,
        pm10=pm10,
        temperature_c=wx.temperature_c,
        wind_speed_kmh=wx.wind_speed_kmh,
        status=aq.status,
        observation_timestamp=aq.observation_timestamp,
    )


async def compare_cities(
    city_ids: Optional[List[str]] = None,
    client: Optional[httpx.AsyncClient] = None,
) -> List[CityComparisonItem]:
    """Compare live air-quality and weather conditions across supported cities."""
    if city_ids:
        selected = [CITY_BY_ID[cid] for cid in city_ids if cid in CITY_BY_ID]
    else:
        selected = CURATED_CITIES[:7]
    if not selected:
        selected = CURATED_CITIES[:5]

    rows = await asyncio.gather(
        *[_fetch_city_row(city, client=client) for city in selected]
    )
    return list(rows)
