"""Circular plate with uniform load, simply supported edge, and Winkler foundation."""

from __future__ import annotations

from roark_plates.cases.base import PlateCase
from roark_plates.cases.circular.common import (
    CIRCULAR_FOUNDATION_OUTPUT_FIELDS,
    CIRCULAR_FOUNDATION_REQUIRED_INPUTS,
    build_circular_case_metadata,
    solve_uniform_plate_on_winkler_foundation,
)
from roark_plates.core.models import BoundaryKind, CaseInputs


class CircularFoundationUniformSimplySupportedCase(PlateCase):
    """Solid circular plate under uniform load on a Winkler foundation."""

    boundary_kind = BoundaryKind.SIMPLY_SUPPORTED
    required_load_fields = ("q", "foundation_modulus")
    metadata = build_circular_case_metadata(
        case_id="plate.circular.foundation_uniform_ss",
        title="Circular plate, uniform load, simply supported edge, Winkler foundation",
        boundary_condition="simply supported edge",
        boundary_note="Simply supported boundary at r = a.",
        loading_type="uniform load over full plate on elastic foundation",
        source_reference=(
            "Roark Chapter 11.6 spirit for circular plates on elastic foundations; runtime uses "
            "an iterative Winkler-reaction update projected onto the documented uniform/linear/parabolic "
            "axisymmetric load basis."
        ),
        solver_module="roark_plates.cases.circular.simply_supported_foundation_uniform",
        documentation_file="docs/roark/circular/PL-CIRC-015.md",
        reference_table="pending",
        reference_notes=(
            "Exact edition, table, and page range pending. Implementation uses a controlled iterative "
            "Winkler method rather than a general foundation solver."
        ),
        required_inputs=CIRCULAR_FOUNDATION_REQUIRED_INPUTS,
        output_fields=CIRCULAR_FOUNDATION_OUTPUT_FIELDS,
        extra_assumptions=(
            "Winkler foundation reaction q_f(r) = k_f w(r) opposes the plate deflection.",
            "Foundation reaction is projected onto the documented {uniform, linear, parabolic} full-plate basis at each iteration.",
        ),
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
            foundation_reaction,
            applied_load_profile,
            effective_resultant_load_profile,
            iteration_count,
            convergence_metric,
            extra_rows,
            extra_warnings,
        ) = solve_uniform_plate_on_winkler_foundation(
            inputs=inputs,
            boundary_kind=self.boundary_kind,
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
            applied_total_load=inputs.load.q * 3.141592653589793 * inputs.geometry.radius**2,
            foundation_reaction=foundation_reaction,
            applied_load_profile=applied_load_profile,
            effective_resultant_load_profile=effective_resultant_load_profile,
            iteration_count=iteration_count,
            convergence_metric=convergence_metric,
        )
