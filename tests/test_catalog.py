"""Catalog integrity tests."""

from __future__ import annotations

from roark_plates.catalog import CATALOG, REQUIRED_METADATA_FIELDS


def test_catalog_contains_required_metadata_fields() -> None:
    for case in CATALOG.list_cases(implemented_only=False):
        metadata_fields = set(case.metadata.__dataclass_fields__.keys())
        assert metadata_fields == REQUIRED_METADATA_FIELDS


def test_eighteen_active_circular_cases_are_registered() -> None:
    case_ids = [case.metadata.case_id for case in CATALOG.list_cases()]
    assert case_ids == [
        "plate.circular.annular_linear_clamped",
        "plate.circular.annular_linear_ss",
        "plate.circular.annular_parabolic_clamped",
        "plate.circular.annular_parabolic_ss",
        "plate.circular.annular_uniform_clamped",
        "plate.circular.annular_uniform_ss",
        "plate.circular.central_load_clamped",
        "plate.circular.central_load_ss",
        "plate.circular.foundation_uniform_clamped",
        "plate.circular.foundation_uniform_ss",
        "plate.circular.linear_pressure_clamped",
        "plate.circular.linear_pressure_ss",
        "plate.circular.parabolic_pressure_clamped",
        "plate.circular.parabolic_pressure_ss",
        "plate.circular.uniform_clamped",
        "plate.circular.uniform_clamped_large_deflection",
        "plate.circular.uniform_ss",
        "plate.circular.uniform_ss_large_deflection",
    ]
