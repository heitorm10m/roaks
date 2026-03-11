"""Result summary helpers."""

from __future__ import annotations

from roark_plates.core.models import ResultSummaryRow


def build_summary_table(
    flexural_rigidity: float,
    max_deflection: float,
    max_radial_moment_abs: float,
    max_circumferential_moment_abs: float,
    max_stress_abs: float,
) -> tuple[ResultSummaryRow, ...]:
    """Builds the standardized high-level result table."""

    return (
        ResultSummaryRow("Flexural rigidity D", flexural_rigidity, "N*m", "Plate flexural rigidity."),
        ResultSummaryRow("Max deflection", max_deflection, "m", "Maximum transverse deflection."),
        ResultSummaryRow(
            "Max |M_r|",
            max_radial_moment_abs,
            "N",
            "Maximum absolute radial bending moment per unit length.",
        ),
        ResultSummaryRow(
            "Max |M_theta|",
            max_circumferential_moment_abs,
            "N",
            "Maximum absolute circumferential bending moment per unit length.",
        ),
        ResultSummaryRow(
            "Max |sigma|",
            max_stress_abs,
            "Pa",
            "Maximum absolute extreme-fiber bending stress estimate.",
        ),
    )
