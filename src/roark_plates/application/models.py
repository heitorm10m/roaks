"""Application-layer view models."""

from __future__ import annotations

from dataclasses import dataclass

from matplotlib.figure import Figure

from roark_plates.core.models import CaseResults


@dataclass(frozen=True, slots=True)
class CaseView:
    case_id: str
    title: str
    documentation_file: str
    reference: str
    assumptions: tuple[str, ...]
    required_inputs: tuple[str, ...]
    documented: bool
    implemented: bool
    verified: bool
    exposed_in_ui: bool


@dataclass(frozen=True, slots=True)
class ResultMetricView:
    label: str
    value: str


@dataclass(frozen=True, slots=True)
class ResultView:
    raw_results: CaseResults
    metrics: tuple[ResultMetricView, ...]
    summary_rows: tuple[dict[str, str | float], ...]
    warnings: tuple[str, ...]
    plots: dict[str, Figure]
