"""Typed data models shared by the catalog, solvers, and UI."""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

import numpy as np
from numpy.typing import NDArray

FloatArray = NDArray[np.float64]


class BoundaryKind(str, Enum):
    """Supported boundary conditions for the current scope."""

    SIMPLY_SUPPORTED = "simply_supported"
    CLAMPED = "clamped"


@dataclass(frozen=True, slots=True)
class Material:
    """Material properties for an isotropic linear-elastic plate."""

    E: float
    nu: float


@dataclass(frozen=True, slots=True)
class Geometry:
    """Geometric inputs for the implemented circular plate cases."""

    radius: float
    thickness: float


@dataclass(frozen=True, slots=True)
class Load:
    """Load definition for the implemented cases."""

    q: float


@dataclass(frozen=True, slots=True)
class BoundaryCondition:
    """Boundary-condition model stored in both catalog and case inputs."""

    kind: BoundaryKind
    description: str


@dataclass(frozen=True, slots=True)
class CaseInputs:
    """Full case input payload consumed by each solver."""

    material: Material
    geometry: Geometry
    load: Load
    boundary_condition: BoundaryCondition
    n_points: int = 301


@dataclass(frozen=True, slots=True)
class ResultSummaryRow:
    """One standardized row in the result summary table."""

    label: str
    value: float
    unit: str
    description: str


@dataclass(frozen=True, slots=True)
class CaseMetadata:
    """Catalog metadata for one analytical case."""

    case_id: str
    title: str
    family: str
    geometry: str
    boundary_condition: str
    loading_type: str
    source_reference: str
    assumptions: tuple[str, ...]
    required_inputs: tuple[str, ...]
    output_fields: tuple[str, ...]
    solver_class: str
    implemented: bool


@dataclass(slots=True)
class CaseResults:
    """Standardized result object returned by all implemented solvers."""

    metadata: CaseMetadata
    inputs: CaseInputs
    flexural_rigidity: float
    radial_coordinate: FloatArray
    deflection: FloatArray
    radial_moment: FloatArray
    circumferential_moment: FloatArray
    radial_stress: FloatArray
    circumferential_stress: FloatArray
    max_deflection: float
    max_radial_moment_abs: float
    max_circumferential_moment_abs: float
    max_stress_abs: float
    summary_table: tuple[ResultSummaryRow, ...]
    assumptions: tuple[str, ...]
    warnings: tuple[str, ...]
