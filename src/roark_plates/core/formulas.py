"""Core analytical formulas shared by all cases."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from roark_plates.core.units import validate_plate_formula_dimensions


def compute_flexural_rigidity(E: float, thickness: float, nu: float) -> float:
    """Returns the plate flexural rigidity D in SI units."""

    validate_plate_formula_dimensions()
    return float(E * thickness**3 / (12.0 * (1.0 - nu**2)))


def bending_stress_from_moment(moment: NDArray[np.float64], thickness: float) -> NDArray[np.float64]:
    """Returns extreme-fiber bending stress for plate moments per unit length."""

    return 6.0 * np.asarray(moment, dtype=float) / (thickness**2)
