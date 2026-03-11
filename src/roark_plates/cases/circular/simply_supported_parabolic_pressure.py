"""Circular plate with parabolically increasing pressure and simply supported edge."""

from __future__ import annotations

from roark_plates.cases.base import PlateCase
from roark_plates.cases.circular.common import (
    CIRCULAR_EDGE_PRESSURE_REQUIRED_INPUTS,
    CIRCULAR_NONUNIFORM_OUTPUT_FIELDS,
    build_circular_case_metadata,
    solve_axisymmetric_polynomial_pressure,
)
from roark_plates.core.models import BoundaryKind, CaseInputs


class CircularParabolicPressureSimplySupportedCase(PlateCase):
    """Axisymmetric circular plate with q(r) = q_max * (r / a)^2 and a simply supported edge."""

    boundary_kind = BoundaryKind.SIMPLY_SUPPORTED
    required_load_fields = ("q_max",)
    metadata = build_circular_case_metadata(
        case_id="plate.circular.parabolic_pressure_ss",
        title="Circular plate, parabolically increasing pressure, simply supported edge",
        boundary_condition="simply supported edge",
        boundary_note="Simply supported boundary at r = a.",
        loading_type="parabolically increasing pressure from center to edge",
        source_reference=(
            "Roark Chapter 11 / Table 11.2 family for solid circular plates under axisymmetric "
            "pressure increasing parabolically from 0 at the center to q_max at the edge, simply "
            "supported edge; implemented for the solid-plate limit."
        ),
        solver_module="roark_plates.cases.circular.simply_supported_parabolic_pressure",
        documentation_file="docs/roark/circular/PL-CIRC-007.md",
        reference_table="Table 11.2",
        reference_notes=(
            "Exact edition and page range pending. Runtime implementation uses the solid circular "
            "plate interpretation with q(r) = q_max * (r / a)^2."
        ),
        required_inputs=CIRCULAR_EDGE_PRESSURE_REQUIRED_INPUTS,
        output_fields=CIRCULAR_NONUNIFORM_OUTPUT_FIELDS,
        shear_correction_implemented=True,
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
        ) = solve_axisymmetric_polynomial_pressure(
            inputs=inputs,
            boundary_kind=self.boundary_kind,
            exponent=2,
            profile_label="parabolically increasing",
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
