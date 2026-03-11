"""Abstract base class for all cataloged plate cases."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np
from matplotlib.figure import Figure

from roark_plates.core.formulas import (
    bending_stress_from_moment,
    compute_axisymmetric_shear_deflection,
    compute_shear_modulus,
)
from roark_plates.core.models import BoundaryKind, CaseInputs, CaseMetadata, CaseResults, ResultSummaryRow
from roark_plates.core.plotting import (
    build_case_schematic,
    build_deflection_plot,
    build_moment_stress_plot,
    build_text_summary_plot,
)
from roark_plates.core.validation import collect_post_solution_warnings, collect_scope_warnings, validate_case_inputs
from roark_plates.reports.summary import build_summary_table


class PlateCase(ABC):
    """Common interface shared by all analytical plate cases."""

    metadata: CaseMetadata
    boundary_kind: BoundaryKind
    required_load_fields: tuple[str, ...] = ()

    def validate(self, inputs: CaseInputs) -> None:
        validate_case_inputs(
            inputs,
            expected_boundary=self.boundary_kind,
            required_load_fields=self.required_load_fields,
        )

    @abstractmethod
    def solve(self, inputs: CaseInputs) -> CaseResults:
        """Solves the case and returns a standardized result object."""

    def build_plots(self, results: CaseResults) -> dict[str, Figure]:
        if (
            results.radial_coordinate is None
            or results.deflection is None
            or results.radial_moment is None
            or results.circumferential_moment is None
            or results.radial_stress is None
            or results.circumferential_stress is None
        ):
            deflection_lines = [
                f"D = {results.flexural_rigidity:.4e} N*m",
                f"w_max = {results.max_total_deflection:.4e} m",
            ]
            if results.y_over_t is not None:
                deflection_lines.append(f"y/t = {results.y_over_t:.6f}")
            if results.iteration_count is not None:
                deflection_lines.append(f"iterations = {results.iteration_count}")
            if results.residual is not None:
                deflection_lines.append(f"residual = {results.residual:.4e}")

            stress_lines = [f"max |sigma| = {results.max_stress_abs:.4e} Pa"]
            if results.bending_stress_component is not None:
                stress_lines.append(
                    f"bending component = {results.bending_stress_component:.4e} Pa"
                )
            if results.diaphragm_stress_component is not None:
                stress_lines.append(
                    f"diaphragm component = {results.diaphragm_stress_component:.4e} Pa"
                )
            if results.governing_stress_location is not None:
                stress_lines.append(f"governing location = {results.governing_stress_location}")
            if results.converged is not None:
                stress_lines.append(f"converged = {results.converged}")

            return {
                "deflection": build_text_summary_plot(
                    f"{self.metadata.title} - maxima",
                    deflection_lines,
                ),
                "moments_stresses": build_text_summary_plot(
                    f"{self.metadata.title} - stress summary",
                    stress_lines,
                ),
            }

        return {
            "deflection": build_deflection_plot(
                results.radial_coordinate,
                results.deflection,
                f"{self.metadata.title} - deflection",
            ),
            "moments_stresses": build_moment_stress_plot(
                results.radial_coordinate,
                results.radial_moment,
                results.circumferential_moment,
                results.radial_stress,
                results.circumferential_stress,
                f"{self.metadata.title} - moments and stresses",
            ),
        }

    def build_case_figure(self, inputs: CaseInputs | None = None) -> Figure:
        return build_case_schematic(self.boundary_kind, self.metadata.title)

    def summary(self) -> str:
        return f"{self.metadata.case_id}: {self.metadata.title}"

    def _build_results(
        self,
        *,
        inputs: CaseInputs,
        flexural_rigidity: float,
        radial_coordinate: np.ndarray,
        deflection: np.ndarray,
        slope: np.ndarray | None = None,
        radial_moment: np.ndarray,
        circumferential_moment: np.ndarray,
        shear_force: np.ndarray | None = None,
        extra_summary_rows: tuple[ResultSummaryRow, ...] = (),
        extra_warnings: tuple[str, ...] = (),
        equivalent_contact_radius: float | None = None,
        physical_contact_radius: float | None = None,
        applied_total_load: float | None = None,
        foundation_reaction: np.ndarray | None = None,
        applied_load_profile: np.ndarray | None = None,
        effective_resultant_load_profile: np.ndarray | None = None,
        iteration_count: int | None = None,
        convergence_metric: float | None = None,
    ) -> CaseResults:
        bending_deflection = deflection
        bending_slope = slope
        shear_deflection: np.ndarray | None = None
        shear_slope: np.ndarray | None = None
        total_deflection = bending_deflection
        total_slope = bending_slope

        if self.metadata.shear_correction_implemented and shear_force is not None:
            shear_modulus = compute_shear_modulus(inputs.material.E, inputs.material.nu)
            shear_slope, shear_deflection = compute_axisymmetric_shear_deflection(
                radial_coordinate,
                shear_force,
                thickness=inputs.geometry.thickness,
                shear_modulus=shear_modulus,
            )
            total_deflection = bending_deflection + shear_deflection
            total_slope = shear_slope if bending_slope is None else bending_slope + shear_slope

        radial_stress = bending_stress_from_moment(radial_moment, inputs.geometry.thickness)
        circumferential_stress = bending_stress_from_moment(
            circumferential_moment,
            inputs.geometry.thickness,
        )

        max_bending_deflection = float(np.max(bending_deflection))
        max_shear_deflection = float(np.max(shear_deflection)) if shear_deflection is not None else None
        max_total_deflection = float(np.max(total_deflection))
        max_deflection = max_total_deflection
        max_radial_moment_abs = float(np.max(np.abs(radial_moment)))
        max_circumferential_moment_abs = float(np.max(np.abs(circumferential_moment)))
        max_stress_abs = float(
            np.max(np.abs(np.concatenate([radial_stress, circumferential_stress])))
        )
        warnings = collect_post_solution_warnings(inputs, max_total_deflection)
        summary_table = build_summary_table(
            flexural_rigidity=flexural_rigidity,
            max_total_deflection=max_total_deflection,
            max_radial_moment_abs=max_radial_moment_abs,
            max_circumferential_moment_abs=max_circumferential_moment_abs,
            max_stress_abs=max_stress_abs,
            max_bending_deflection=max_bending_deflection if shear_deflection is not None else None,
            max_shear_deflection=max_shear_deflection,
            extra_rows=extra_summary_rows,
        )
        warnings = warnings + extra_warnings

        return CaseResults(
            metadata=self.metadata,
            inputs=inputs,
            flexural_rigidity=flexural_rigidity,
            radial_coordinate=radial_coordinate,
            bending_deflection=bending_deflection,
            shear_deflection=shear_deflection,
            total_deflection=total_deflection,
            deflection=total_deflection,
            bending_slope=bending_slope,
            shear_slope=shear_slope,
            total_slope=total_slope,
            slope=total_slope,
            radial_moment=radial_moment,
            circumferential_moment=circumferential_moment,
            shear_force=shear_force,
            radial_stress=radial_stress,
            circumferential_stress=circumferential_stress,
            max_bending_deflection=max_bending_deflection,
            max_shear_deflection=max_shear_deflection,
            max_total_deflection=max_total_deflection,
            max_deflection=max_deflection,
            max_radial_moment_abs=max_radial_moment_abs,
            max_circumferential_moment_abs=max_circumferential_moment_abs,
            max_stress_abs=max_stress_abs,
            summary_table=summary_table,
            assumptions=self.metadata.assumptions,
            warnings=warnings,
            equivalent_contact_radius=equivalent_contact_radius,
            physical_contact_radius=physical_contact_radius,
            applied_total_load=applied_total_load,
            foundation_reaction=foundation_reaction,
            applied_load_profile=applied_load_profile,
            effective_resultant_load_profile=effective_resultant_load_profile,
            iteration_count=iteration_count,
            convergence_metric=convergence_metric,
        )

    def _build_max_only_results(
        self,
        *,
        inputs: CaseInputs,
        flexural_rigidity: float,
        max_total_deflection: float,
        max_stress_abs: float,
        max_bending_deflection: float | None = None,
        max_shear_deflection: float | None = None,
        extra_summary_rows: tuple[ResultSummaryRow, ...] = (),
        extra_warnings: tuple[str, ...] = (),
        y_over_t: float | None = None,
        solver_method: str | None = None,
        residual: float | None = None,
        converged: bool | None = None,
        iteration_count: int | None = None,
        convergence_metric: float | None = None,
        bending_stress_component: float | None = None,
        diaphragm_stress_component: float | None = None,
        governing_stress_location: str | None = None,
    ) -> CaseResults:
        warnings = collect_scope_warnings(inputs) + extra_warnings
        summary_table = build_summary_table(
            flexural_rigidity=flexural_rigidity,
            max_total_deflection=max_total_deflection,
            max_radial_moment_abs=None,
            max_circumferential_moment_abs=None,
            max_stress_abs=max_stress_abs,
            max_bending_deflection=max_bending_deflection,
            max_shear_deflection=max_shear_deflection,
            extra_rows=extra_summary_rows,
        )

        return CaseResults(
            metadata=self.metadata,
            inputs=inputs,
            flexural_rigidity=flexural_rigidity,
            radial_coordinate=None,
            bending_deflection=None,
            shear_deflection=None,
            total_deflection=None,
            deflection=None,
            bending_slope=None,
            shear_slope=None,
            total_slope=None,
            slope=None,
            radial_moment=None,
            circumferential_moment=None,
            shear_force=None,
            radial_stress=None,
            circumferential_stress=None,
            max_bending_deflection=max_bending_deflection if max_bending_deflection is not None else max_total_deflection,
            max_shear_deflection=max_shear_deflection,
            max_total_deflection=max_total_deflection,
            max_deflection=max_total_deflection,
            max_radial_moment_abs=None,
            max_circumferential_moment_abs=None,
            max_stress_abs=max_stress_abs,
            summary_table=summary_table,
            assumptions=self.metadata.assumptions,
            warnings=warnings,
            iteration_count=iteration_count,
            convergence_metric=convergence_metric,
            y_over_t=y_over_t,
            solver_method=solver_method,
            residual=residual,
            converged=converged,
            bending_stress_component=bending_stress_component,
            diaphragm_stress_component=diaphragm_stress_component,
            governing_stress_location=governing_stress_location,
        )
