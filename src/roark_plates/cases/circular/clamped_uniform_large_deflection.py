"""Circular plate with uniform load and large deflection, fixed edge interpreted as fixed but not held."""

from __future__ import annotations

from roark_plates.cases.base import PlateCase
from roark_plates.cases.circular.common import (
    CIRCULAR_LARGE_DEFLECTION_OUTPUT_FIELDS,
    CIRCULAR_LARGE_DEFLECTION_REQUIRED_INPUTS,
    build_circular_case_metadata,
)
from roark_plates.core.formulas import (
    LARGE_DEFLECTION_DEFAULT_MAX_ITERATIONS,
    LARGE_DEFLECTION_DEFAULT_TOLERANCE,
    compute_flexural_rigidity,
    solve_large_deflection_uniform_circular_plate,
)
from roark_plates.core.models import BoundaryKind, CaseInputs, ResultSummaryRow


class CircularUniformClampedLargeDeflectionCase(PlateCase):
    """Scalar large-deflection solver for the documented fixed-but-not-held uniform-load case."""

    boundary_kind = BoundaryKind.CLAMPED
    required_load_fields = ("q",)
    metadata = build_circular_case_metadata(
        case_id="plate.circular.uniform_clamped_large_deflection",
        title="Circular plate, uniform load, fixed edge, large deflection",
        boundary_condition="fixed edge (interpreted as fixed but not held)",
        boundary_note="Boundary interpreted in 11.11 as fixed but not held, with no edge tension.",
        loading_type="uniform load over full plate, large deflection / diaphragm stress",
        source_reference=(
            "Roark Chapter 11.11 family for the fixed-but-not-held circular plate under uniform pressure "
            "over the full plate, mapped to the runtime clamped large-deflection case."
        ),
        solver_module="roark_plates.cases.circular.clamped_uniform_large_deflection",
        documentation_file="docs/roark/circular/PL-CIRC-018.md",
        reference_table="pending",
        reference_notes=(
            "Exact edition, table, and page freeze pending. Runtime interprets the large-deflection clamped "
            "case as the documented fixed-but-not-held (no edge tension) relation."
        ),
        required_inputs=CIRCULAR_LARGE_DEFLECTION_REQUIRED_INPUTS,
        output_fields=CIRCULAR_LARGE_DEFLECTION_OUTPUT_FIELDS,
        extra_assumptions=(
            "This runtime case is aligned to the fixed-but-not-held 11.11 relation, not to a fixed-and-held edge-tension case.",
            "Large-deflection solver does not replace the linear small-deflection clamped case.",
            "Output is restricted to maximum quantities and solver-convergence metadata; no spatial field is exposed in this phase.",
            "Shear correction is not applied in the 11.11 scalar maximum relation.",
        ),
        shear_correction_implemented=False,
    )

    def solve(self, inputs: CaseInputs):
        self.validate(inputs)

        a = inputs.geometry.radius
        t = inputs.geometry.thickness
        E = inputs.material.E
        nu = inputs.material.nu
        q = inputs.load.q
        D = compute_flexural_rigidity(E=E, thickness=t, nu=nu)

        solution = solve_large_deflection_uniform_circular_plate(
            radius=a,
            thickness=t,
            elastic_modulus=E,
            poisson_ratio=nu,
            pressure=q,
            simply_supported=False,
            tolerance=LARGE_DEFLECTION_DEFAULT_TOLERANCE,
            max_iterations=LARGE_DEFLECTION_DEFAULT_MAX_ITERATIONS,
        )

        load_parameter = abs(q) * a**4 / (E * t**4)
        linear_reference_y_over_t = load_parameter / (5.33 / (1.0 - nu**2))
        linear_reference_deflection = linear_reference_y_over_t * t

        extra_rows = (
            ResultSummaryRow(
                "y / t",
                solution.y_over_t,
                "-",
                "Maximum deflection-to-thickness ratio obtained from the 11.11 scalar relation.",
            ),
            ResultSummaryRow(
                "Linear-reference max deflection",
                linear_reference_deflection,
                "m",
                "Small-deflection reference obtained from the linear term of the 11.11 relation.",
            ),
            ResultSummaryRow(
                "Bending stress component",
                solution.bending_stress_component,
                "Pa",
                "Linear-in-y/t stress contribution at the governing location.",
            ),
            ResultSummaryRow(
                "Diaphragm stress component",
                solution.diaphragm_stress_component,
                "Pa",
                "Quadratic-in-y/t diaphragm-stress contribution at the governing location.",
            ),
            ResultSummaryRow(
                "Solver iterations",
                float(solution.iterations),
                "-",
                "Iterations used by the scalar nonlinear root solver.",
            ),
            ResultSummaryRow(
                "Final residual",
                solution.residual,
                "-",
                "Absolute residual of the scalar nonlinear relation at the accepted solution.",
            ),
        )

        warnings: list[str] = []
        if linear_reference_y_over_t > 0.5:
            warnings.append(
                "Linear reference y/t exceeds 0.5, indicating that the small-deflection model is clearly outside its preferred regime."
            )
        if linear_reference_y_over_t < 0.2 and abs(solution.max_deflection - linear_reference_deflection) / max(
            abs(linear_reference_deflection),
            1.0e-15,
        ) < 0.05:
            warnings.append(
                "Large-deflection correction differs by less than 5% from the linear reference; the linear solver remains dominant for this load level."
            )
        if not solution.converged:
            warnings.append(
                "Large-deflection scalar solver did not satisfy the target residual before reaching the iteration limit."
            )
        if q < 0.0:
            warnings.append(
                "Negative q reverses the sign convention of the deflection; stress magnitudes are still reported as positive maxima."
            )

        return self._build_max_only_results(
            inputs=inputs,
            flexural_rigidity=D,
            max_total_deflection=abs(solution.max_deflection),
            max_stress_abs=solution.max_stress,
            extra_summary_rows=extra_rows,
            extra_warnings=tuple(warnings),
            y_over_t=solution.y_over_t,
            solver_method="scalar newton-bisection hybrid",
            residual=solution.residual,
            converged=solution.converged,
            iteration_count=solution.iterations,
            convergence_metric=solution.residual,
            bending_stress_component=solution.bending_stress_component,
            diaphragm_stress_component=solution.diaphragm_stress_component,
            governing_stress_location=solution.governing_stress_location,
        )
