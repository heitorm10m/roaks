"""Catalog integrity tests."""

from __future__ import annotations

from roark_plates.catalog import CATALOG, REQUIRED_METADATA_FIELDS


def test_catalog_contains_required_metadata_fields() -> None:
    for case in CATALOG.list_cases(implemented_only=False):
        metadata_fields = set(case.metadata.__dataclass_fields__.keys())
        assert metadata_fields == REQUIRED_METADATA_FIELDS


def test_only_two_mvp_cases_are_registered() -> None:
    case_ids = [case.metadata.case_id for case in CATALOG.list_cases()]
    assert case_ids == [
        "plate.circular.uniform_clamped",
        "plate.circular.uniform_ss",
    ]
