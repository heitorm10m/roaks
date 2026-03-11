"""Case catalog registry."""

from __future__ import annotations

from dataclasses import fields
from typing import Iterable

from roark_plates.cases import CircularUniformClampedCase, CircularUniformSimplySupportedCase
from roark_plates.cases.base import PlateCase
from roark_plates.core.exceptions import CatalogError
from roark_plates.core.models import CaseMetadata


REQUIRED_METADATA_FIELDS = {
    "case_id",
    "title",
    "family",
    "geometry",
    "boundary_condition",
    "loading_type",
    "source_reference",
    "assumptions",
    "required_inputs",
    "output_fields",
    "solver_class",
    "implemented",
}


class CaseCatalog:
    """In-memory registry of implemented analytical cases."""

    def __init__(self, cases: Iterable[PlateCase]) -> None:
        self._cases: dict[str, PlateCase] = {}
        metadata_fields = {field.name for field in fields(CaseMetadata)}
        if metadata_fields != REQUIRED_METADATA_FIELDS:
            raise CatalogError("CaseMetadata fields do not match the expected catalog contract.")

        for case in cases:
            case_id = case.metadata.case_id
            if case_id in self._cases:
                raise CatalogError(f"Duplicate catalog registration for case_id='{case_id}'.")
            self._cases[case_id] = case

    def get(self, case_id: str) -> PlateCase:
        try:
            return self._cases[case_id]
        except KeyError as exc:
            raise CatalogError(f"Case '{case_id}' is not registered in the catalog.") from exc

    def list_cases(self, implemented_only: bool = True) -> list[PlateCase]:
        cases = list(self._cases.values())
        if implemented_only:
            cases = [case for case in cases if case.metadata.implemented]
        return sorted(cases, key=lambda case: case.metadata.case_id)

    def as_table_rows(self) -> list[dict[str, str | bool]]:
        return [
            {
                "case_id": case.metadata.case_id,
                "title": case.metadata.title,
                "boundary_condition": case.metadata.boundary_condition,
                "loading_type": case.metadata.loading_type,
                "implemented": case.metadata.implemented,
            }
            for case in self.list_cases(implemented_only=False)
        ]


CATALOG = CaseCatalog(
    cases=[
        CircularUniformSimplySupportedCase(),
        CircularUniformClampedCase(),
    ]
)
