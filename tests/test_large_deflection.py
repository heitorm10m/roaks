"""Regression and behavior tests for the controlled 11.11 large-deflection cases."""

from __future__ import annotations

import math

import pytest

from roark_plates.catalog import CATALOG
from roark_plates.core.models import BoundaryCondition, BoundaryKind, CaseInputs, Geometry, Load, Material
from tests.benchmarks import LARGE_DEFLECTION_BENCHMARKS, LargeDeflectionCaseBenchmark


def make_large_deflection_inputs(benchmark: LargeDeflectionCaseBenchmark) -> CaseInputs:
    return CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=benchmark.q),
        boundary_condition=BoundaryCondition(
            kind=benchmark.boundary_kind,
            description=benchmark.boundary_kind.value,
        ),
        n_points=benchmark.n_points,
    )


@pytest.mark.parametrize("benchmark", LARGE_DEFLECTION_BENCHMARKS, ids=lambda item: item.case_id)
def test_large_deflection_numerical_regression(benchmark: LargeDeflectionCaseBenchmark) -> None:
    results = CATALOG.get(benchmark.case_id).solve(make_large_deflection_inputs(benchmark))

    assert math.isclose(results.flexural_rigidity, benchmark.flexural_rigidity, rel_tol=1.0e-12, abs_tol=1.0e-12)
    assert results.y_over_t == pytest.approx(benchmark.y_over_t, rel=1.0e-10, abs=1.0e-12)
    assert results.max_total_deflection == pytest.approx(benchmark.max_deflection, rel=1.0e-10, abs=1.0e-12)
    assert results.max_stress_abs == pytest.approx(benchmark.max_stress, rel=1.0e-10, abs=1.0e-8)
    assert results.bending_stress_component == pytest.approx(
        benchmark.bending_stress_component,
        rel=1.0e-10,
        abs=1.0e-8,
    )
    assert results.diaphragm_stress_component == pytest.approx(
        benchmark.diaphragm_stress_component,
        rel=1.0e-10,
        abs=1.0e-8,
    )
    assert results.governing_stress_location == benchmark.governing_stress_location
    assert results.iteration_count == benchmark.iterations
    assert results.residual is not None
    assert results.residual <= benchmark.residual_max
    assert results.converged is True
    assert results.solver_method == "scalar newton-bisection hybrid"


@pytest.mark.parametrize(
    ("large_case_id", "linear_case_id", "boundary_kind"),
    (
        ("plate.circular.uniform_ss_large_deflection", "plate.circular.uniform_ss", BoundaryKind.SIMPLY_SUPPORTED),
        ("plate.circular.uniform_clamped_large_deflection", "plate.circular.uniform_clamped", BoundaryKind.CLAMPED),
    ),
)
def test_large_deflection_cases_share_inputs_but_do_not_replace_linear_cases(
    large_case_id: str,
    linear_case_id: str,
    boundary_kind: BoundaryKind,
) -> None:
    large_case = CATALOG.get(large_case_id)
    linear_case = CATALOG.get(linear_case_id)
    large_inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=50_000.0),
        boundary_condition=BoundaryCondition(kind=boundary_kind, description=boundary_kind.value),
        n_points=401,
    )
    linear_inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=50_000.0),
        boundary_condition=BoundaryCondition(kind=boundary_kind, description=boundary_kind.value),
        n_points=401,
    )

    large_results = large_case.solve(large_inputs)
    linear_results = linear_case.solve(linear_inputs)

    assert large_results.radial_coordinate is None
    assert linear_results.radial_coordinate is not None
    assert large_results.max_total_deflection <= linear_results.max_total_deflection
    assert large_results.metadata.case_id != linear_results.metadata.case_id


@pytest.mark.parametrize(
    "case_id",
    (
        "plate.circular.uniform_ss_large_deflection",
        "plate.circular.uniform_clamped_large_deflection",
    ),
)
def test_large_deflection_response_increases_with_load(case_id: str) -> None:
    case = CATALOG.get(case_id)
    low_inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=5_000.0),
        boundary_condition=BoundaryCondition(kind=case.boundary_kind, description=case.boundary_kind.value),
        n_points=401,
    )
    high_inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=100_000.0),
        boundary_condition=BoundaryCondition(kind=case.boundary_kind, description=case.boundary_kind.value),
        n_points=401,
    )

    low_results = case.solve(low_inputs)
    high_results = case.solve(high_inputs)

    assert high_results.y_over_t is not None and low_results.y_over_t is not None
    assert high_results.y_over_t > low_results.y_over_t
    assert high_results.max_total_deflection > low_results.max_total_deflection
    assert high_results.max_stress_abs > low_results.max_stress_abs


def test_clamped_large_deflection_case_reports_fixed_but_not_held_interpretation() -> None:
    case = CATALOG.get("plate.circular.uniform_clamped_large_deflection")
    results = case.solve(
        CaseInputs(
            material=Material(E=210.0e9, nu=0.30),
            geometry=Geometry(radius=0.50, thickness=0.010),
            load=Load(q=50_000.0),
            boundary_condition=BoundaryCondition(kind=BoundaryKind.CLAMPED, description=BoundaryKind.CLAMPED.value),
            n_points=401,
        )
    )

    assert "fixed but not held" in " ".join(results.assumptions).lower()
    assert results.governing_stress_location in {"center", "edge"}


def test_large_deflection_case_warns_when_nonlinear_correction_is_small() -> None:
    case = CATALOG.get("plate.circular.uniform_ss_large_deflection")
    results = case.solve(
        CaseInputs(
            material=Material(E=210.0e9, nu=0.30),
            geometry=Geometry(radius=0.50, thickness=0.010),
            load=Load(q=5_000.0),
            boundary_condition=BoundaryCondition(
                kind=BoundaryKind.SIMPLY_SUPPORTED,
                description=BoundaryKind.SIMPLY_SUPPORTED.value,
            ),
            n_points=401,
        )
    )

    assert any("linear solver remains dominant" in warning.lower() for warning in results.warnings)
