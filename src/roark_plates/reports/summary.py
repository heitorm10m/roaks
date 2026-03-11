"""Result summary helpers."""

from __future__ import annotations

from roark_plates.core.models import ResultSummaryRow


def build_summary_table(
    flexural_rigidity: float,
    max_total_deflection: float,
    max_radial_moment_abs: float | None,
    max_circumferential_moment_abs: float | None,
    max_stress_abs: float,
    max_bending_deflection: float | None = None,
    max_shear_deflection: float | None = None,
    extra_rows: tuple[ResultSummaryRow, ...] = (),
) -> tuple[ResultSummaryRow, ...]:
    """Builds the standardized high-level result table."""

    rows = (
        ResultSummaryRow("Flexural rigidity D", flexural_rigidity, "N*m", "Plate flexural rigidity."),
        ResultSummaryRow(
            "Max total deflection",
            max_total_deflection,
            "m",
            "Maximum total transverse deflection including implemented shear correction when available.",
        ),
        ResultSummaryRow(
            "Max |sigma|",
            max_stress_abs,
            "Pa",
            "Maximum absolute extreme-fiber bending stress estimate.",
        ),
    )
    if max_radial_moment_abs is not None:
        rows += (
            ResultSummaryRow(
                "Max |M_r|",
                max_radial_moment_abs,
                "N",
                "Maximum absolute radial bending moment per unit length.",
            ),
        )
    if max_circumferential_moment_abs is not None:
        rows += (
            ResultSummaryRow(
                "Max |M_theta|",
                max_circumferential_moment_abs,
                "N",
                "Maximum absolute circumferential bending moment per unit length.",
            ),
        )
    if max_bending_deflection is not None:
        rows += (
            ResultSummaryRow(
                "Max bending deflection",
                max_bending_deflection,
                "m",
                "Maximum bending-only transverse deflection.",
            ),
        )
    if max_shear_deflection is not None:
        rows += (
            ResultSummaryRow(
                "Max shear deflection",
                max_shear_deflection,
                "m",
                "Maximum additional transverse deflection due to shear correction.",
            ),
        )
    return rows + extra_rows
