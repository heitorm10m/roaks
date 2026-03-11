"""Circular plate with annular parabolically increasing pressure and simply supported edge."""

from __future__ import annotations

from roark_plates.cases.base import PlateCase
from roark_plates.cases.circular.common import (
    CIRCULAR_ANNULAR_EDGE_PRESSURE_REQUIRED_INPUTS,
    CIRCULAR_NONUNIFORM_OUTPUT_FIELDS,
    build_circular_case_metadata,
    solve_annular_axisymmetric_pressure,
)
from roark_plates.core.models import BoundaryKind, CaseInputs


class CircularAnnularParabolicSimplySupportedCase(PlateCase):
    """Solid circular plate with q(r)=q_max((r-ro)/(a-ro))^2 over ro <= r <= a."""

    boundary_kind = BoundaryKind.SIMPLY_SUPPORTED
    required_load_fields = ("q_max", "load_start_radius")
    metadata = build_circular_case_metadata(
        case_id="plate.circular.annular_parabolic_ss",
        title="Circular plate, annular parabolically increasing pressure, simply supported edge",
        boundary_condition="simply supported edge",
        boundary_note="Simply supported boundary at r = a.",
        loading_type="parabolically increasing pressure applied only from ro to a",
        source_reference=(
            "Roark Chapter 11 / Table 11.2 family for solid circular plates under pressure increasing "
            "parabolically from 0 at ro to q_max at a, simply supported edge."
        ),
        solver_module="roark_plates.cases.circular.simply_supported_annular_parabolic",
        documentation_file="docs/roark/circular/PL-CIRC-013.md",
        reference_table="Table 11.2",
        reference_notes=(
            "Exact edition and page range pending. Runtime implementation uses q(r) = q_max ((r - ro)/(a - ro))^2 "
            "on the loaded annulus."
        ),
        required_inputs=CIRCULAR_ANNULAR_EDGE_PRESSURE_REQUIRED_INPUTS,
        output_fields=CIRCULAR_NONUNIFORM_OUTPUT_FIELDS,
        shear_correction_implemented=True,
        extra_assumptions=(
            "Pressure law q(r) = q_max ((r - ro)/(a - ro))^2 for ro <= r <= a.",
        ),
    )

    def solve(self, inputs: CaseInputs):
        self.validate(inputs)
        (
            D,
            r,
            deflection,
            slope,
            radial_moment,
            circumferential_moment,
            shear_force,
            extra_rows,
            extra_warnings,
        ) = solve_annular_axisymmetric_pressure(
            inputs=inputs,
            boundary_kind=self.boundary_kind,
            profile_kind="parabolic",
        )

        return self._build_results(
            inputs=inputs,
            flexural_rigidity=D,
            radial_coordinate=r,
            deflection=deflection,
            slope=slope,
            radial_moment=radial_moment,
            circumferential_moment=circumferential_moment,
            shear_force=shear_force,
            extra_summary_rows=extra_rows,
            extra_warnings=extra_warnings,
        )
