"""Circular plate with annular uniform pressure and simply supported edge."""

from __future__ import annotations

from roark_plates.cases.base import PlateCase
from roark_plates.cases.circular.common import (
    CIRCULAR_ANNULAR_EDGE_PRESSURE_REQUIRED_INPUTS,
    CIRCULAR_NONUNIFORM_OUTPUT_FIELDS,
    build_circular_case_metadata,
    solve_annular_axisymmetric_pressure,
)
from roark_plates.core.models import BoundaryKind, CaseInputs


class CircularAnnularUniformSimplySupportedCase(PlateCase):
    """Solid circular plate loaded uniformly only on the outer annulus ro <= r <= a."""

    boundary_kind = BoundaryKind.SIMPLY_SUPPORTED
    required_load_fields = ("q_max", "load_start_radius")
    metadata = build_circular_case_metadata(
        case_id="plate.circular.annular_uniform_ss",
        title="Circular plate, annular uniform pressure, simply supported edge",
        boundary_condition="simply supported edge",
        boundary_note="Simply supported boundary at r = a.",
        loading_type="uniform pressure applied only from ro to a",
        source_reference=(
            "Roark Chapter 11 / Table 11.2 family for solid circular plates under uniform pressure "
            "applied over the outer annulus ro <= r <= a, simply supported edge."
        ),
        solver_module="roark_plates.cases.circular.simply_supported_annular_uniform",
        documentation_file="docs/roark/circular/PL-CIRC-009.md",
        reference_table="Table 11.2",
        reference_notes=(
            "Exact edition and page range pending. Runtime implementation treats ro as the radius where "
            "the loaded annulus begins on an otherwise solid circular plate."
        ),
        required_inputs=CIRCULAR_ANNULAR_EDGE_PRESSURE_REQUIRED_INPUTS,
        output_fields=CIRCULAR_NONUNIFORM_OUTPUT_FIELDS,
        shear_correction_implemented=True,
        extra_assumptions=(
            "Uniform pressure q_max applied only over the annulus ro <= r <= a.",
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
            profile_kind="uniform",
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
