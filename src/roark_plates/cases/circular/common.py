"""Shared helpers for circular plate cases."""

from __future__ import annotations

import numpy as np

from roark_plates.core.constants import BASE_ASSUMPTIONS
from roark_plates.core.exceptions import ValidationError
from roark_plates.core.formulas import compute_axisymmetric_shear_deflection, compute_shear_modulus
from roark_plates.core.models import BoundaryKind, CaseInputs, CaseMetadata, ResultSummaryRow

CIRCULAR_REQUIRED_INPUTS = ("a", "t", "E", "nu", "q")
CIRCULAR_EDGE_PRESSURE_REQUIRED_INPUTS = ("a", "t", "E", "nu", "q_max")
CIRCULAR_ANNULAR_EDGE_PRESSURE_REQUIRED_INPUTS = ("a", "t", "E", "nu", "ro", "q_max")
CIRCULAR_POINT_LOAD_REQUIRED_INPUTS = ("a", "t", "E", "nu", "W", "ro")
CIRCULAR_FOUNDATION_REQUIRED_INPUTS = ("a", "t", "E", "nu", "q", "k_f")
CIRCULAR_LARGE_DEFLECTION_REQUIRED_INPUTS = ("a", "t", "E", "nu", "q")
CIRCULAR_OUTPUT_FIELDS = (
    "D",
    "r",
    "w_bending(r)",
    "w_total(r)",
    "w(r)",
    "M_r(r)",
    "M_theta(r)",
    "sigma_r(r)",
    "sigma_theta(r)",
    "summary_table",
)
CIRCULAR_SHEAR_CORRECTED_OUTPUT_FIELDS = (
    "D",
    "r",
    "w_bending(r)",
    "w_shear(r)",
    "w_total(r)",
    "w(r)",
    "dw/dr",
    "M_r(r)",
    "M_theta(r)",
    "Q_r(r)",
    "sigma_r(r)",
    "sigma_theta(r)",
    "summary_table",
)
CIRCULAR_NONUNIFORM_OUTPUT_FIELDS = (
    *CIRCULAR_SHEAR_CORRECTED_OUTPUT_FIELDS,
)
CIRCULAR_POINT_LOAD_OUTPUT_FIELDS = CIRCULAR_OUTPUT_FIELDS + ("r0_eq",)
CIRCULAR_FOUNDATION_OUTPUT_FIELDS = (
    "D",
    "r",
    "w_bending(r)",
    "w_shear(r)",
    "w_total(r)",
    "w(r)",
    "dw/dr",
    "M_r(r)",
    "M_theta(r)",
    "Q_r(r)",
    "foundation_reaction(r)",
    "applied_load_profile(r)",
    "effective_resultant_load_profile(r)",
    "sigma_r(r)",
    "sigma_theta(r)",
    "iteration_count",
    "convergence_metric",
    "summary_table",
)
CIRCULAR_LARGE_DEFLECTION_OUTPUT_FIELDS = (
    "D",
    "y_over_t",
    "max_deflection",
    "max_stress",
    "bending_stress_component",
    "diaphragm_stress_component",
    "solver_method",
    "iteration_count",
    "residual",
    "converged",
    "summary_table",
)

FOUNDATION_DEFAULT_MAX_ITERATIONS = 100
FOUNDATION_DEFAULT_TOLERANCE = 1.0e-8
FOUNDATION_DEFAULT_RELAXATION_FACTOR = 0.7


def build_circular_case_metadata(
    *,
    case_id: str,
    title: str,
    boundary_condition: str,
    boundary_note: str,
    loading_type: str = "uniformly distributed load",
    source_reference: str,
    solver_module: str,
    documentation_file: str,
    reference_table: str | None = None,
    reference_notes: str | None = None,
    required_inputs: tuple[str, ...] = CIRCULAR_REQUIRED_INPUTS,
    output_fields: tuple[str, ...] = CIRCULAR_OUTPUT_FIELDS,
    extra_assumptions: tuple[str, ...] = (),
    shear_correction_implemented: bool = False,
) -> CaseMetadata:
    """Builds standardized metadata for circular thin-plate cases."""

    return CaseMetadata(
        case_id=case_id,
        title=title,
        family="plates",
        geometry="circular plate with constant thickness",
        boundary_condition=boundary_condition,
        loading_type=loading_type,
        source_reference=source_reference,
        reference_book="Roark's Formulas for Stress and Strain",
        reference_edition="pending",
        reference_chapter="Chapter 11",
        reference_table=reference_table or "pending",
        reference_page_start=None,
        reference_page_end=None,
        reference_notes=reference_notes
        or "Edition, table, and page freeze pending for the project reference baseline.",
        assumptions=BASE_ASSUMPTIONS
        + (
            "Axisymmetric response.",
            boundary_note,
        )
        + extra_assumptions,
        required_inputs=required_inputs,
        output_fields=output_fields,
        solver_module=solver_module,
        documentation_file=documentation_file,
        documented=True,
        implemented=True,
        verified=True,
        exposed_in_ui=True,
        shear_correction_implemented=shear_correction_implemented,
    )


def solve_axisymmetric_polynomial_pressure(
    *,
    inputs: CaseInputs,
    boundary_kind: BoundaryKind,
    exponent: int,
    profile_label: str,
) -> tuple[
    float,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    tuple[ResultSummaryRow, ...],
    tuple[str, ...],
]:
    """Solves a solid circular thin plate with q(r) = q_max * (r / a)^m."""

    if exponent not in (0, 1, 2):
        raise ValidationError(
            "Only the documented uniform (m = 0), linear (m = 1), and parabolic (m = 2) pressure "
            "profiles are supported."
        )

    q_max = float(inputs.load.q_max)
    D, r, deflection, slope, radial_moment, circumferential_moment, shear_force = (
        solve_full_plate_axisymmetric_basis(
            inputs=inputs,
            boundary_kind=boundary_kind,
            basis_coefficients=(q_max if exponent == 0 else 0.0, q_max if exponent == 1 else 0.0, q_max if exponent == 2 else 0.0),
        )
    )

    extra_rows = (
        ResultSummaryRow(
            "Maximum edge pressure q_max",
            q_max,
            "Pa",
            f"Maximum transverse pressure at r = a for the {profile_label} profile.",
        ),
        ResultSummaryRow(
            "Edge shear Q(a)",
            float(shear_force[-1]),
            "N/m",
            "Radial Kirchhoff shear resultant at the plate edge.",
        ),
    )

    warnings: list[str] = []
    if q_max < 0.0:
        warnings.append(
            "Negative q_max reverses the sign convention of the transverse response; review the load direction."
        )

    return (
        D,
        r,
        deflection,
        slope,
        radial_moment,
        circumferential_moment,
        shear_force,
        extra_rows,
        tuple(warnings),
    )


def _solve_axisymmetric_polynomial_term(
    *,
    radius: float,
    flexural_rigidity: float,
    poisson_ratio: float,
    radial_coordinate: np.ndarray,
    boundary_kind: BoundaryKind,
    exponent: int,
    edge_amplitude: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Returns the response of one documented full-plate polynomial load term."""

    if edge_amplitude == 0.0:
        zeros = np.zeros_like(radial_coordinate, dtype=float)
        return zeros, zeros, zeros, zeros, zeros

    a = radius
    D = flexural_rigidity
    nu = poisson_ratio
    r = radial_coordinate
    m = exponent
    alpha = edge_amplitude / (D * a**m * (m + 2) ** 2 * (m + 4) ** 2)
    if boundary_kind is BoundaryKind.SIMPLY_SUPPORTED:
        beta = -edge_amplitude * a**2 * (m + 3 + nu) / (2.0 * D * (1.0 + nu) * (m + 2) ** 2 * (m + 4))
    elif boundary_kind is BoundaryKind.CLAMPED:
        beta = -edge_amplitude * a**2 / (2.0 * D * (m + 2) ** 2 * (m + 4))
    else:
        raise ValidationError(
            f"Unsupported boundary kind for axisymmetric polynomial pressure: {boundary_kind!r}."
        )
    gamma = -alpha * a ** (m + 4) - beta * a**2

    deflection = alpha * r ** (m + 4) + beta * r**2 + gamma
    slope = (m + 4) * alpha * r ** (m + 3) + 2.0 * beta * r
    radial_moment = -D * (
        alpha * (m + 4) * (m + 3 + nu) * r ** (m + 2) + 2.0 * beta * (1.0 + nu)
    )
    circumferential_moment = -D * (
        alpha * (m + 4) * (1.0 + nu * (m + 3)) * r ** (m + 2) + 2.0 * beta * (1.0 + nu)
    )
    shear_force = -edge_amplitude * r ** (m + 1) / (a**m * (m + 2))
    return deflection, slope, radial_moment, circumferential_moment, shear_force


def evaluate_full_plate_axisymmetric_basis_profile(
    radial_coordinate: np.ndarray,
    radius: float,
    basis_coefficients: tuple[float, float, float],
) -> np.ndarray:
    """Evaluates q(r)=c0 + c1(r/a) + c2(r/a)^2 for the documented full-plate basis."""

    r = np.asarray(radial_coordinate, dtype=float)
    rho = r / radius
    c0, c1, c2 = basis_coefficients
    return c0 + c1 * rho + c2 * rho**2


def project_profile_to_documented_axisymmetric_basis(
    radial_coordinate: np.ndarray,
    radius: float,
    profile: np.ndarray,
) -> tuple[float, float, float]:
    """Projects a radial pressure profile onto the documented {uniform, linear, parabolic} basis."""

    r = np.asarray(radial_coordinate, dtype=float)
    target = np.asarray(profile, dtype=float)
    rho = r / radius
    basis_matrix = np.column_stack([np.ones_like(rho), rho, rho**2])
    weights = np.sqrt(np.maximum(rho, 1.0e-6))
    weighted_matrix = basis_matrix * weights[:, None]
    weighted_target = target * weights
    coefficients, *_ = np.linalg.lstsq(weighted_matrix, weighted_target, rcond=None)
    return tuple(float(value) for value in coefficients)


def solve_full_plate_axisymmetric_basis(
    *,
    inputs: CaseInputs,
    boundary_kind: BoundaryKind,
    basis_coefficients: tuple[float, float, float],
) -> tuple[
    float,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
]:
    """Solves the superposition of the documented full-plate basis loads."""

    a = inputs.geometry.radius
    t = inputs.geometry.thickness
    E = inputs.material.E
    nu = inputs.material.nu
    D = float(E * t**3 / (12.0 * (1.0 - nu**2)))
    r = np.linspace(0.0, a, inputs.n_points, dtype=float)

    deflection = np.zeros_like(r, dtype=float)
    slope = np.zeros_like(r, dtype=float)
    radial_moment = np.zeros_like(r, dtype=float)
    circumferential_moment = np.zeros_like(r, dtype=float)
    shear_force = np.zeros_like(r, dtype=float)

    for exponent, edge_amplitude in enumerate(basis_coefficients):
        (
            deflection_i,
            slope_i,
            radial_moment_i,
            circumferential_moment_i,
            shear_force_i,
        ) = _solve_axisymmetric_polynomial_term(
            radius=a,
            flexural_rigidity=D,
            poisson_ratio=nu,
            radial_coordinate=r,
            boundary_kind=boundary_kind,
            exponent=exponent,
            edge_amplitude=edge_amplitude,
        )
        deflection += deflection_i
        slope += slope_i
        radial_moment += radial_moment_i
        circumferential_moment += circumferential_moment_i
        shear_force += shear_force_i

    return D, r, deflection, slope, radial_moment, circumferential_moment, shear_force


def solve_uniform_plate_on_winkler_foundation(
    *,
    inputs: CaseInputs,
    boundary_kind: BoundaryKind,
    max_iterations: int = FOUNDATION_DEFAULT_MAX_ITERATIONS,
    tolerance: float = FOUNDATION_DEFAULT_TOLERANCE,
    relaxation_factor: float = FOUNDATION_DEFAULT_RELAXATION_FACTOR,
) -> tuple[
    float,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    int,
    float,
    tuple[ResultSummaryRow, ...],
    tuple[str, ...],
]:
    """Iteratively solves a uniform-load circular plate on a Winkler foundation.

    The foundation reaction is projected onto the documented full-plate axisymmetric basis
    {uniform, linear, parabolic} at each iteration. This keeps the implementation controlled
    and consistent with the current catalog.
    """

    q = float(inputs.load.q)
    k_f = float(inputs.load.foundation_modulus)
    if not 0.0 <= relaxation_factor <= 1.0:
        raise ValidationError("Relaxation factor must satisfy 0 <= relaxation_factor <= 1.")

    preliminary_D = float(
        inputs.material.E
        * inputs.geometry.thickness**3
        / (12.0 * (1.0 - inputs.material.nu**2))
    )
    stiffness_ratio = float(k_f * inputs.geometry.radius**4 / preliminary_D)
    effective_relaxation = min(
        relaxation_factor,
        float(2.0 / np.sqrt(1.0 + max(stiffness_ratio, 0.0))),
    )

    external_coefficients = np.array([q, 0.0, 0.0], dtype=float)
    foundation_coefficients = np.zeros(3, dtype=float)
    convergence_metric = 0.0
    iteration_count = 0
    converged = k_f == 0.0

    for iteration in range(1, max_iterations + 1):
        iteration_count = iteration
        resultant_coefficients = tuple((external_coefficients + foundation_coefficients).tolist())
        (
            D,
            r,
            bending_deflection,
            bending_slope,
            radial_moment,
            circumferential_moment,
            shear_force,
        ) = solve_full_plate_axisymmetric_basis(
            inputs=inputs,
            boundary_kind=boundary_kind,
            basis_coefficients=resultant_coefficients,
        )

        shear_modulus = compute_shear_modulus(inputs.material.E, inputs.material.nu)
        _shear_slope, shear_deflection = compute_axisymmetric_shear_deflection(
            r,
            shear_force,
            thickness=inputs.geometry.thickness,
            shear_modulus=shear_modulus,
        )
        total_deflection = bending_deflection + shear_deflection

        target_foundation_profile = -k_f * total_deflection
        target_coefficients = np.array(
            project_profile_to_documented_axisymmetric_basis(
                r,
                inputs.geometry.radius,
                target_foundation_profile,
            ),
            dtype=float,
        )
        updated_coefficients = (
            (1.0 - effective_relaxation) * foundation_coefficients
            + effective_relaxation * target_coefficients
        )
        convergence_metric = float(
            np.max(np.abs(updated_coefficients - foundation_coefficients))
            / max(1.0, float(np.max(np.abs(updated_coefficients))))
        )
        foundation_coefficients = updated_coefficients
        if convergence_metric <= tolerance:
            converged = True
            break

    resultant_coefficients = tuple((external_coefficients + foundation_coefficients).tolist())
    D, r, deflection, slope, radial_moment, circumferential_moment, shear_force = (
        solve_full_plate_axisymmetric_basis(
            inputs=inputs,
            boundary_kind=boundary_kind,
            basis_coefficients=resultant_coefficients,
        )
    )
    applied_load_profile = evaluate_full_plate_axisymmetric_basis_profile(
        r,
        inputs.geometry.radius,
        tuple(external_coefficients.tolist()),
    )
    foundation_reaction = evaluate_full_plate_axisymmetric_basis_profile(
        r,
        inputs.geometry.radius,
        tuple(foundation_coefficients.tolist()),
    )
    effective_resultant_load_profile = applied_load_profile + foundation_reaction

    applied_total_load = float(np.pi * inputs.geometry.radius**2 * q)
    foundation_total_reaction = float(
        2.0 * np.pi * np.trapezoid(foundation_reaction * r, r)
    )
    resultant_total_load = float(
        2.0 * np.pi * np.trapezoid(effective_resultant_load_profile * r, r)
    )

    extra_rows = (
        ResultSummaryRow(
            "Foundation modulus k_f",
            k_f,
            "N/m^3",
            "Winkler foundation modulus used in the iterative reaction model.",
        ),
        ResultSummaryRow(
            "Iterations",
            float(iteration_count),
            "-",
            "Number of outer iterations used in the Winkler-reaction update loop.",
        ),
        ResultSummaryRow(
            "Final convergence metric",
            convergence_metric,
            "-",
            "Relative change in projected foundation coefficients at the final iteration.",
        ),
        ResultSummaryRow(
            "Effective relaxation factor",
            effective_relaxation,
            "-",
            "Relaxation factor effectively used after stiffness-ratio-based stabilization.",
        ),
        ResultSummaryRow(
            "Applied total load",
            applied_total_load,
            "N",
            "Total external load applied over the full plate area.",
        ),
        ResultSummaryRow(
            "Foundation total reaction",
            foundation_total_reaction,
            "N",
            "Integrated Winkler reaction profile acting opposite to the deflection.",
        ),
        ResultSummaryRow(
            "Resultant total load",
            resultant_total_load,
            "N",
            "Integrated effective load after superposing external load and foundation reaction.",
        ),
    )

    warnings: list[str] = []
    if not converged:
        warnings.append(
            f"Winkler iteration did not reach the target tolerance {tolerance:.1e} after {max_iterations} iterations."
        )
    if k_f == 0.0:
        warnings.append(
            "k_f = 0 reduces the problem to the unsupported circular-plate case."
        )
    if effective_relaxation < relaxation_factor:
        warnings.append(
            f"Relaxation factor was reduced from {relaxation_factor:.3f} to {effective_relaxation:.3f} for numerical stability."
        )

    return (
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
        tuple(warnings),
    )


def _evaluate_polynomial_particular(
    r: np.ndarray,
    *,
    coefficients: tuple[float, ...],
    flexural_rigidity: float,
    nu: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Evaluates the particular solution for q(r) = sum c_k r^k."""

    deflection = np.zeros_like(r, dtype=float)
    slope = np.zeros_like(r, dtype=float)
    radial_moment = np.zeros_like(r, dtype=float)
    circumferential_moment = np.zeros_like(r, dtype=float)
    shear_force = np.zeros_like(r, dtype=float)

    for degree, coefficient in enumerate(coefficients):
        if coefficient == 0.0:
            continue
        alpha = coefficient / (
            flexural_rigidity * (degree + 2) ** 2 * (degree + 4) ** 2
        )
        deflection += alpha * r ** (degree + 4)
        slope += alpha * (degree + 4) * r ** (degree + 3)
        radial_moment += (
            -flexural_rigidity
            * alpha
            * (degree + 4)
            * (degree + 3 + nu)
            * r ** (degree + 2)
        )
        circumferential_moment += (
            -flexural_rigidity
            * alpha
            * (degree + 4)
            * (1.0 + nu * (degree + 3))
            * r ** (degree + 2)
        )
        shear_force += -coefficient * r ** (degree + 1) / (degree + 2)

    return deflection, slope, radial_moment, circumferential_moment, shear_force


def solve_annular_axisymmetric_pressure(
    *,
    inputs: CaseInputs,
    boundary_kind: BoundaryKind,
    profile_kind: str,
) -> tuple[
    float,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    tuple[ResultSummaryRow, ...],
    tuple[str, ...],
]:
    """Solves a solid circular plate loaded only on the outer annulus ro <= r <= a."""

    if profile_kind not in {"uniform", "linear", "parabolic"}:
        raise ValidationError(
            "Only the documented annular profiles 'uniform', 'linear', and 'parabolic' are supported."
        )

    a = inputs.geometry.radius
    t = inputs.geometry.thickness
    E = inputs.material.E
    nu = inputs.material.nu
    ro = float(inputs.load.load_start_radius)
    q_max = float(inputs.load.q_max)
    D = float(E * t**3 / (12.0 * (1.0 - nu**2)))

    if ro == 0.0:
        exponent = {"uniform": 0, "linear": 1, "parabolic": 2}[profile_kind]
        profile_label = {
            "uniform": "uniform",
            "linear": "linearly increasing",
            "parabolic": "parabolically increasing",
        }[profile_kind]
        return solve_axisymmetric_polynomial_pressure(
            inputs=inputs,
            boundary_kind=boundary_kind,
            exponent=exponent,
            profile_label=profile_label,
        )

    loaded_width = a - ro
    if loaded_width <= 0.0:
        raise ValidationError("Load start radius ro must be strictly smaller than the plate radius a.")

    if profile_kind == "uniform":
        coefficients = (q_max,)
        profile_description = "uniform annular"
    elif profile_kind == "linear":
        coefficients = (
            -q_max * ro / loaded_width,
            q_max / loaded_width,
        )
        profile_description = "linearly increasing annular"
    else:
        coefficients = (
            q_max * ro**2 / loaded_width**2,
            -2.0 * q_max * ro / loaded_width**2,
            q_max / loaded_width**2,
        )
        profile_description = "parabolically increasing annular"

    matrix = np.zeros((6, 6), dtype=float)
    rhs = np.zeros(6, dtype=float)
    log_ro = float(np.log(ro))
    log_a = float(np.log(a))

    part_ro = _evaluate_polynomial_particular(
        np.array([ro], dtype=float),
        coefficients=coefficients,
        flexural_rigidity=D,
        nu=nu,
    )
    w_ro, slope_ro, mr_ro, _mt_ro, q_ro = [values[0] for values in part_ro]
    part_a = _evaluate_polynomial_particular(
        np.array([a], dtype=float),
        coefficients=coefficients,
        flexural_rigidity=D,
        nu=nu,
    )
    w_a, slope_a, mr_a, _mt_a, _q_a = [values[0] for values in part_a]

    # Unknowns: [A_in, B_in, C_out, D_out, E_out, F_out]
    matrix[0] = [ro**2, 1.0, -ro**2 * log_ro, -ro**2, -log_ro, -1.0]
    rhs[0] = w_ro

    matrix[1] = [2.0 * ro, 0.0, -(2.0 * ro * log_ro + ro), -2.0 * ro, -(1.0 / ro), 0.0]
    rhs[1] = slope_ro

    matrix[2] = [
        -2.0 * D * (1.0 + nu),
        0.0,
        D * (2.0 * (1.0 + nu) * log_ro + 3.0 + nu),
        2.0 * D * (1.0 + nu),
        -D * (1.0 - nu) / ro**2,
        0.0,
    ]
    rhs[2] = mr_ro

    matrix[3] = [0.0, 0.0, 4.0 * D / ro, 0.0, 0.0, 0.0]
    rhs[3] = q_ro

    matrix[4] = [0.0, 0.0, a**2 * log_a, a**2, log_a, 1.0]
    rhs[4] = -w_a

    if boundary_kind is BoundaryKind.CLAMPED:
        matrix[5] = [0.0, 0.0, 2.0 * a * log_a + a, 2.0 * a, 1.0 / a, 0.0]
        rhs[5] = -slope_a
    elif boundary_kind is BoundaryKind.SIMPLY_SUPPORTED:
        matrix[5] = [
            0.0,
            0.0,
            -D * (2.0 * (1.0 + nu) * log_a + 3.0 + nu),
            -2.0 * D * (1.0 + nu),
            D * (1.0 - nu) / a**2,
            0.0,
        ]
        rhs[5] = -mr_a
    else:
        raise ValidationError(f"Unsupported boundary kind for annular pressure case: {boundary_kind!r}.")

    constants = np.linalg.solve(matrix, rhs)
    coeff_inner_a, coeff_inner_b, coeff_outer_c, coeff_outer_d, coeff_outer_e, coeff_outer_f = constants

    r = np.linspace(0.0, a, inputs.n_points, dtype=float)
    inner_mask = r < ro
    outer_mask = ~inner_mask
    inner_r = r[inner_mask]
    outer_r = r[outer_mask]

    deflection = np.empty_like(r)
    slope = np.empty_like(r)
    radial_moment = np.empty_like(r)
    circumferential_moment = np.empty_like(r)
    shear_force = np.empty_like(r)

    deflection[inner_mask] = coeff_inner_a * inner_r**2 + coeff_inner_b
    slope[inner_mask] = 2.0 * coeff_inner_a * inner_r
    radial_moment[inner_mask] = -2.0 * D * coeff_inner_a * (1.0 + nu)
    circumferential_moment[inner_mask] = radial_moment[inner_mask]
    shear_force[inner_mask] = 0.0

    if outer_r.size:
        log_outer_r = np.log(outer_r)
        (
            w_part_outer,
            slope_part_outer,
            mr_part_outer,
            mt_part_outer,
            q_part_outer,
        ) = _evaluate_polynomial_particular(
            outer_r,
            coefficients=coefficients,
            flexural_rigidity=D,
            nu=nu,
        )
        deflection[outer_mask] = (
            w_part_outer
            + coeff_outer_c * outer_r**2 * log_outer_r
            + coeff_outer_d * outer_r**2
            + coeff_outer_e * log_outer_r
            + coeff_outer_f
        )
        slope[outer_mask] = (
            slope_part_outer
            + coeff_outer_c * (2.0 * outer_r * log_outer_r + outer_r)
            + 2.0 * coeff_outer_d * outer_r
            + coeff_outer_e / outer_r
        )
        radial_moment[outer_mask] = (
            mr_part_outer
            - D * coeff_outer_c * (2.0 * (1.0 + nu) * log_outer_r + 3.0 + nu)
            - 2.0 * D * coeff_outer_d * (1.0 + nu)
            + D * coeff_outer_e * (1.0 - nu) / outer_r**2
        )
        circumferential_moment[outer_mask] = (
            mt_part_outer
            - D * coeff_outer_c * (2.0 * (1.0 + nu) * log_outer_r + 1.0 + 3.0 * nu)
            - 2.0 * D * coeff_outer_d * (1.0 + nu)
            - D * coeff_outer_e * (1.0 - nu) / outer_r**2
        )
        shear_force[outer_mask] = q_part_outer - 4.0 * D * coeff_outer_c / outer_r

    applied_total_load = float(
        2.0
        * np.pi
        * sum(
            coefficient * (a ** (degree + 2) - ro ** (degree + 2)) / (degree + 2)
            for degree, coefficient in enumerate(coefficients)
        )
    )

    extra_rows = (
        ResultSummaryRow(
            "Load start radius ro",
            ro,
            "m",
            "Radius where the outer annular loading begins.",
        ),
        ResultSummaryRow(
            "Loaded annulus width a - ro",
            loaded_width,
            "m",
            "Radial width of the loaded outer annulus.",
        ),
        ResultSummaryRow(
            "Maximum edge pressure q_max",
            q_max,
            "Pa",
            f"Maximum pressure at r = a for the {profile_description} profile.",
        ),
        ResultSummaryRow(
            "Applied total load",
            applied_total_load,
            "N",
            "Total transverse load integrated over the loaded annulus.",
        ),
    )

    warnings: list[str] = []
    if loaded_width / a < 0.05:
        warnings.append(
            "Loaded annulus width is smaller than 5% of the plate radius; the case is near a geometrically "
            "degenerate ring load."
        )
    condition_number = float(np.linalg.cond(matrix))
    if condition_number > 1.0e10:
        warnings.append(
            f"Continuity system condition number is {condition_number:.2e}; verify the case if ro is very close to a."
        )
    if q_max < 0.0:
        warnings.append(
            "Negative q_max reverses the sign convention of the transverse response; review the load direction."
        )

    return (
        D,
        r,
        deflection,
        slope,
        radial_moment,
        circumferential_moment,
        shear_force,
        extra_rows,
        tuple(warnings),
    )


def compute_equivalent_contact_radius(contact_radius: float, thickness: float) -> tuple[float, bool]:
    """Returns the Roark-style equivalent contact radius for very small central load areas."""

    if contact_radius < 0.5 * thickness:
        return float(np.sqrt(1.6 * contact_radius**2 + thickness**2) - 0.675 * thickness), True
    return float(contact_radius), False


def solve_central_patch_load(
    *,
    inputs: CaseInputs,
    boundary_kind: BoundaryKind,
) -> tuple[
    float,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    np.ndarray,
    float,
    tuple[ResultSummaryRow, ...],
    tuple[str, ...],
]:
    """Solves a circular thin plate loaded over a small central circular area."""

    a = inputs.geometry.radius
    t = inputs.geometry.thickness
    E = inputs.material.E
    nu = inputs.material.nu
    W = float(inputs.load.point_load)
    ro = float(inputs.load.contact_radius)
    D = float(E * t**3 / (12.0 * (1.0 - nu**2)))

    if ro >= a:
        raise ValidationError("Contact radius ro must be strictly smaller than the plate radius a.")

    ro_eq, used_equivalent_radius = compute_equivalent_contact_radius(ro, t)
    if ro_eq <= 0.0:
        raise ValidationError("Equivalent contact radius must be greater than zero.")
    if ro_eq >= a:
        raise ValidationError("Equivalent contact radius must remain smaller than the plate radius a.")

    q_eq = W / (np.pi * ro_eq**2)

    matrix = np.zeros((6, 6), dtype=float)
    rhs = np.zeros(6, dtype=float)
    log_b = float(np.log(ro_eq))
    log_a = float(np.log(a))

    matrix[0] = [ro_eq**2, 1.0, -ro_eq**2 * log_b, -ro_eq**2, -log_b, -1.0]
    rhs[0] = -(q_eq * ro_eq**4) / (64.0 * D)

    matrix[1] = [
        2.0 * ro_eq,
        0.0,
        -(2.0 * ro_eq * log_b + ro_eq),
        -2.0 * ro_eq,
        -1.0 / ro_eq,
        0.0,
    ]
    rhs[1] = -(q_eq * ro_eq**3) / (16.0 * D)

    matrix[2] = [
        -2.0 * D * (1.0 + nu),
        0.0,
        D * (2.0 * (1.0 + nu) * log_b + 3.0 + nu),
        2.0 * D * (1.0 + nu),
        D * (nu - 1.0) / ro_eq**2,
        0.0,
    ]
    rhs[2] = (3.0 + nu) * q_eq * ro_eq**2 / 16.0

    matrix[3] = [0.0, 0.0, -4.0 * D / ro_eq, 0.0, 0.0, 0.0]
    rhs[3] = -(q_eq * ro_eq) / 2.0

    matrix[4] = [0.0, 0.0, a**2 * log_a, a**2, log_a, 1.0]
    rhs[4] = 0.0

    if boundary_kind is BoundaryKind.CLAMPED:
        matrix[5] = [0.0, 0.0, 2.0 * a * log_a + a, 2.0 * a, 1.0 / a, 0.0]
    elif boundary_kind is BoundaryKind.SIMPLY_SUPPORTED:
        matrix[5] = [
            0.0,
            0.0,
            -D * (2.0 * (1.0 + nu) * log_a + 3.0 + nu),
            -2.0 * D * (1.0 + nu),
            -D * (nu - 1.0) / a**2,
            0.0,
        ]
    else:
        raise ValidationError(f"Unsupported boundary kind for central patch load: {boundary_kind!r}.")

    constants = np.linalg.solve(matrix, rhs)
    coeff_inner_a, coeff_inner_b, coeff_outer_c, coeff_outer_d, coeff_outer_e, coeff_outer_f = constants

    r = np.linspace(0.0, a, inputs.n_points, dtype=float)
    inner_mask = r <= ro_eq
    inner_r = r[inner_mask]
    outer_r = r[~inner_mask]

    deflection = np.empty_like(r)
    radial_moment = np.empty_like(r)
    circumferential_moment = np.empty_like(r)

    deflection[inner_mask] = (
        q_eq * inner_r**4 / (64.0 * D) + coeff_inner_a * inner_r**2 + coeff_inner_b
    )
    radial_moment[inner_mask] = (
        -(3.0 + nu) * q_eq * inner_r**2 / 16.0 - 2.0 * D * coeff_inner_a * (1.0 + nu)
    )
    circumferential_moment[inner_mask] = (
        -(1.0 + 3.0 * nu) * q_eq * inner_r**2 / 16.0 - 2.0 * D * coeff_inner_a * (1.0 + nu)
    )

    if outer_r.size:
        log_outer_r = np.log(outer_r)
        deflection[~inner_mask] = (
            coeff_outer_c * outer_r**2 * log_outer_r
            + coeff_outer_d * outer_r**2
            + coeff_outer_e * log_outer_r
            + coeff_outer_f
        )
        radial_moment[~inner_mask] = -D * (
            coeff_outer_c * (2.0 * (1.0 + nu) * log_outer_r + 3.0 + nu)
            + 2.0 * coeff_outer_d * (1.0 + nu)
            + coeff_outer_e * (nu - 1.0) / outer_r**2
        )
        circumferential_moment[~inner_mask] = -D * (
            coeff_outer_c * (2.0 * (1.0 + nu) * log_outer_r + 1.0 + 3.0 * nu)
            + 2.0 * coeff_outer_d * (1.0 + nu)
            + coeff_outer_e * (1.0 - nu) / outer_r**2
        )

    warnings: list[str] = []
    if used_equivalent_radius:
        warnings.append(
            f"ro = {ro:.4e} m is smaller than 0.5 t; equivalent radius r0_eq = {ro_eq:.4e} m was used."
        )
    if ro_eq / a > 0.20:
        warnings.append(
            "Equivalent contact radius exceeds 20% of the plate radius; the 'very small central area' "
            "interpretation may be weak for this case."
        )
    if ro == 0.0:
        warnings.append(
            "Idealized central point load was regularized as a very small central circular area via r0_eq."
        )

    extra_rows = (
        ResultSummaryRow(
            "Equivalent contact radius r0_eq",
            ro_eq,
            "m",
            "Contact radius used internally for the small central loaded area.",
        ),
        ResultSummaryRow(
            "Applied total load W",
            W,
            "N",
            "Total load distributed over the equivalent central contact area.",
        ),
    )

    return D, r, deflection, radial_moment, circumferential_moment, ro_eq, extra_rows, tuple(warnings)
