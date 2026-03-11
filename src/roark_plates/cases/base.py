"""Abstract base class for all cataloged plate cases."""

from __future__ import annotations

from abc import ABC, abstractmethod

import numpy as np
from matplotlib.figure import Figure

from roark_plates.core.formulas import bending_stress_from_moment
from roark_plates.core.models import BoundaryKind, CaseInputs, CaseMetadata, CaseResults
from roark_plates.core.plotting import build_case_schematic, build_deflection_plot, build_moment_stress_plot
from roark_plates.core.validation import collect_post_solution_warnings, validate_case_inputs
from roark_plates.reports.summary import build_summary_table


class PlateCase(ABC):
    """Common interface shared by all analytical plate cases."""

    metadata: CaseMetadata
    boundary_kind: BoundaryKind

    def validate(self, inputs: CaseInputs) -> None:
        validate_case_inputs(inputs, expected_boundary=self.boundary_kind)

    @abstractmethod
    def solve(self, inputs: CaseInputs) -> CaseResults:
        """Solves the case and returns a standardized result object."""

    def build_plots(self, results: CaseResults) -> dict[str, Figure]:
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
        radial_moment: np.ndarray,
        circumferential_moment: np.ndarray,
    ) -> CaseResults:
        radial_stress = bending_stress_from_moment(radial_moment, inputs.geometry.thickness)
        circumferential_stress = bending_stress_from_moment(
            circumferential_moment,
            inputs.geometry.thickness,
        )

        max_deflection = float(np.max(deflection))
        max_radial_moment_abs = float(np.max(np.abs(radial_moment)))
        max_circumferential_moment_abs = float(np.max(np.abs(circumferential_moment)))
        max_stress_abs = float(
            np.max(np.abs(np.concatenate([radial_stress, circumferential_stress])))
        )
        warnings = collect_post_solution_warnings(inputs, max_deflection)
        summary_table = build_summary_table(
            flexural_rigidity=flexural_rigidity,
            max_deflection=max_deflection,
            max_radial_moment_abs=max_radial_moment_abs,
            max_circumferential_moment_abs=max_circumferential_moment_abs,
            max_stress_abs=max_stress_abs,
        )

        return CaseResults(
            metadata=self.metadata,
            inputs=inputs,
            flexural_rigidity=flexural_rigidity,
            radial_coordinate=radial_coordinate,
            deflection=deflection,
            radial_moment=radial_moment,
            circumferential_moment=circumferential_moment,
            radial_stress=radial_stress,
            circumferential_stress=circumferential_stress,
            max_deflection=max_deflection,
            max_radial_moment_abs=max_radial_moment_abs,
            max_circumferential_moment_abs=max_circumferential_moment_abs,
            max_stress_abs=max_stress_abs,
            summary_table=summary_table,
            assumptions=self.metadata.assumptions,
            warnings=warnings,
        )
