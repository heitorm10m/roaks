"""Circular plate with uniform load and simply supported edge."""

from __future__ import annotations

import numpy as np

from roark_plates.cases.base import PlateCase
from roark_plates.cases.circular.common import (
    CIRCULAR_SHEAR_CORRECTED_OUTPUT_FIELDS,
    build_circular_case_metadata,
)
from roark_plates.core.formulas import compute_flexural_rigidity
from roark_plates.core.models import BoundaryKind, CaseInputs


class CircularUniformSimplySupportedCase(PlateCase):
    """Closed-form solver for the simply supported circular plate benchmark."""

    boundary_kind = BoundaryKind.SIMPLY_SUPPORTED
    required_load_fields = ("q",)
    metadata = build_circular_case_metadata(
        case_id="plate.circular.uniform_ss",
        title="Circular plate, uniform load, simply supported edge",
        boundary_condition="simply supported edge",
        boundary_note="Simply supported boundary at r = a.",
        source_reference=(
            "Roark plates chapter, circular plate under uniformly distributed load with simply "
            "supported edge; "
            "cross-checked against classical axisymmetric plate theory."
        ),
        output_fields=CIRCULAR_SHEAR_CORRECTED_OUTPUT_FIELDS,
        shear_correction_implemented=True,
        solver_module="roark_plates.cases.circular.simply_supported_uniform",
        documentation_file="docs/roark/circular/PL-CIRC-001.md",
    )

    def solve(self, inputs: CaseInputs):
        self.validate(inputs)

        a = inputs.geometry.radius
        t = inputs.geometry.thickness
        E = inputs.material.E
        nu = inputs.material.nu
        q = inputs.load.q
        D = compute_flexural_rigidity(E=E, thickness=t, nu=nu)

        r = np.linspace(0.0, a, inputs.n_points, dtype=float)
        rho = r / a

        deflection = (
            q
            * a**4
            / (64.0 * D * (1.0 + nu))
            * ((1.0 + nu) * rho**4 - 2.0 * (3.0 + nu) * rho**2 + (5.0 + nu))
        )
        slope = q * a**3 * ((1.0 + nu) * rho**3 - (3.0 + nu) * rho) / (16.0 * D * (1.0 + nu))
        radial_moment = q * (3.0 + nu) * (a**2 - r**2) / 16.0
        circumferential_moment = q * ((3.0 + nu) * a**2 - (1.0 + 3.0 * nu) * r**2) / 16.0
        shear_force = -q * r / 2.0

        return self._build_results(
            inputs=inputs,
            flexural_rigidity=D,
            radial_coordinate=r,
            deflection=deflection,
            slope=slope,
            radial_moment=radial_moment,
            circumferential_moment=circumferential_moment,
            shear_force=shear_force,
        )
