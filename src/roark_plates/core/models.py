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

    q: float | None = None
    q_max: float | None = None
    point_load: float | None = None
    contact_radius: float | None = None
    load_start_radius: float | None = None
    foundation_modulus: float | None = None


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
    reference_book: str
    reference_edition: str | None
    reference_chapter: str | None
    reference_table: str | None
    reference_page_start: int | None
    reference_page_end: int | None
    reference_notes: str | None
    assumptions: tuple[str, ...]
    required_inputs: tuple[str, ...]
    output_fields: tuple[str, ...]
    solver_module: str
    documentation_file: str
    documented: bool
    implemented: bool
    verified: bool
    exposed_in_ui: bool
    shear_correction_implemented: bool


@dataclass(slots=True)
class CaseResults:
    """Standardized result object returned by all implemented solvers."""

    metadata: CaseMetadata
    inputs: CaseInputs
    flexural_rigidity: float
    radial_coordinate: FloatArray | None
    bending_deflection: FloatArray | None
    shear_deflection: FloatArray | None
    total_deflection: FloatArray | None
    deflection: FloatArray | None
    bending_slope: FloatArray | None
    shear_slope: FloatArray | None
    total_slope: FloatArray | None
    slope: FloatArray | None
    radial_moment: FloatArray | None
    circumferential_moment: FloatArray | None
    shear_force: FloatArray | None
    radial_stress: FloatArray | None
    circumferential_stress: FloatArray | None
    max_bending_deflection: float
    max_shear_deflection: float | None
    max_total_deflection: float
    max_deflection: float
    max_radial_moment_abs: float | None
    max_circumferential_moment_abs: float | None
    max_stress_abs: float
    summary_table: tuple[ResultSummaryRow, ...]
    assumptions: tuple[str, ...]
    warnings: tuple[str, ...]
    equivalent_contact_radius: float | None = None
    physical_contact_radius: float | None = None
    applied_total_load: float | None = None
    foundation_reaction: FloatArray | None = None
    applied_load_profile: FloatArray | None = None
    effective_resultant_load_profile: FloatArray | None = None
    iteration_count: int | None = None
    convergence_metric: float | None = None
    y_over_t: float | None = None
    solver_method: str | None = None
    residual: float | None = None
    converged: bool | None = None
    bending_stress_component: float | None = None
    diaphragm_stress_component: float | None = None
    governing_stress_location: str | None = None
