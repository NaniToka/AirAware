"""Tests for Environmental Impact Calculator units, formulas, and scope disclaimers."""

import pytest

from app.core.exceptions import ValidationDomainError
from app.schemas.lifestyle import ImpactCalculateRequest
from app.services.impact_calculator import (
    AQI_SCOPE_DISCLAIMER,
    calculate_transport_impact,
)


def test_emissions_calculation_units_and_difference():
    req = ImpactCalculateRequest(
        current_mode="petrol_car_solo",
        alternative_mode="metro_rail",
        distance_km=10.0,
        trips_per_week=10,
    )
    res = calculate_transport_impact(req)

    # 10 km * 0.170 kg/km = 1.70 kg per trip; metro: 10 * 0.029 = 0.29 kg
    assert res.current_option.estimated_emissions_kg_per_trip == pytest.approx(1.70, abs=0.001)
    assert res.alternative_option.estimated_emissions_kg_per_trip == pytest.approx(0.29, abs=0.001)
    assert res.savings_per_trip_kg == pytest.approx(1.41, abs=0.001)
    assert res.weekly_savings_kg == pytest.approx(14.1, abs=0.01)
    assert res.aqi_scope_disclaimer == AQI_SCOPE_DISCLAIMER
    assert len(res.assumptions) >= 3


def test_unsupported_transport_mode_raises_validation_error():
    req = ImpactCalculateRequest(
        current_mode="petrol_car_solo",
        alternative_mode="jetpack",
        distance_km=5.0,
    )
    with pytest.raises(ValidationDomainError):
        calculate_transport_impact(req)
