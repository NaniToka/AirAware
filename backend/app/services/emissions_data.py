"""Documented transport emission factors and sustainable lifestyle alternatives catalog."""

from typing import Dict, List

from app.schemas.lifestyle import SustainableAlternativeCard

# Emission factors expressed in kg CO2e per passenger-km (pkm).
# Primary references: UK DESNZ / DEFRA 2024 Greenhouse Gas Conversion Factors &
# WRI India / IPCC Sixth Assessment passenger transport benchmarks.
TRANSPORT_EMISSION_FACTORS: Dict[str, Dict[str, object]] = {
    "petrol_car_solo": {
        "label": "Solo Petrol Car (Average)",
        "kg_co2e_per_pkm": 0.170,
        "source": "UK DESNZ / DEFRA 2024 Conversion Factors (Average Petrol Car)",
        "boundary": "Tank-to-wheel tailpipe CO2e per passenger-km (single occupant)",
        "occupancy_assumption": "1.0 passenger per vehicle",
    },
    "diesel_car_solo": {
        "label": "Solo Diesel Car (Average)",
        "kg_co2e_per_pkm": 0.168,
        "source": "UK DESNZ / DEFRA 2024 Conversion Factors (Average Diesel Car)",
        "boundary": "Tank-to-wheel tailpipe CO2e per passenger-km (single occupant)",
        "occupancy_assumption": "1.0 passenger per vehicle",
    },
    "two_wheeler_petrol": {
        "label": "Petrol Two-Wheeler / Scooter",
        "kg_co2e_per_pkm": 0.083,
        "source": "UK DESNZ / WRI India Urban Mobility Benchmark (Medium Motorbike <=125-500cc)",
        "boundary": "Tailpipe CO2e per passenger-km (single rider)",
        "occupancy_assumption": "1.0 rider per vehicle",
    },
    "carpool_3_people": {
        "label": "Carpool (3 Occupants in Petrol Car)",
        "kg_co2e_per_pkm": 0.057,
        "source": "Derived from DEFRA 2024 Petrol Car factor divided by 3 occupants",
        "boundary": "Shared tailpipe CO2e allocated equally across 3 riders",
        "occupancy_assumption": "3.0 occupants per vehicle",
    },
    "electric_car": {
        "label": "Battery Electric Car (Grid Average)",
        "kg_co2e_per_pkm": 0.047,
        "source": "UK DESNZ / IEA Grid-Adjusted EV Lifecycle Operational Benchmark",
        "boundary": "Electricity generation + charging loss CO2e per passenger-km (zero tailpipe exhaust)",
        "occupancy_assumption": "1.0 passenger per vehicle; varies by local grid carbon intensity",
    },
    "public_bus": {
        "label": "Public City Bus",
        "kg_co2e_per_pkm": 0.082,
        "source": "UK DESNZ 2024 Local Bus Average / Urban Transit Benchmark",
        "boundary": "Operational CO2e per passenger-km at typical urban load factor",
        "occupancy_assumption": "Average urban bus load factor",
    },
    "metro_rail": {
        "label": "Urban Metro / Light Rail",
        "kg_co2e_per_pkm": 0.029,
        "source": "UK DESNZ 2024 Light Rail & Tram / Urban Electric Metro Benchmark",
        "boundary": "Traction electricity CO2e per passenger-km (zero street-level tailpipe exhaust)",
        "occupancy_assumption": "Standard urban metro occupancy",
    },
    "e_bike": {
        "label": "Electric Bicycle / E-Scooter",
        "kg_co2e_per_pkm": 0.006,
        "source": "European Cyclists' Federation / IPCC Operational Charging Estimate",
        "boundary": "Battery charging electricity CO2e per km (zero tailpipe exhaust)",
        "occupancy_assumption": "1.0 rider",
    },
    "bicycle": {
        "label": "Bicycle (Non-motorized)",
        "kg_co2e_per_pkm": 0.000,
        "source": "Zero direct fuel/electricity tailpipe emissions",
        "boundary": "Direct operational tailpipe emissions = 0 kg CO2e/km",
        "occupancy_assumption": "1.0 rider; suitable when ambient AQI allows safe outdoor exertion",
    },
    "walking": {
        "label": "Walking",
        "kg_co2e_per_pkm": 0.000,
        "source": "Zero direct fuel/electricity tailpipe emissions",
        "boundary": "Direct operational tailpipe emissions = 0 kg CO2e/km",
        "occupancy_assumption": "Short neighborhood trips when outdoor air quality permits",
    },
    "remote_work": {
        "label": "Remote Work / Study Day (No Commute)",
        "kg_co2e_per_pkm": 0.000,
        "source": "Avoided commute travel distance",
        "boundary": "Avoided transport tailpipe emissions (excludes incremental home heating/cooling)",
        "occupancy_assumption": "Zero commute kilometers traveled",
    },
}


SUSTAINABLE_ALTERNATIVES_CATALOG: List[SustainableAlternativeCard] = [
    SustainableAlternativeCard(
        id="alt-metro-bus",
        domain="transport",
        title="Shift Solo Commutes to Metro or Electric Bus",
        description="Enclosed public transit lowers per-passenger CO₂e emissions and shields commuters from open roadside diesel exhaust during winter smog.",
        cost_level="Low cost",
        estimated_benefit_note="Up to 52–83% lower per-km CO₂e vs solo petrol car depending on bus vs metro.",
        best_when="Daily office or college commutes along transit corridors, especially when AQI > 100.",
        assumptions="Based on DEFRA 2024 operational passenger-km emission factors; excludes first/last-mile walking.",
    ),
    SustainableAlternativeCard(
        id="alt-carpool",
        domain="transport",
        title="3-Person Neighborhood or Campus Carpool",
        description="Sharing a single vehicle across three colleagues or students cuts per-person fuel cost and cold-start emissions by roughly two-thirds.",
        cost_level="Saves money",
        estimated_benefit_note="~66% lower CO₂e per passenger-km compared to driving alone.",
        best_when="Suburban or outer-ring routes without frequent metro/bus connections.",
        assumptions="Divides solo petrol car factor (0.170 kg CO₂e/km) evenly across 3 occupants.",
    ),
    SustainableAlternativeCard(
        id="alt-trip-chaining",
        domain="transport",
        title="Trip Chaining & Remote Participation",
        description="Combine grocery, pharmacy, and school pickups into one warm-engine loop or attend optional meetings remotely during severe haze.",
        cost_level="Free",
        estimated_benefit_note="Eliminates cold-start catalytic converter inefficiency on short <3 km trips.",
        best_when="Severe winter smog days (AQI > 200) or multi-stop household errands.",
        assumptions="Cold engines emit disproportionately higher NOx/VOCs in the first few kilometers.",
    ),
    SustainableAlternativeCard(
        id="alt-clean-cooking",
        domain="household",
        title="Efficient Induction / Pressure-Cooker Batching",
        description="Use lids, pressure cookers, and induction or well-tuned LPG burners with active exhaust ventilation to cut both fuel use and indoor PM2.5.",
        cost_level="Low cost",
        estimated_benefit_note="Shortens cooking duration by 30–50%, reducing indoor particulate & NO₂ buildup.",
        best_when="Daily family cooking, especially when outdoor smog keeps windows shut.",
        assumptions="Lower cooking time reduces total combustion fumes released into indoor air.",
    ),
    SustainableAlternativeCard(
        id="alt-zero-burning",
        domain="household",
        title="Avoid Leaf, Trash, and Charcoal Burning",
        description="Compost dry garden leaves and segregate dry waste instead of open burning, which releases intense localized PM2.5 and toxic PAHs.",
        cost_level="Free",
        estimated_benefit_note="Eliminates acute neighborhood smoke plumes during stagnant winter nights.",
        best_when="Cool, low-wind evenings when smoke stays trapped near ground level.",
        assumptions="Open biomass burning produces uncontrolled particulate spikes compared to municipal composting.",
    ),
    SustainableAlternativeCard(
        id="alt-community-clean-air",
        domain="community",
        title="School & Resident Clean-Air Carpool / No-Idling Zones",
        description="Organize parent carpool circles and engine-off pickup zones outside schools and clinics so children breathe less tailpipe exhaust.",
        cost_level="Free (Community)",
        estimated_benefit_note="Reduces idling exhaust directly where children wait during morning drop-off.",
        best_when="Neighborhood schools, RWA complexes, and college campuses.",
        assumptions="Combines behavioral anti-idling policy with shared pickup trips.",
    ),
]
