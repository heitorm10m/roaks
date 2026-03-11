"""Numerical regression tests for implemented circular plate cases."""

from __future__ import annotations

import math

import numpy as np
import pytest

from roark_plates.catalog import CATALOG
from roark_plates.core.exceptions import ValidationError
from roark_plates.core.models import BoundaryCondition, BoundaryKind, CaseInputs, Geometry, Load, Material
from tests.benchmarks import CIRCULAR_CASE_BENCHMARKS, CircularCaseBenchmark


def make_inputs(benchmark: CircularCaseBenchmark) -> CaseInputs:
    return CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(
            q=benchmark.q,
            q_max=benchmark.q_max,
            foundation_modulus=benchmark.foundation_modulus,
            point_load=benchmark.point_load,
            contact_radius=benchmark.contact_radius,
            load_start_radius=benchmark.load_start_radius,
        ),
        boundary_condition=BoundaryCondition(
            kind=benchmark.boundary_kind,
            description=benchmark.boundary_kind.value,
        ),
        n_points=benchmark.n_points,
    )


@pytest.mark.parametrize("benchmark", CIRCULAR_CASE_BENCHMARKS, ids=lambda item: item.case_id)
def test_circular_case_numerical_regression(benchmark: CircularCaseBenchmark) -> None:
    results = CATALOG.get(benchmark.case_id).solve(make_inputs(benchmark))

    assert math.isclose(
        results.flexural_rigidity,
        benchmark.flexural_rigidity,
        rel_tol=1.0e-12,
        abs_tol=1.0e-12,
    )
    assert math.isclose(
        results.max_deflection,
        benchmark.max_deflection,
        rel_tol=1.0e-10,
        abs_tol=1.0e-12,
    )
    assert math.isclose(
        results.max_bending_deflection,
        benchmark.max_bending_deflection,
        rel_tol=1.0e-10,
        abs_tol=1.0e-12,
    )
    if benchmark.max_shear_deflection is None:
        assert results.max_shear_deflection is None
    else:
        assert results.max_shear_deflection is not None
        assert math.isclose(
            results.max_shear_deflection,
            benchmark.max_shear_deflection,
            rel_tol=1.0e-10,
            abs_tol=1.0e-12,
        )
    assert results.max_total_deflection == pytest.approx(results.max_deflection, rel=1.0e-12)

    moment_values = getattr(results, benchmark.moment_field)
    stress_values = getattr(results, benchmark.stress_field)
    assert math.isclose(
        float(moment_values[benchmark.moment_index]),
        benchmark.moment_value,
        rel_tol=1.0e-10,
        abs_tol=1.0e-12,
    )
    assert math.isclose(
        float(stress_values[benchmark.stress_index]),
        benchmark.stress_value,
        rel_tol=1.0e-10,
        abs_tol=1.0e-9,
    )

    assert results.radial_coordinate.shape == (benchmark.n_points,)
    assert results.bending_deflection.shape == results.radial_coordinate.shape
    assert results.total_deflection.shape == results.radial_coordinate.shape
    assert results.deflection.shape == results.radial_coordinate.shape
    if results.slope is not None:
        assert results.slope.shape == results.radial_coordinate.shape
    if results.bending_slope is not None:
        assert results.bending_slope.shape == results.radial_coordinate.shape
    if results.shear_slope is not None:
        assert results.shear_slope.shape == results.radial_coordinate.shape
    if results.total_slope is not None:
        assert results.total_slope.shape == results.radial_coordinate.shape
    if results.shear_deflection is not None:
        assert results.shear_deflection.shape == results.radial_coordinate.shape
    assert results.radial_moment.shape == results.radial_coordinate.shape
    assert results.circumferential_moment.shape == results.radial_coordinate.shape
    if results.shear_force is not None:
        assert results.shear_force.shape == results.radial_coordinate.shape
    assert results.radial_stress.shape == results.radial_coordinate.shape
    assert results.circumferential_stress.shape == results.radial_coordinate.shape

    assert results.radial_coordinate[0] == pytest.approx(0.0, abs=1.0e-12)
    assert results.radial_coordinate[-1] == pytest.approx(0.50, abs=1.0e-12)
    assert np.all(np.diff(results.radial_coordinate) > 0.0)
    assert np.all(results.deflection >= -1.0e-15)
    assert np.all(np.diff(results.deflection) <= 1.0e-12)
    assert results.deflection == pytest.approx(results.total_deflection, rel=1.0e-12, abs=1.0e-12)
    assert results.max_deflection == pytest.approx(float(np.max(results.deflection)), rel=1.0e-12)
    assert results.deflection[-1] == pytest.approx(0.0, abs=1.0e-12)
    assert results.max_stress_abs > 0.0
    if results.shear_deflection is None:
        assert results.total_deflection == pytest.approx(
            results.bending_deflection,
            rel=1.0e-12,
            abs=1.0e-12,
        )
    else:
        assert np.all(results.shear_deflection >= -1.0e-15)
        assert results.total_deflection == pytest.approx(
            results.bending_deflection + results.shear_deflection,
            rel=1.0e-12,
            abs=1.0e-12,
        )
        assert results.max_total_deflection > results.max_bending_deflection
    if benchmark.equivalent_contact_radius is not None:
        assert results.equivalent_contact_radius == pytest.approx(
            benchmark.equivalent_contact_radius,
            rel=1.0e-10,
            abs=1.0e-12,
        )
    if benchmark.edge_shear is not None:
        assert results.shear_force is not None
        assert float(results.shear_force[-1]) == pytest.approx(
            benchmark.edge_shear,
            rel=1.0e-10,
            abs=1.0e-12,
        )
    if benchmark.foundation_modulus is None:
        assert results.foundation_reaction is None
        assert results.applied_load_profile is None
        assert results.effective_resultant_load_profile is None
        assert results.iteration_count is None
        assert results.convergence_metric is None
    else:
        assert results.foundation_reaction is not None
        assert results.applied_load_profile is not None
        assert results.effective_resultant_load_profile is not None
        assert results.iteration_count is not None
        assert results.convergence_metric is not None
        assert results.foundation_reaction.shape == results.radial_coordinate.shape
        assert results.applied_load_profile.shape == results.radial_coordinate.shape
        assert results.effective_resultant_load_profile.shape == results.radial_coordinate.shape
        assert results.iteration_count == benchmark.iteration_count
        assert results.convergence_metric <= benchmark.convergence_metric_max
        assert results.effective_resultant_load_profile == pytest.approx(
            results.applied_load_profile + results.foundation_reaction,
            rel=1.0e-12,
            abs=1.0e-12,
        )


def test_clamped_case_retains_expected_moment_sign_change() -> None:
    benchmark = next(item for item in CIRCULAR_CASE_BENCHMARKS if item.case_id == "plate.circular.uniform_clamped")
    results = CATALOG.get(benchmark.case_id).solve(make_inputs(benchmark))

    assert results.radial_moment[0] > 0.0
    assert results.radial_moment[-1] < 0.0


def test_simply_supported_case_retains_zero_edge_radial_moment() -> None:
    benchmark = next(item for item in CIRCULAR_CASE_BENCHMARKS if item.case_id == "plate.circular.uniform_ss")
    results = CATALOG.get(benchmark.case_id).solve(make_inputs(benchmark))

    assert results.radial_moment[-1] == pytest.approx(0.0, abs=1.0e-12)


def test_equivalent_radius_warning_is_emitted_for_regularized_point_load_case() -> None:
    benchmark = next(item for item in CIRCULAR_CASE_BENCHMARKS if item.case_id == "plate.circular.central_load_ss")
    results = CATALOG.get(benchmark.case_id).solve(make_inputs(benchmark))

    assert results.equivalent_contact_radius is not None
    assert any("equivalent radius" in warning.lower() for warning in results.warnings)


def test_physical_contact_radius_is_used_directly_when_ro_is_large_enough() -> None:
    case = CATALOG.get("plate.circular.central_load_clamped")
    inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(point_load=1_000.0, contact_radius=0.010),
        boundary_condition=BoundaryCondition(kind=BoundaryKind.CLAMPED, description=BoundaryKind.CLAMPED.value),
        n_points=401,
    )

    results = case.solve(inputs)

    assert results.equivalent_contact_radius == pytest.approx(0.010, abs=1.0e-12)
    assert not any("equivalent radius" in warning.lower() for warning in results.warnings)


@pytest.mark.parametrize(
    "case_id",
    (
        "plate.circular.uniform_ss",
        "plate.circular.uniform_clamped",
        "plate.circular.linear_pressure_ss",
        "plate.circular.linear_pressure_clamped",
        "plate.circular.parabolic_pressure_ss",
        "plate.circular.parabolic_pressure_clamped",
        "plate.circular.annular_uniform_ss",
        "plate.circular.annular_uniform_clamped",
        "plate.circular.annular_linear_ss",
        "plate.circular.annular_linear_clamped",
        "plate.circular.annular_parabolic_ss",
        "plate.circular.annular_parabolic_clamped",
        "plate.circular.foundation_uniform_ss",
        "plate.circular.foundation_uniform_clamped",
    ),
)
def test_supported_shear_cases_return_slope_shear_and_total_deflection(case_id: str) -> None:
    benchmark = next(item for item in CIRCULAR_CASE_BENCHMARKS if item.case_id == case_id)
    results = CATALOG.get(case_id).solve(make_inputs(benchmark))

    assert results.metadata.shear_correction_implemented is True
    assert results.shear_deflection is not None
    assert results.total_deflection is not None
    assert results.slope is not None
    assert results.shear_force is not None
    assert results.slope.shape == results.radial_coordinate.shape
    assert results.shear_force.shape == results.radial_coordinate.shape
    assert results.shear_deflection.shape == results.radial_coordinate.shape
    assert results.shear_force[0] == pytest.approx(0.0, abs=1.0e-12)
    assert results.deflection[-1] == pytest.approx(0.0, abs=1.0e-12)
    assert np.all(results.shear_deflection >= -1.0e-15)
    assert results.total_deflection == pytest.approx(
        results.bending_deflection + results.shear_deflection,
        rel=1.0e-12,
        abs=1.0e-12,
    )


@pytest.mark.parametrize(
    "case_id",
    (
        "plate.circular.central_load_ss",
        "plate.circular.central_load_clamped",
    ),
)
def test_central_load_cases_keep_shear_correction_pending(case_id: str) -> None:
    benchmark = next(item for item in CIRCULAR_CASE_BENCHMARKS if item.case_id == case_id)
    results = CATALOG.get(case_id).solve(make_inputs(benchmark))

    assert results.metadata.shear_correction_implemented is False
    assert results.shear_deflection is None
    assert results.max_shear_deflection is None
    assert results.total_deflection == pytest.approx(
        results.bending_deflection,
        rel=1.0e-12,
        abs=1.0e-12,
    )


def test_annular_cases_recover_full_plate_cases_when_ro_is_zero() -> None:
    comparison_pairs = (
        ("plate.circular.annular_uniform_ss", "plate.circular.uniform_ss", "q"),
        ("plate.circular.annular_uniform_clamped", "plate.circular.uniform_clamped", "q"),
        ("plate.circular.annular_linear_ss", "plate.circular.linear_pressure_ss", "q_max"),
        ("plate.circular.annular_linear_clamped", "plate.circular.linear_pressure_clamped", "q_max"),
        ("plate.circular.annular_parabolic_ss", "plate.circular.parabolic_pressure_ss", "q_max"),
        ("plate.circular.annular_parabolic_clamped", "plate.circular.parabolic_pressure_clamped", "q_max"),
    )

    for annular_case_id, base_case_id, base_load_field in comparison_pairs:
        annular_case = CATALOG.get(annular_case_id)
        base_case = CATALOG.get(base_case_id)
        annular_inputs = CaseInputs(
            material=Material(E=210.0e9, nu=0.30),
            geometry=Geometry(radius=0.50, thickness=0.010),
            load=Load(q_max=5_000.0, load_start_radius=0.0),
            boundary_condition=BoundaryCondition(
                kind=annular_case.boundary_kind,
                description=annular_case.boundary_kind.value,
            ),
            n_points=401,
        )
        base_load = Load(q=5_000.0) if base_load_field == "q" else Load(q_max=5_000.0)
        base_inputs = CaseInputs(
            material=Material(E=210.0e9, nu=0.30),
            geometry=Geometry(radius=0.50, thickness=0.010),
            load=base_load,
            boundary_condition=BoundaryCondition(
                kind=base_case.boundary_kind,
                description=base_case.boundary_kind.value,
            ),
            n_points=401,
        )

        annular_results = annular_case.solve(annular_inputs)
        base_results = base_case.solve(base_inputs)

        assert annular_results.deflection == pytest.approx(base_results.deflection, rel=1.0e-12, abs=1.0e-12)
        assert annular_results.radial_moment == pytest.approx(base_results.radial_moment, rel=1.0e-12, abs=1.0e-12)
        assert annular_results.circumferential_moment == pytest.approx(
            base_results.circumferential_moment,
            rel=1.0e-12,
            abs=1.0e-12,
        )


@pytest.mark.parametrize(
    ("foundation_case_id", "base_case_id", "boundary_kind"),
    (
        ("plate.circular.foundation_uniform_ss", "plate.circular.uniform_ss", BoundaryKind.SIMPLY_SUPPORTED),
        ("plate.circular.foundation_uniform_clamped", "plate.circular.uniform_clamped", BoundaryKind.CLAMPED),
    ),
)
def test_foundation_cases_recover_base_uniform_case_when_kf_is_zero(
    foundation_case_id: str,
    base_case_id: str,
    boundary_kind: BoundaryKind,
) -> None:
    foundation_case = CATALOG.get(foundation_case_id)
    base_case = CATALOG.get(base_case_id)
    foundation_inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=5_000.0, foundation_modulus=0.0),
        boundary_condition=BoundaryCondition(kind=boundary_kind, description=boundary_kind.value),
        n_points=401,
    )
    base_inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=5_000.0),
        boundary_condition=BoundaryCondition(kind=boundary_kind, description=boundary_kind.value),
        n_points=401,
    )

    foundation_results = foundation_case.solve(foundation_inputs)
    base_results = base_case.solve(base_inputs)

    assert foundation_results.deflection == pytest.approx(base_results.deflection, rel=1.0e-12, abs=1.0e-12)
    assert foundation_results.radial_moment == pytest.approx(
        base_results.radial_moment,
        rel=1.0e-12,
        abs=1.0e-12,
    )
    assert foundation_results.circumferential_moment == pytest.approx(
        base_results.circumferential_moment,
        rel=1.0e-12,
        abs=1.0e-12,
    )
    assert foundation_results.foundation_reaction is not None
    assert np.allclose(foundation_results.foundation_reaction, 0.0, atol=1.0e-15)
    assert foundation_results.iteration_count == 1
    assert foundation_results.convergence_metric == pytest.approx(0.0, abs=1.0e-15)


@pytest.mark.parametrize(
    ("foundation_case_id", "boundary_kind"),
    (
        ("plate.circular.foundation_uniform_ss", BoundaryKind.SIMPLY_SUPPORTED),
        ("plate.circular.foundation_uniform_clamped", BoundaryKind.CLAMPED),
    ),
)
def test_foundation_stiffness_reduces_maximum_deflection(
    foundation_case_id: str,
    boundary_kind: BoundaryKind,
) -> None:
    case = CATALOG.get(foundation_case_id)
    soft_inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=5_000.0, foundation_modulus=0.0),
        boundary_condition=BoundaryCondition(kind=boundary_kind, description=boundary_kind.value),
        n_points=401,
    )
    stiff_inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q=5_000.0, foundation_modulus=1.0e6),
        boundary_condition=BoundaryCondition(kind=boundary_kind, description=boundary_kind.value),
        n_points=401,
    )

    soft_results = case.solve(soft_inputs)
    stiff_results = case.solve(stiff_inputs)

    assert stiff_results.max_total_deflection < soft_results.max_total_deflection


@pytest.mark.parametrize(
    "foundation_case_id",
    (
        "plate.circular.foundation_uniform_ss",
        "plate.circular.foundation_uniform_clamped",
    ),
)
def test_foundation_reaction_opposes_deflection_in_global_work_sense(foundation_case_id: str) -> None:
    benchmark = next(item for item in CIRCULAR_CASE_BENCHMARKS if item.case_id == foundation_case_id)
    results = CATALOG.get(foundation_case_id).solve(make_inputs(benchmark))

    assert results.foundation_reaction is not None
    assert results.total_deflection is not None
    weighted_work = np.trapezoid(
        results.foundation_reaction * results.total_deflection * results.radial_coordinate,
        results.radial_coordinate,
    )
    assert weighted_work <= 1.0e-12


def test_annular_cases_reject_ro_equal_to_plate_radius() -> None:
    case = CATALOG.get("plate.circular.annular_uniform_ss")
    inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q_max=5_000.0, load_start_radius=0.50),
        boundary_condition=BoundaryCondition(kind=BoundaryKind.SIMPLY_SUPPORTED, description="simply_supported"),
        n_points=401,
    )

    with pytest.raises(ValidationError):
        case.solve(inputs)


def test_annular_cases_warn_when_loaded_width_is_nearly_degenerate() -> None:
    case = CATALOG.get("plate.circular.annular_linear_clamped")
    inputs = CaseInputs(
        material=Material(E=210.0e9, nu=0.30),
        geometry=Geometry(radius=0.50, thickness=0.010),
        load=Load(q_max=5_000.0, load_start_radius=0.49),
        boundary_condition=BoundaryCondition(kind=BoundaryKind.CLAMPED, description="clamped"),
        n_points=401,
    )

    results = case.solve(inputs)

    assert any("loaded annulus width" in warning.lower() for warning in results.warnings)
