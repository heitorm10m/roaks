"""Core analytical formulas shared by all cases."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from roark_plates.core.units import validate_plate_formula_dimensions

DEFAULT_SHEAR_CORRECTION_FACTOR = 1.2
LARGE_DEFLECTION_DEFAULT_TOLERANCE = 1.0e-12
LARGE_DEFLECTION_DEFAULT_MAX_ITERATIONS = 50


@dataclass(frozen=True, slots=True)
class LargeDeflectionUniformCircularResult:
    """Scalar large-deflection result for one documented circular uniform-load case."""

    y_over_t: float
    max_deflection: float
    max_stress: float
    bending_stress_component: float
    diaphragm_stress_component: float
    governing_stress_location: str
    iterations: int
    residual: float
    converged: bool


@dataclass(frozen=True, slots=True)
class _LargeDeflectionCoefficients:
    k1: float
    k2: float
    stress_center_linear: float
    stress_center_quadratic: float
    stress_edge_linear: float | None = None
    stress_edge_quadratic: float | None = None


def _large_deflection_uniform_coefficients(*, nu: float, simply_supported: bool) -> _LargeDeflectionCoefficients:
    """Returns the documented 11.11 coefficients for the supported uniform-load cases."""

    if simply_supported:
        return _LargeDeflectionCoefficients(
            k1=1.016 / (1.0 - nu),
            k2=0.376,
            stress_center_linear=1.238 / (1.0 - nu),
            stress_center_quadratic=0.294,
        )
    return _LargeDeflectionCoefficients(
        k1=5.33 / (1.0 - nu**2),
        k2=0.857,
        stress_center_linear=2.0 / (1.0 - nu),
        stress_center_quadratic=0.50,
        stress_edge_linear=4.0 / (1.0 - nu),
        stress_edge_quadratic=0.0,
    )


def compute_flexural_rigidity(E: float, thickness: float, nu: float) -> float:
    """Returns the plate flexural rigidity D in SI units."""

    validate_plate_formula_dimensions()
    return float(E * thickness**3 / (12.0 * (1.0 - nu**2)))


def compute_shear_modulus(E: float, nu: float) -> float:
    """Returns the isotropic shear modulus G in SI units."""

    return float(E / (2.0 * (1.0 + nu)))


def compute_axisymmetric_shear_deflection(
    radial_coordinate: NDArray[np.float64],
    shear_force: NDArray[np.float64],
    *,
    thickness: float,
    shear_modulus: float,
    shear_correction_factor: float = DEFAULT_SHEAR_CORRECTION_FACTOR,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Returns the additional slope and deflection due to transverse shear.

    The implemented correction follows the Chapter 11.3-style additive treatment
    for axisymmetric circular-plate cases with statically determinate ``Q_r``:

    ``dw_s / dr = F * Q_r / (G t)``

    with ``F = 1.2`` by default.
    """

    r = np.asarray(radial_coordinate, dtype=float)
    q_r = np.asarray(shear_force, dtype=float)
    shear_slope = shear_correction_factor * q_r / (shear_modulus * thickness)
    shear_deflection = np.zeros_like(r, dtype=float)

    if r.size > 1:
        increments = -0.5 * (shear_slope[:-1] + shear_slope[1:]) * np.diff(r)
        shear_deflection[:-1] = np.cumsum(increments[::-1])[::-1]

    return shear_slope, shear_deflection


def bending_stress_from_moment(moment: NDArray[np.float64], thickness: float) -> NDArray[np.float64]:
    """Returns extreme-fiber bending stress for plate moments per unit length."""

    return 6.0 * np.asarray(moment, dtype=float) / (thickness**2)


def solve_large_deflection_uniform_circular_plate(
    *,
    radius: float,
    thickness: float,
    elastic_modulus: float,
    poisson_ratio: float,
    pressure: float,
    simply_supported: bool,
    tolerance: float = LARGE_DEFLECTION_DEFAULT_TOLERANCE,
    max_iterations: int = LARGE_DEFLECTION_DEFAULT_MAX_ITERATIONS,
) -> LargeDeflectionUniformCircularResult:
    """Solves the documented 11.11 scalar large-deflection uniform-load relation.

    The supported cases are:
    - simply supported (neither fixed nor held), uniform load over the full plate;
    - fixed but not held, uniform load over the full plate.
    """

    coefficients = _large_deflection_uniform_coefficients(
        nu=poisson_ratio,
        simply_supported=simply_supported,
    )
    load_parameter = abs(pressure) * radius**4 / (elastic_modulus * thickness**4)
    if load_parameter == 0.0:
        return LargeDeflectionUniformCircularResult(
            y_over_t=0.0,
            max_deflection=0.0,
            max_stress=0.0,
            bending_stress_component=0.0,
            diaphragm_stress_component=0.0,
            governing_stress_location="center",
            iterations=0,
            residual=0.0,
            converged=True,
        )

    def residual_function(value: float) -> float:
        return coefficients.k1 * value + coefficients.k2 * value**3 - load_parameter

    low = 0.0
    high = max(load_parameter / max(coefficients.k1, 1.0e-12), 1.0)
    while residual_function(high) < 0.0:
        high *= 2.0

    iterate = min(load_parameter / max(coefficients.k1, 1.0e-12), high)
    residual = abs(residual_function(iterate))
    converged = False
    iterations = 0
    target_residual = tolerance * max(1.0, load_parameter)

    for iteration in range(1, max_iterations + 1):
        iterations = iteration
        value = residual_function(iterate)
        residual = abs(value)
        if residual <= target_residual:
            converged = True
            break

        derivative = coefficients.k1 + 3.0 * coefficients.k2 * iterate**2
        if derivative <= 0.0:
            trial = 0.5 * (low + high)
        else:
            trial = iterate - value / derivative
            if not low < trial < high:
                trial = 0.5 * (low + high)

        if residual_function(trial) > 0.0:
            high = trial
        else:
            low = trial
        iterate = trial

    if not converged:
        iterate = 0.5 * (low + high)
        residual = abs(residual_function(iterate))
        converged = residual <= target_residual

    max_deflection = float(np.sign(pressure) * iterate * thickness)
    stress_scale = elastic_modulus * thickness**2 / radius**2

    center_bending = stress_scale * coefficients.stress_center_linear * iterate
    center_diaphragm = stress_scale * coefficients.stress_center_quadratic * iterate**2
    center_total = center_bending + center_diaphragm

    if coefficients.stress_edge_linear is None:
        return LargeDeflectionUniformCircularResult(
            y_over_t=iterate,
            max_deflection=max_deflection,
            max_stress=center_total,
            bending_stress_component=center_bending,
            diaphragm_stress_component=center_diaphragm,
            governing_stress_location="center",
            iterations=iterations,
            residual=residual,
            converged=converged,
        )

    edge_bending = stress_scale * coefficients.stress_edge_linear * iterate
    edge_diaphragm = stress_scale * coefficients.stress_edge_quadratic * iterate**2
    edge_total = edge_bending + edge_diaphragm

    if edge_total >= center_total:
        return LargeDeflectionUniformCircularResult(
            y_over_t=iterate,
            max_deflection=max_deflection,
            max_stress=edge_total,
            bending_stress_component=edge_bending,
            diaphragm_stress_component=edge_diaphragm,
            governing_stress_location="edge",
            iterations=iterations,
            residual=residual,
            converged=converged,
        )

    return LargeDeflectionUniformCircularResult(
        y_over_t=iterate,
        max_deflection=max_deflection,
        max_stress=center_total,
        bending_stress_component=center_bending,
        diaphragm_stress_component=center_diaphragm,
        governing_stress_location="center",
        iterations=iterations,
        residual=residual,
        converged=converged,
    )
