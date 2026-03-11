"""Numerical regression benchmarks for implemented circular plate cases."""

from __future__ import annotations

from dataclasses import dataclass

from roark_plates.core.models import BoundaryKind


@dataclass(frozen=True, slots=True)
class CircularCaseBenchmark:
    case_id: str
    boundary_kind: BoundaryKind
    flexural_rigidity: float
    max_deflection: float
    max_bending_deflection: float
    moment_field: str
    moment_index: int
    moment_value: float
    stress_field: str
    stress_index: int
    stress_value: float
    max_shear_deflection: float | None = None
    q: float | None = None
    q_max: float | None = None
    foundation_modulus: float | None = None
    point_load: float | None = None
    contact_radius: float | None = None
    load_start_radius: float | None = None
    equivalent_contact_radius: float | None = None
    edge_shear: float | None = None
    iteration_count: int | None = None
    convergence_metric_max: float | None = None
    n_points: int = 401


@dataclass(frozen=True, slots=True)
class LargeDeflectionCaseBenchmark:
    case_id: str
    boundary_kind: BoundaryKind
    q: float
    flexural_rigidity: float
    y_over_t: float
    max_deflection: float
    max_stress: float
    bending_stress_component: float
    diaphragm_stress_component: float
    governing_stress_location: str
    iterations: int
    residual_max: float
    n_points: int = 401


CIRCULAR_CASE_BENCHMARKS: tuple[CircularCaseBenchmark, ...] = (
    CircularCaseBenchmark(
        case_id="plate.circular.foundation_uniform_ss",
        boundary_kind=BoundaryKind.SIMPLY_SUPPORTED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.000911746639294169,
        max_bending_deflection=0.0009113431493333091,
        max_shear_deflection=4.03489960859944e-07,
        moment_field="radial_moment",
        moment_index=0,
        moment_value=224.95989083120367,
        stress_field="radial_stress",
        stress_index=0,
        stress_value=13497593.44987222,
        q=5_000.0,
        foundation_modulus=1.0e6,
        edge_shear=-1145.0462595051501,
        iteration_count=14,
        convergence_metric_max=1.0e-8,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.foundation_uniform_clamped",
        boundary_kind=BoundaryKind.CLAMPED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.00024637976199959853,
        max_bending_deflection=0.0002459295716261266,
        max_shear_deflection=4.5019037347188445e-07,
        moment_field="radial_moment",
        moment_index=-1,
        moment_value=-152.39161879743614,
        stress_field="radial_stress",
        stress_index=-1,
        stress_value=-9143497.127846168,
        q=5_000.0,
        foundation_modulus=1.0e6,
        edge_shear=-1229.3971090208981,
        iteration_count=15,
        convergence_metric_max=1.0e-8,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.annular_uniform_ss",
        boundary_kind=BoundaryKind.SIMPLY_SUPPORTED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.0006862336739994585,
        max_bending_deflection=0.000685979809028728,
        max_shear_deflection=2.5386497073053775e-07,
        moment_field="radial_moment",
        moment_index=0,
        moment_value=149.65360242817994,
        stress_field="radial_stress",
        stress_index=0,
        stress_value=8979216.145690795,
        q_max=5_000.0,
        load_start_radius=0.2,
        edge_shear=-1050.0,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.annular_uniform_clamped",
        boundary_kind=BoundaryKind.CLAMPED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.00013498367399945846,
        max_bending_deflection=0.00013472980902872793,
        max_shear_deflection=2.5386497073053775e-07,
        moment_field="radial_moment",
        moment_index=-1,
        moment_value=-110.25000000000001,
        stress_field="radial_stress",
        stress_index=-1,
        stress_value=-6615000.000000001,
        q_max=5_000.0,
        load_start_radius=0.2,
        edge_shear=-1050.0,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.annular_linear_ss",
        boundary_kind=BoundaryKind.SIMPLY_SUPPORTED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.0002675181830983088,
        max_bending_deflection=0.00026742602546283624,
        max_shear_deflection=9.215763547257882e-08,
        moment_field="radial_moment",
        moment_index=0,
        moment_value=56.173643904848916,
        stress_field="radial_stress",
        stress_index=0,
        stress_value=3370418.634290935,
        q_max=5_000.0,
        load_start_radius=0.2,
        edge_shear=-600.0,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.annular_linear_clamped",
        boundary_kind=BoundaryKind.CLAMPED,
        flexural_rigidity=19230.769230769234,
        max_deflection=4.10181830983088e-05,
        max_bending_deflection=4.092602546283622e-05,
        max_shear_deflection=9.215763547257882e-08,
        moment_field="radial_moment",
        moment_index=-1,
        moment_value=-45.30000000000001,
        stress_field="radial_stress",
        stress_index=-1,
        stress_value=-2718000.0000000005,
        q_max=5_000.0,
        load_start_radius=0.2,
        edge_shear=-600.0,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.annular_parabolic_ss",
        boundary_kind=BoundaryKind.SIMPLY_SUPPORTED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.0001451660380823967,
        max_bending_deflection=0.00014511782767492526,
        max_shear_deflection=4.821040747144195e-08,
        moment_field="radial_moment",
        moment_index=160,
        moment_value=29.964202031717036,
        stress_field="radial_stress",
        stress_index=160,
        stress_value=1797852.121903022,
        q_max=5_000.0,
        load_start_radius=0.2,
        edge_shear=-424.99999999999994,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.annular_parabolic_clamped",
        boundary_kind=BoundaryKind.CLAMPED,
        flexural_rigidity=19230.769230769234,
        max_deflection=1.8416038082396738e-05,
        max_bending_deflection=1.8367827674925296e-05,
        max_shear_deflection=4.821040747144195e-08,
        moment_field="radial_moment",
        moment_index=-1,
        moment_value=-25.34999999999999,
        stress_field="radial_stress",
        stress_index=-1,
        stress_value=-1520999.9999999993,
        q_max=5_000.0,
        load_start_radius=0.2,
        edge_shear=-424.99999999999994,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.linear_pressure_ss",
        boundary_kind=BoundaryKind.SIMPLY_SUPPORTED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.0005252063498511903,
        max_bending_deflection=0.0005249999999999999,
        max_shear_deflection=2.0634985119047617e-07,
        moment_field="radial_moment",
        moment_index=0,
        moment_value=119.44444444444444,
        stress_field="radial_stress",
        stress_index=0,
        stress_value=7166666.666666666,
        q_max=5_000.0,
        edge_shear=-833.3333333333334,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.linear_pressure_clamped",
        boundary_kind=BoundaryKind.CLAMPED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.00010853968318452379,
        max_bending_deflection=0.00010833333333333331,
        max_shear_deflection=2.0634985119047617e-07,
        moment_field="radial_moment",
        moment_index=-1,
        moment_value=-83.33333333333333,
        stress_field="radial_stress",
        stress_index=-1,
        stress_value=-5000000.0,
        q_max=5_000.0,
        edge_shear=-833.3333333333334,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.parabolic_pressure_ss",
        boundary_kind=BoundaryKind.SIMPLY_SUPPORTED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.00031695634993179564,
        max_bending_deflection=0.00031684027777777776,
        max_shear_deflection=1.1607215401785713e-07,
        moment_field="radial_moment",
        moment_index=0,
        moment_value=69.01041666666667,
        stress_field="radial_stress",
        stress_index=0,
        stress_value=4140625.0,
        q_max=5_000.0,
        edge_shear=-625.0,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.parabolic_pressure_clamped",
        boundary_kind=BoundaryKind.CLAMPED,
        flexural_rigidity=19230.769230769234,
        max_deflection=5.6539683265128967e-05,
        max_bending_deflection=5.642361111111111e-05,
        max_shear_deflection=1.1607215401785713e-07,
        moment_field="radial_moment",
        moment_index=-1,
        moment_value=-52.08333333333333,
        stress_field="radial_stress",
        stress_index=-1,
        stress_value=-3125000.0,
        q_max=5_000.0,
        edge_shear=-625.0,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.central_load_ss",
        boundary_kind=BoundaryKind.SIMPLY_SUPPORTED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.000656442511880773,
        max_bending_deflection=0.000656442511880773,
        moment_field="radial_moment",
        moment_index=0,
        moment_value=600.5498222638215,
        stress_field="radial_stress",
        stress_index=0,
        stress_value=36032989.33582929,
        point_load=1_000.0,
        contact_radius=0.0,
        equivalent_contact_radius=0.0032499999999999994,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.central_load_clamped",
        boundary_kind=BoundaryKind.CLAMPED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.00025856355952146693,
        max_bending_deflection=0.00025856355952146693,
        moment_field="radial_moment",
        moment_index=-1,
        moment_value=-79.57579047186125,
        stress_field="radial_stress",
        stress_index=0,
        stress_value=31258441.90751761,
        point_load=1_000.0,
        contact_radius=0.0,
        equivalent_contact_radius=0.0032499999999999994,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.uniform_ss",
        boundary_kind=BoundaryKind.SIMPLY_SUPPORTED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.0010356205357142855,
        max_bending_deflection=0.0010351562499999998,
        max_shear_deflection=4.6428571428571395e-07,
        moment_field="radial_moment",
        moment_index=0,
        moment_value=257.8125,
        stress_field="radial_stress",
        stress_index=0,
        stress_value=15468750.0,
        q=5_000.0,
        edge_shear=-1250.0,
    ),
    CircularCaseBenchmark(
        case_id="plate.circular.uniform_clamped",
        boundary_kind=BoundaryKind.CLAMPED,
        flexural_rigidity=19230.769230769234,
        max_deflection=0.00025437053571428567,
        max_bending_deflection=0.00025390624999999995,
        max_shear_deflection=4.6428571428571395e-07,
        moment_field="radial_moment",
        moment_index=-1,
        moment_value=-156.24999999999997,
        stress_field="radial_stress",
        stress_index=-1,
        stress_value=-9374999.999999998,
        q=5_000.0,
        edge_shear=-1250.0,
    ),
)


LARGE_DEFLECTION_BENCHMARKS: tuple[LargeDeflectionCaseBenchmark, ...] = (
    LargeDeflectionCaseBenchmark(
        case_id="plate.circular.uniform_ss_large_deflection",
        boundary_kind=BoundaryKind.SIMPLY_SUPPORTED,
        q=50_000.0,
        flexural_rigidity=19230.769230769234,
        y_over_t=0.8603104160634701,
        max_deflection=0.008603104160634702,
        max_stress=146086064.9704275,
        bending_stress_component=127807715.41038913,
        diaphragm_stress_component=18278349.560038388,
        governing_stress_location="center",
        iterations=5,
        residual_max=1.0e-12,
    ),
    LargeDeflectionCaseBenchmark(
        case_id="plate.circular.uniform_clamped_large_deflection",
        boundary_kind=BoundaryKind.CLAMPED,
        q=50_000.0,
        flexural_rigidity=19230.769230769234,
        y_over_t=0.25173101729309044,
        max_deflection=0.0025173101729309044,
        max_stress=120830888.30068341,
        bending_stress_component=120830888.30068341,
        diaphragm_stress_component=0.0,
        governing_stress_location="edge",
        iterations=3,
        residual_max=1.0e-12,
    ),
)
