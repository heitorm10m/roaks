"""Reusable validation helpers for analytical plate cases."""

from __future__ import annotations

from numbers import Real

import numpy as np

from roark_plates.core.constants import MIN_RADIAL_POINTS, RECOMMENDED_SMALL_DEFLECTION_RATIO, RECOMMENDED_THIN_PLATE_RATIO
from roark_plates.core.exceptions import ValidationError
from roark_plates.core.models import BoundaryKind, CaseInputs
from roark_plates.core.units import validate_plate_formula_dimensions


def _ensure_real_scalar(name: str, value: float) -> float:
    if isinstance(value, bool) or not isinstance(value, Real) or not np.isfinite(value):
        raise ValidationError(f"'{name}' must be a finite real scalar. Received {value!r}.")
    return float(value)


def validate_case_inputs(inputs: CaseInputs, expected_boundary: BoundaryKind) -> None:
    """Validates current case inputs against the shared project rules."""

    validate_plate_formula_dimensions()

    E = _ensure_real_scalar("E", inputs.material.E)
    nu = _ensure_real_scalar("nu", inputs.material.nu)
    radius = _ensure_real_scalar("a", inputs.geometry.radius)
    thickness = _ensure_real_scalar("t", inputs.geometry.thickness)
    _ensure_real_scalar("q", inputs.load.q)

    if E <= 0.0:
        raise ValidationError("Elastic modulus E must be greater than zero.")
    if thickness <= 0.0:
        raise ValidationError("Thickness t must be greater than zero.")
    if radius <= 0.0:
        raise ValidationError("Radius a must be greater than zero.")
    if not 0.0 < nu < 0.5:
        raise ValidationError("Poisson ratio nu must satisfy 0 < nu < 0.5 for the current scope.")
    if inputs.boundary_condition.kind is not expected_boundary:
        raise ValidationError(
            "Boundary condition mismatch between the selected catalog case and the provided inputs."
        )
    if int(inputs.n_points) != inputs.n_points or int(inputs.n_points) < MIN_RADIAL_POINTS:
        raise ValidationError(
            f"'n_points' must be an integer greater than or equal to {MIN_RADIAL_POINTS}."
        )


def collect_scope_warnings(inputs: CaseInputs) -> tuple[str, ...]:
    """Returns non-fatal engineering warnings tied to the current scope."""

    warnings: list[str] = []
    radius = inputs.geometry.radius
    thickness = inputs.geometry.thickness
    nu = inputs.material.nu

    thin_plate_ratio = thickness / radius
    if thin_plate_ratio > RECOMMENDED_THIN_PLATE_RATIO:
        warnings.append(
            f"t/a = {thin_plate_ratio:.3f} exceeds the recommended thin-plate threshold "
            f"of {RECOMMENDED_THIN_PLATE_RATIO:.2f}."
        )
    if nu > 0.45:
        warnings.append(
            f"nu = {nu:.3f} is close to the incompressible limit; verify the material model assumptions."
        )
    return tuple(warnings)


def collect_post_solution_warnings(inputs: CaseInputs, max_deflection: float) -> tuple[str, ...]:
    """Returns warnings that depend on the solved field magnitudes."""

    warnings = list(collect_scope_warnings(inputs))
    if abs(max_deflection) / inputs.geometry.thickness > RECOMMENDED_SMALL_DEFLECTION_RATIO:
        warnings.append(
            "w_max / t exceeds the recommended small-deflection threshold; "
            "verify whether a geometric nonlinear model is needed."
        )
    return tuple(warnings)
