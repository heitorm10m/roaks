"""Thin application-layer services for case selection and execution."""

from __future__ import annotations

from roark_plates.catalog import CATALOG, CaseCatalog
from roark_plates.cases.base import PlateCase
from roark_plates.core.models import BoundaryCondition, CaseInputs, Geometry, Load, Material
from roark_plates.application.models import CaseView, ResultMetricView, ResultView


def list_exposed_cases(catalog: CaseCatalog = CATALOG) -> list[PlateCase]:
    """Returns the cases that the current application is allowed to expose."""

    return catalog.list_cases(implemented_only=True, exposed_only=True)


def get_case(case_id: str, catalog: CaseCatalog = CATALOG) -> PlateCase:
    """Returns one registered case by its catalog identifier."""

    return catalog.get(case_id)


def build_case_view(case: PlateCase) -> CaseView:
    """Builds UI-agnostic metadata for a selected case."""

    metadata = case.metadata
    return CaseView(
        case_id=metadata.case_id,
        title=metadata.title,
        documentation_file=metadata.documentation_file,
        reference=metadata.source_reference,
        assumptions=metadata.assumptions,
        required_inputs=metadata.required_inputs,
        documented=metadata.documented,
        implemented=metadata.implemented,
        verified=metadata.verified,
        exposed_in_ui=metadata.exposed_in_ui,
    )


def build_case_inputs(
    case: PlateCase,
    *,
    radius: float,
    thickness: float,
    elastic_modulus: float,
    poisson_ratio: float,
    radial_samples: int,
    uniform_pressure: float | None = None,
    maximum_edge_pressure: float | None = None,
    total_load: float | None = None,
    contact_radius: float | None = None,
    load_start_radius: float | None = None,
    foundation_modulus: float | None = None,
) -> CaseInputs:
    """Builds the standardized input object from primitive UI values."""

    return CaseInputs(
        material=Material(E=elastic_modulus, nu=poisson_ratio),
        geometry=Geometry(radius=radius, thickness=thickness),
        load=Load(
            q=uniform_pressure,
            q_max=maximum_edge_pressure,
            point_load=total_load,
            contact_radius=contact_radius,
            load_start_radius=load_start_radius,
            foundation_modulus=foundation_modulus,
        ),
        boundary_condition=BoundaryCondition(
            kind=case.boundary_kind,
            description=case.metadata.boundary_condition,
        ),
        n_points=radial_samples,
    )


def solve_case(case: PlateCase, inputs: CaseInputs) -> CaseResults:
    """Executes the selected solver with standardized inputs."""

    return case.solve(inputs)


def build_result_view(case: PlateCase, results: CaseResults) -> ResultView:
    """Builds a presentation-friendly result bundle from the standardized solver output."""

    if results.y_over_t is not None:
        metrics = (
            ResultMetricView("D [N*m]", f"{results.flexural_rigidity:.4e}"),
            ResultMetricView("y/t [-]", f"{results.y_over_t:.4e}"),
            ResultMetricView("w_max [m]", f"{results.max_total_deflection:.4e}"),
            ResultMetricView("max |sigma| [Pa]", f"{results.max_stress_abs:.4e}"),
        )
    else:
        moment_value = (
            f"{results.max_radial_moment_abs:.4e}"
            if results.max_radial_moment_abs is not None
            else "-"
        )
        metrics = (
            ResultMetricView("D [N*m]", f"{results.flexural_rigidity:.4e}"),
            ResultMetricView("w_total,max [m]", f"{results.max_total_deflection:.4e}"),
            ResultMetricView("max |M_r| [N]", moment_value),
            ResultMetricView("max |sigma| [Pa]", f"{results.max_stress_abs:.4e}"),
        )
    summary_rows = tuple(
        {
            "label": row.label,
            "value": row.value,
            "unit": row.unit,
            "description": row.description,
        }
        for row in results.summary_table
    )
    return ResultView(
        raw_results=results,
        metrics=metrics,
        summary_rows=summary_rows,
        warnings=results.warnings,
        plots=case.build_plots(results),
    )
