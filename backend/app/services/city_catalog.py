"""Curated urban reference cities and spatial sub-zone offsets for map intelligence."""

import math
from typing import Dict, List, Optional

from app.schemas.common import LocationRef

CURATED_CITIES: List[LocationRef] = [
    LocationRef(
        id="delhi",
        name="New Delhi",
        country="India",
        region="Delhi NCR",
        latitude=28.6139,
        longitude=77.2090,
        timezone_name="Asia/Kolkata",
        population=16787941,
    ),
    LocationRef(
        id="gurugram",
        name="Gurugram",
        country="India",
        region="Haryana",
        latitude=28.4595,
        longitude=77.0266,
        timezone_name="Asia/Kolkata",
        population=1153000,
    ),
    LocationRef(
        id="noida",
        name="Noida",
        country="India",
        region="Uttar Pradesh",
        latitude=28.5355,
        longitude=77.3910,
        timezone_name="Asia/Kolkata",
        population=642381,
    ),
    LocationRef(
        id="lucknow",
        name="Lucknow",
        country="India",
        region="Uttar Pradesh",
        latitude=26.8467,
        longitude=80.9462,
        timezone_name="Asia/Kolkata",
        population=2817105,
    ),
    LocationRef(
        id="kolkata",
        name="Kolkata",
        country="India",
        region="West Bengal",
        latitude=22.5726,
        longitude=88.3639,
        timezone_name="Asia/Kolkata",
        population=4496694,
    ),
    LocationRef(
        id="mumbai",
        name="Mumbai",
        country="India",
        region="Maharashtra",
        latitude=19.0760,
        longitude=72.8777,
        timezone_name="Asia/Kolkata",
        population=12442373,
    ),
    LocationRef(
        id="hyderabad",
        name="Hyderabad",
        country="India",
        region="Telangana",
        latitude=17.3850,
        longitude=78.4867,
        timezone_name="Asia/Kolkata",
        population=6809970,
    ),
    LocationRef(
        id="bengaluru",
        name="Bengaluru",
        country="India",
        region="Karnataka",
        latitude=12.9716,
        longitude=77.5946,
        timezone_name="Asia/Kolkata",
        population=8443675,
    ),
    LocationRef(
        id="pune",
        name="Pune",
        country="India",
        region="Maharashtra",
        latitude=18.5204,
        longitude=73.8567,
        timezone_name="Asia/Kolkata",
        population=3124458,
    ),
    LocationRef(
        id="ho-chi-minh",
        name="Ho Chi Minh City",
        country="Vietnam",
        region="Southeast",
        latitude=10.8231,
        longitude=106.6297,
        timezone_name="Asia/Ho_Chi_Minh",
        population=9077158,
    ),
    LocationRef(
        id="beijing",
        name="Beijing",
        country="China",
        region="Beijing",
        latitude=39.9042,
        longitude=116.4074,
        timezone_name="Asia/Shanghai",
        population=21893095,
    ),
    LocationRef(
        id="bucharest",
        name="Bucharest",
        country="Romania",
        region="Bucharest",
        latitude=44.4268,
        longitude=26.1025,
        timezone_name="Europe/Bucharest",
        population=1716983,
    ),
    LocationRef(
        id="london",
        name="London",
        country="United Kingdom",
        region="Greater London",
        latitude=51.5072,
        longitude=-0.1276,
        timezone_name="Europe/London",
        population=8982000,
    ),
    LocationRef(
        id="los-angeles",
        name="Los Angeles",
        country="United States",
        region="California",
        latitude=34.0522,
        longitude=-118.2437,
        timezone_name="America/Los_Angeles",
        population=3898747,
    ),
]

CITY_BY_ID: Dict[str, LocationRef] = {city.id: city for city in CURATED_CITIES}

SPATIAL_ZONE_OFFSETS = [
    ("central", "City Center Grid", 0.0, 0.0),
    ("north", "North Corridor", 0.06, 0.01),
    ("east", "East Urban Zone", 0.01, 0.07),
    ("south", "South Residential Belt", -0.06, -0.01),
    ("west", "West Arterial Zone", -0.01, -0.07),
]


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Compute great-circle distance between two coordinates in kilometers."""
    radius_km = 6371.0
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)
    a = (
        math.sin(d_lat / 2) ** 2
        + math.cos(math.radians(lat1))
        * math.cos(math.radians(lat2))
        * math.sin(d_lon / 2) ** 2
    )
    return round(radius_km * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def find_nearest_curated_city(
    latitude: float, longitude: float, max_distance_km: float = 35.0
) -> Optional[LocationRef]:
    """Return nearest curated city within max_distance_km, or None."""
    best_city: Optional[LocationRef] = None
    best_dist = max_distance_km
    for city in CURATED_CITIES:
        dist = haversine_km(latitude, longitude, city.latitude, city.longitude)
        if dist <= best_dist:
            best_dist = dist
            best_city = city
    return best_city
