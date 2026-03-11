"""Application-layer tests."""

from __future__ import annotations

from roark_plates.application import (
    build_case_inputs,
    build_case_view,
    build_result_view,
    get_case,
    list_exposed_cases,
    solve_case,
)
from roark_plates.catalog import CATALOG


def test_list_exposed_cases_returns_only_ui_cases() -> None:
    cases = list_exposed_cases(CATALOG)

    assert cases
    assert all(case.metadata.implemented for case in cases)
    assert all(case.metadata.exposed_in_ui for case in cases)


def test_application_builds_inputs_without_using_streamlit_types() -> None:
    case = get_case("plate.circular.central_load_ss", CATALOG)
    inputs = build_case_inputs(
        case,
        radius=0.5,
        thickness=0.01,
        elastic_modulus=210.0e9,
        poisson_ratio=0.30,
        radial_samples=401,
        total_load=1000.0,
        contact_radius=0.0,
    )

    assert inputs.geometry.radius == 0.5
    assert inputs.load.point_load == 1000.0
    assert inputs.load.contact_radius == 0.0


def test_application_result_view_wraps_standardized_output() -> None:
    case = get_case("plate.circular.uniform_ss", CATALOG)
    inputs = build_case_inputs(
        case,
        radius=0.5,
        thickness=0.01,
        elastic_modulus=210.0e9,
        poisson_ratio=0.30,
        radial_samples=401,
        uniform_pressure=5000.0,
    )
    result_view = build_result_view(case, solve_case(case, inputs))
    case_view = build_case_view(case)

    assert case_view.case_id == "plate.circular.uniform_ss"
    assert case_view.documentation_file.endswith("PL-CIRC-001.md")
    assert len(result_view.metrics) == 4
    assert result_view.summary_rows
    assert "deflection" in result_view.plots


def test_application_builds_qmax_inputs_for_nonuniform_pressure_case() -> None:
    case = get_case("plate.circular.linear_pressure_ss", CATALOG)
    inputs = build_case_inputs(
        case,
        radius=0.5,
        thickness=0.01,
        elastic_modulus=210.0e9,
        poisson_ratio=0.30,
        radial_samples=401,
        maximum_edge_pressure=5000.0,
    )

    assert inputs.load.q_max == 5000.0
    assert inputs.load.q is None


def test_application_builds_annular_ro_inputs() -> None:
    case = get_case("plate.circular.annular_uniform_ss", CATALOG)
    inputs = build_case_inputs(
        case,
        radius=0.5,
        thickness=0.01,
        elastic_modulus=210.0e9,
        poisson_ratio=0.30,
        radial_samples=401,
        maximum_edge_pressure=5000.0,
        load_start_radius=0.2,
    )

    assert inputs.load.q_max == 5000.0
    assert inputs.load.load_start_radius == 0.2


def test_application_builds_foundation_inputs() -> None:
    case = get_case("plate.circular.foundation_uniform_ss", CATALOG)
    inputs = build_case_inputs(
        case,
        radius=0.5,
        thickness=0.01,
        elastic_modulus=210.0e9,
        poisson_ratio=0.30,
        radial_samples=401,
        uniform_pressure=5000.0,
        foundation_modulus=1.0e6,
    )

    assert inputs.load.q == 5000.0
    assert inputs.load.foundation_modulus == 1.0e6


def test_application_result_view_supports_max_only_large_deflection_cases() -> None:
    case = get_case("plate.circular.uniform_ss_large_deflection", CATALOG)
    inputs = build_case_inputs(
        case,
        radius=0.5,
        thickness=0.01,
        elastic_modulus=210.0e9,
        poisson_ratio=0.30,
        radial_samples=401,
        uniform_pressure=50_000.0,
    )

    result_view = build_result_view(case, solve_case(case, inputs))

    assert len(result_view.metrics) == 4
    assert result_view.raw_results.y_over_t is not None
    assert "deflection" in result_view.plots
    assert "moments_stresses" in result_view.plots
