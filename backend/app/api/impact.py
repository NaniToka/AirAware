"""Sustainable Living alternatives and Environmental Impact Calculator routes."""

import uuid
from typing import List, Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_optional_user
from app.core.database import get_db
from app.models.db_models import ImpactEstimate, User
from app.schemas.lifestyle import (
    EmissionFactorInfo,
    ImpactCalculateRequest,
    ImpactCalculateResponse,
    SustainableAlternativeCard,
)
from app.services.impact_calculator import (
    calculate_transport_impact,
    list_emission_factors,
    list_sustainable_alternatives,
)

router = APIRouter(prefix="/impact", tags=["impact"])


@router.get("/factors", response_model=List[EmissionFactorInfo])
def get_emission_factors() -> List[EmissionFactorInfo]:
    """Return all supported transport modes and transparent emission factors."""
    return list_emission_factors()


@router.get("/alternatives", response_model=List[SustainableAlternativeCard])
def get_sustainable_alternatives(
    domain: Optional[str] = Query(default="all", max_length=32),
) -> List[SustainableAlternativeCard]:
    """List actionable transport, household, and community low-emission alternatives."""
    return list_sustainable_alternatives(domain=domain)


@router.post("/calculate", response_model=ImpactCalculateResponse)
def calculate_impact(
    body: ImpactCalculateRequest,
    user: Optional[User] = Depends(get_optional_user),
    db: Session = Depends(get_db),
) -> ImpactCalculateResponse:
    """Compare two travel options and optionally save the estimate for the active user."""
    estimate_id: Optional[str] = None
    result = calculate_transport_impact(body)

    if user is not None and body.save_estimate:
        estimate_id = str(uuid.uuid4())
        record = ImpactEstimate(
            id=estimate_id,
            user_id=user.id,
            transport_mode=body.current_mode,
            alternative_mode=body.alternative_mode,
            distance=body.distance_km,
            emission_factor=result.current_option.emission_factor_kg_per_km,
            estimated_emissions=result.current_option.estimated_emissions_kg_per_trip,
            estimated_savings_kg=result.savings_per_trip_kg,
            assumptions={
                "formula": result.formula,
                "assumptions": result.assumptions,
                "trips_per_week": body.trips_per_week,
            },
        )
        db.add(record)
        db.commit()
        result.saved_estimate_id = estimate_id

    return result


@router.get("/history")
def get_impact_history(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Retrieve saved emission comparison calculations for the authenticated user."""
    rows = (
        db.query(ImpactEstimate)
        .filter(ImpactEstimate.user_id == current_user.id)
        .order_by(ImpactEstimate.calculated_at.desc())
        .limit(20)
        .all()
    )
    return [
        {
            "id": row.id,
            "transport_mode": row.transport_mode,
            "alternative_mode": row.alternative_mode,
            "distance": row.distance,
            "emission_factor": row.emission_factor,
            "estimated_emissions": row.estimated_emissions,
            "estimated_savings_kg": row.estimated_savings_kg,
            "calculated_at": row.calculated_at.isoformat(),
        }
        for row in rows
    ]
