"""Transparent Environmental Impact Calculator using explicit emission factors."""

from typing import List, Optional

from app.core.exceptions import ValidationDomainError
from app.schemas.lifestyle import (
    EmissionFactorInfo,
    ImpactCalculateRequest,
    ImpactCalculateResponse,
    SustainableAlternativeCard,
    TransportOptionResult,
)
from app.services.emissions_data import (
    SUSTAINABLE_ALTERNATIVES_CATALOG,
    TRANSPORT_EMISSION_FACTORS,
)

WEEKS_PER_YEAR = 52

AQI_SCOPE_DISCLAIMER = (
    "Scope & AQI note: These figures estimate direct operational CO2e savings from your travel "
    "choice using Distance × Emission factor. Individual trip changes lower your personal carbon "
    "footprint and local tailpipe contribution over time, but a single user's commute shift does "
    "not measurably change city-wide ambient AQI on its own."
)


def list_emission_factors() -> List[EmissionFactorInfo]:
    """Return all supported transport modes with transparent source metadata."""
    return [
        EmissionFactorInfo(
            mode=mode,
            label=str(meta["label"]),
            kg_co2e_per_pkm=float(meta["kg_co2e_per_pkm"]),
            source=str(meta["source"]),
            assumptions={
                "boundary": str(meta["boundary"]),
                "occupancy": str(meta["occupancy_assumption"]),
            },
        )
        for mode, meta in TRANSPORT_EMISSION_FACTORS.items()
    ]


def list_sustainable_alternatives(
    domain: Optional[str] = None,
) -> List[SustainableAlternativeCard]:
    """Return actionable sustainable alternatives filtered optionally by domain."""
    if not domain or domain == "all":
        return SUSTAINABLE_ALTERNATIVES_CATALOG
    return [item for item in SUSTAINABLE_ALTERNATIVES_CATALOG if item.domain == domain]


def _compute_option(
    mode: str, distance_km: float, trips_per_week: int
) -> TransportOptionResult:
    meta = TRANSPORT_EMISSION_FACTORS.get(mode)
    if meta is None:
        supported = ", ".join(TRANSPORT_EMISSION_FACTORS.keys())
        raise ValidationDomainError(
            f"Unsupported transport mode '{mode}'. Supported modes: {supported}",
            details={"mode": mode},
        )
    factor = float(meta["kg_co2e_per_pkm"])
    per_trip = round(distance_km * factor, 3)
    weekly = round(per_trip * trips_per_week, 2)
    annual = round(weekly * WEEKS_PER_YEAR, 1)
    return TransportOptionResult(
        mode=mode,
        label=str(meta["label"]),
        distance_km=round(distance_km, 2),
        emission_factor_kg_per_km=factor,
        estimated_emissions_kg_per_trip=per_trip,
        weekly_emissions_kg=weekly,
        annual_emissions_kg=annual,
        factor_source=str(meta["source"]),
        boundary_note=str(meta["boundary"]),
    )


def calculate_transport_impact(
    req: ImpactCalculateRequest,
    saved_estimate_id: Optional[str] = None,
) -> ImpactCalculateResponse:
    """Compute transparent emissions comparison using Estimated emissions = Distance × Emission factor."""
    current = _compute_option(req.current_mode, req.distance_km, req.trips_per_week)
    alternative = _compute_option(
        req.alternative_mode, req.distance_km, req.trips_per_week
    )

    savings_per_trip = round(
        current.estimated_emissions_kg_per_trip
        - alternative.estimated_emissions_kg_per_trip,
        3,
    )
    weekly_savings = round(current.weekly_emissions_kg - alternative.weekly_emissions_kg, 2)
    annual_savings = round(current.annual_emissions_kg - alternative.annual_emissions_kg, 1)

    if current.estimated_emissions_kg_per_trip > 0:
        pct = round(
            (savings_per_trip / current.estimated_emissions_kg_per_trip) * 100.0, 1
        )
    else:
        pct = 0.0

    assumptions = [
        f"Consistent trip distance of {req.distance_km:.1f} km applied to both options across {req.trips_per_week} trips/week ({WEEKS_PER_YEAR} weeks/year).",
        f"{current.label}: {current.emission_factor_kg_per_km:.3f} kg CO2e/passenger-km ({current.factor_source}).",
        f"{alternative.label}: {alternative.emission_factor_kg_per_km:.3f} kg CO2e/passenger-km ({alternative.factor_source}).",
        "Operational emissions factors represent average fleet/grid conditions; vehicle age, congestion, and local power mix alter real values.",
    ]

    tips = [
        "Combine short multi-stop errands into a single trip to avoid cold-start emission spikes.",
        "When ambient AQI exceeds 150, prefer enclosed electric metro/bus over open cycling or two-wheelers for personal exposure protection.",
    ]
    if savings_per_trip < 0:
        tips.insert(
            0,
            "Note: Your chosen alternative has a higher CO2e factor per passenger-km than your current mode; consider metro, carpool, or e-bike for lower emissions.",
        )

    return ImpactCalculateResponse(
        formula="Estimated emissions (kg CO2e) = Distance (km) × Emission factor (kg CO2e / passenger-km)",
        current_option=current,
        alternative_option=alternative,
        savings_per_trip_kg=savings_per_trip,
        weekly_savings_kg=weekly_savings,
        annual_savings_kg=annual_savings,
        percent_reduction=pct,
        assumptions=assumptions,
        aqi_scope_disclaimer=AQI_SCOPE_DISCLAIMER,
        sustainable_tips=tips,
        ai_explanation=None,
        saved_estimate_id=saved_estimate_id,
    )
