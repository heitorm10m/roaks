"""Tests for core formulas and validation."""

from __future__ import annotations

import math

import pytest

from roark_plates.core.exceptions import ValidationError
from roark_plates.core.formulas import compute_flexural_rigidity
from roark_plates.core.models import BoundaryCondition, BoundaryKind, CaseInputs, Geometry, Load, Material
from roark_plates.core.units import validate_plate_formula_dimensions
from roark_plates.core.validation import validate_case_inputs


def make_inputs() -> CaseInputs:
    return CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=5_000.0),
        boundary_condition=BoundaryCondition(
            kind=BoundaryKind.SIMPLY_SUPPORTED,
            description="simply supported edge",
        ),
        n_points=301,
    )


def test_plate_dimensions_and_flexural_rigidity_formula() -> None:
    validate_plate_formula_dimensions()
    D = compute_flexural_rigidity(E=210.0e9, thickness=0.010, nu=0.30)
    expected = 210.0e9 * 0.010**3 / (12.0 * (1.0 - 0.30**2))
    assert math.isclose(D, expected)


def test_invalid_inputs_raise_validation_error() -> None:
    invalid_inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.70),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=5_000.0),
        boundary_condition=BoundaryCondition(
            kind=BoundaryKind.SIMPLY_SUPPORTED,
            description="simply supported edge",
        ),
        n_points=301,
    )
    with pytest.raises(ValidationError):
        validate_case_inputs(invalid_inputs, expected_boundary=BoundaryKind.SIMPLY_SUPPORTED)
