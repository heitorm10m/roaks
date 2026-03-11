"""Core domain models and utilities."""

from roark_plates.core.exceptions import CatalogError, DimensionalConsistencyError, PlateModelError, ValidationError
from roark_plates.core.formulas import (
    bending_stress_from_moment,
    compute_axisymmetric_shear_deflection,
    compute_flexural_rigidity,
    LARGE_DEFLECTION_DEFAULT_MAX_ITERATIONS,
    LARGE_DEFLECTION_DEFAULT_TOLERANCE,
    LargeDeflectionUniformCircularResult,
    compute_shear_modulus,
    solve_large_deflection_uniform_circular_plate,
)
from roark_plates.core.models import (
    BoundaryCondition,
    BoundaryKind,
    CaseInputs,
    CaseMetadata,
    CaseResults,
    Geometry,
    Load,
    Material,
    ResultSummaryRow,
)

__all__ = [
    "BoundaryCondition",
    "BoundaryKind",
    "CatalogError",
    "CaseInputs",
    "CaseMetadata",
    "CaseResults",
    "DimensionalConsistencyError",
    "Geometry",
    "LARGE_DEFLECTION_DEFAULT_MAX_ITERATIONS",
    "LARGE_DEFLECTION_DEFAULT_TOLERANCE",
    "Load",
    "LargeDeflectionUniformCircularResult",
    "Material",
    "PlateModelError",
    "ResultSummaryRow",
    "ValidationError",
    "bending_stress_from_moment",
    "compute_axisymmetric_shear_deflection",
    "compute_flexural_rigidity",
    "compute_shear_modulus",
    "solve_large_deflection_uniform_circular_plate",
]
