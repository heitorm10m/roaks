"""Circular plate with uniform load and simply supported edge."""

from __future__ import annotations

import numpy as np

from roark_plates.cases.base import PlateCase
from roark_plates.core.constants import BASE_ASSUMPTIONS
from roark_plates.core.formulas import compute_flexural_rigidity
from roark_plates.core.models import BoundaryKind, CaseInputs, CaseMetadata


class CircularUniformSimplySupportedCase(PlateCase):
    """Closed-form solver for the simply supported circular plate benchmark."""

    boundary_kind = BoundaryKind.SIMPLY_SUPPORTED
    metadata = CaseMetadata(
        case_id="plate.circular.uniform_ss",
        title="Circular plate, uniform load, simply supported edge",
        family="plates",
        geometry="circular plate with constant thickness",
        boundary_condition="simply supported edge",
        loading_type="uniform transverse pressure",
        source_reference=(
            "Roark plates chapter, circular plate under uniform load with simply supported edge; "
            "cross-checked against classical axisymmetric plate theory."
        ),
        assumptions=BASE_ASSUMPTIONS
        + (
            "Axisymmetric response.",
            "Simply supported boundary at r = a.",
        ),
        required_inputs=("a", "t", "E", "nu", "q"),
        output_fields=(
            "D",
            "r",
            "w(r)",
            "M_r(r)",
            "M_theta(r)",
            "sigma_r(r)",
            "sigma_theta(r)",
            "summary_table",
        ),
        solver_class="CircularUniformSimplySupportedCase",
        implemented=True,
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
        radial_moment = q * (3.0 + nu) * (a**2 - r**2) / 16.0
        circumferential_moment = q * ((3.0 + nu) * a**2 - (1.0 + 3.0 * nu) * r**2) / 16.0

        return self._build_results(
            inputs=inputs,
            flexural_rigidity=D,
            radial_coordinate=r,
            deflection=deflection,
            radial_moment=radial_moment,
            circumferential_moment=circumferential_moment,
        )
