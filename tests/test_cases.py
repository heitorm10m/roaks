"""Solver tests for the two MVP circular plate cases."""

from __future__ import annotations

import math

import numpy as np

from roark_plates.catalog import CATALOG
from roark_plates.core.models import BoundaryCondition, BoundaryKind, CaseInputs, Geometry, Load, Material


def make_inputs(boundary_kind: BoundaryKind) -> CaseInputs:
    return CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=5_000.0),
        boundary_condition=BoundaryCondition(kind=boundary_kind, description=boundary_kind.value),
        n_points=401,
    )


def test_simply_supported_case_runs_and_returns_expected_shapes() -> None:
    case = CATALOG.get("plate.circular.uniform_ss")
    results = case.solve(make_inputs(BoundaryKind.SIMPLY_SUPPORTED))

    assert isinstance(results.radial_coordinate, np.ndarray)
    assert isinstance(results.deflection, np.ndarray)
    assert results.radial_coordinate.shape == results.deflection.shape
    assert results.max_deflection > 0.0
    assert math.isclose(results.radial_moment[-1], 0.0, abs_tol=1e-12)


def test_clamped_case_runs_and_has_zero_edge_deflection() -> None:
    case = CATALOG.get("plate.circular.uniform_clamped")
    results = case.solve(make_inputs(BoundaryKind.CLAMPED))

    assert results.max_deflection > 0.0
    assert math.isclose(results.deflection[-1], 0.0, abs_tol=1e-12)
    assert isinstance(results.summary_table, tuple)


def test_simply_supported_is_more_flexible_than_clamped_for_same_inputs() -> None:
    ss_case = CATALOG.get("plate.circular.uniform_ss")
    clamped_case = CATALOG.get("plate.circular.uniform_clamped")

    ss_results = ss_case.solve(make_inputs(BoundaryKind.SIMPLY_SUPPORTED))
    clamped_results = clamped_case.solve(make_inputs(BoundaryKind.CLAMPED))

    assert ss_results.max_deflection > clamped_results.max_deflection
    assert ss_results.max_stress_abs > 0.0
    assert clamped_results.max_stress_abs > 0.0
