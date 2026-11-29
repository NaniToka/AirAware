"""Curated authoritative RAG knowledge base for environmental literacy and guidance."""

import re
from dataclasses import dataclass
from typing import List, Set

from app.schemas.user import KnowledgeSourceCitation


@dataclass(frozen=True)
class KnowledgeDocument:
    """Authoritative environmental reference entry with full provenance."""

    id: str
    title: str
    source: str
    published_or_updated: str
    jurisdiction: str
    applicable_standard: str
    reference_url: str
    keywords: Set[str]
    content: str

    def to_citation(self) -> KnowledgeSourceCitation:
        """Convert document metadata into an API citation schema."""
        return KnowledgeSourceCitation(
            id=self.id,
            title=self.title,
            source=self.source,
            published_or_updated=self.published_or_updated,
            jurisdiction=self.jurisdiction,
            applicable_standard=self.applicable_standard,
            reference_url=self.reference_url,
        )


KNOWLEDGE_CORPUS: List[KnowledgeDocument] = [
    KnowledgeDocument(
        id="who-aqg-2021-pm",
        title="WHO Global Air Quality Guidelines: PM2.5 and PM10",
        source="World Health Organization (WHO)",
        published_or_updated="2021-09-22",
        jurisdiction="Global",
        applicable_standard="WHO AQG 2021 (PM2.5 24h: 15 µg/m³; PM10 24h: 45 µg/m³)",
        reference_url="https://www.who.int/publications/i/item/9789240034228",
        keywords={"pm2.5", "pm25", "pm10", "particulate", "who", "guideline", "jog", "run", "exercise", "smog"},
        content=(
            "PM2.5 refers to fine inhalable particles 2.5 micrometers or smaller that penetrate deep into "
            "the lungs and bloodstream. The WHO 2021 24-hour guideline level is 15 µg/m³ for PM2.5 and "
            "45 µg/m³ for PM10. Vigorous outdoor exertion increases minute ventilation, raising inhaled particulate dose."
        ),
    ),
    KnowledgeDocument(
        id="us-epa-aqi-standards",
        title="US EPA Air Quality Index (AQI) Categories & Calculation Principles",
        source="U.S. Environmental Protection Agency (EPA)",
        published_or_updated="2024-05-06",
        jurisdiction="United States / Open-Meteo US AQI Scale",
        applicable_standard="US EPA AQI (0-50 Good, 51-100 Moderate, 101-150 USG, 151-200 Unhealthy, 201-300 Very Unhealthy, 301+ Hazardous)",
        reference_url="https://www.airnow.gov/aqi/aqi-basics/",
        keywords={"aqi", "standard", "us", "epa", "category", "unhealthy", "hazardous", "meaning", "today"},
        content=(
            "AQI scales are defined by pollutant-specific breakpoints and averaging intervals—not by averaging raw pollutant "
            "concentrations. India's CPCB National AQI and the US EPA AQI use different breakpoints and scales; never mix "
            "numbers across standards without stating which scale applies."
        ),
    ),
    KnowledgeDocument(
        id="cpcb-naqi-winter-smog",
        title="Winter Temperature Inversions and Urban Smog Accumulation",
        source="Central Pollution Control Board (CPCB) / Atmospheric Science Guidance",
        published_or_updated="2024-11-01",
        jurisdiction="India / Northern Urban Basins",
        applicable_standard="CPCB National Air Quality Index (NAQI) & Winter Smog Advisories",
        reference_url="https://cpcb.nic.in/National-Air-Quality-Index/",
        keywords={"winter", "smog", "inversion", "weather", "wind", "cold", "morning", "evening", "fog", "stagnation"},
        content=(
            "During cool winter nights and mornings, a shallow temperature inversion layer can form above the ground, "
            "trapping vehicle exhaust, construction dust, and biomass smoke near street level. Light wind speeds (<7-10 km/h) "
            "slow vertical mixing until midday solar warming raises the boundary layer."
        ),
    ),
    KnowledgeDocument(
        id="who-indoor-ventilation-cooking",
        title="Indoor Air Quality: Ventilation Timing, Cooking Fumes, and Filtration",
        source="WHO / US EPA Indoor Air Quality Guidance",
        published_or_updated="2024-03-15",
        jurisdiction="Global",
        applicable_standard="Residential Indoor Air Exposure Reduction Guidance",
        reference_url="https://www.epa.gov/indoor-air-quality-iaq",
        keywords={"indoor", "window", "windows", "ventilation", "purifier", "hepa", "cooking", "smoke", "dust", "incense", "home", "family"},
        content=(
            "Closing exterior windows slows outdoor PM2.5 infiltration during severe smog, but indoor activities—especially "
            "high-heat frying, gas combustion, smoking, and incense—also spike indoor PM2.5 and NO₂. Run kitchen exhaust fans, "
            "use damp mopping instead of dry sweeping, and run HEPA filtration when available. Without an indoor monitor, actual indoor PM2.5 is unmeasured."
        ),
    ),
    KnowledgeDocument(
        id="open-meteo-air-quality-docs",
        title="Open-Meteo Air Quality Model Data Provenance",
        source="Open-Meteo / Copernicus Atmosphere Monitoring Service (CAMS)",
        published_or_updated="2025-01-10",
        jurisdiction="Global",
        applicable_standard="Hourly Gridded Atmospheric Model Telemetry",
        reference_url="https://open-meteo.com/en/docs/air-quality-api",
        keywords={"source", "data", "station", "open-meteo", "accurate", "stale", "missing", "sensor"},
        content=(
            "Open-Meteo provides hourly gridded air-quality reanalysis and forecast data derived from CAMS and global atmospheric models. "
            "Grid-level values capture regional and urban trends well, though immediate curbside exhaust next to busy highways can be higher."
        ),
    ),
    KnowledgeDocument(
        id="defra-transport-emissions",
        title="Passenger Transport Greenhouse Gas Conversion Factors",
        source="UK DESNZ / DEFRA & IPCC Passenger Mobility Benchmarks",
        published_or_updated="2024-07-08",
        jurisdiction="International Reference Benchmark",
        applicable_standard="Distance × Emission Factor (kg CO2e per passenger-km)",
        reference_url="https://www.gov.uk/government/publications/greenhouse-gas-reporting-conversion-factors-2024",
        keywords={"commute", "transport", "bus", "metro", "car", "carpool", "emissions", "co2", "sustainable", "alternative", "cheap", "money"},
        content=(
            "Switching solo petrol car trips (approx. 0.170 kg CO2e/pkm) to urban metro rail (approx. 0.029 kg CO2e/pkm), public bus "
            "(approx. 0.082 kg CO2e/pkm), or a 3-person carpool (approx. 0.057 kg CO2e/pkm) reduces direct transport emissions. "
            "Individual commute shifts reduce personal emissions but do not directly reduce city-wide ambient AQI on their own."
        ),
    ),
    KnowledgeDocument(
        id="no2-o3-so2-co-basics",
        title="Gaseous Urban Pollutants: NO₂, O₃, SO₂, and CO Explained",
        source="WHO / US EPA Criteria Pollutant Reference",
        published_or_updated="2024-02-18",
        jurisdiction="Global",
        applicable_standard="WHO AQG 2021 (NO₂ 24h: 25 µg/m³; SO₂ 24h: 40 µg/m³; O₃ 8h: 100 µg/m³)",
        reference_url="https://www.who.int/news-room/fact-sheets/detail/ambient-(outdoor)-air-quality-and-health",
        keywords={"no2", "nitrogen", "ozone", "o3", "so2", "sulfur", "co", "carbon", "gas", "traffic"},
        content=(
            "Nitrogen dioxide (NO₂) comes mainly from road vehicle fuel combustion and spikes close to busy corridors. "
            "Ground-level ozone (O₃) forms in sunlight from precursor gases and peaks in warmer afternoons. "
            "Sulfur dioxide (SO₂) stems from industrial and power fuel combustion, while carbon monoxide (CO) reflects incomplete combustion."
        ),
    ),
]


def retrieve_knowledge(query: str, top_k: int = 3) -> List[KnowledgeDocument]:
    """Retrieve the most relevant authoritative knowledge entries for a user query."""
    tokens = set(re.findall(r"[a-z0-9\.]+", query.lower()))
    scored = []
    for doc in KNOWLEDGE_CORPUS:
        keyword_hits = len(tokens.intersection(doc.keywords))
        title_hits = sum(1 for tok in tokens if len(tok) > 2 and tok in doc.title.lower())
        score = keyword_hits * 3 + title_hits
        if score > 0:
            scored.append((score, doc))

    scored.sort(key=lambda item: item[0], reverse=True)
    selected = [doc for _, doc in scored[:top_k]]
    if not selected:
        return KNOWLEDGE_CORPUS[:top_k]
    return selected
