"""Documentation and runtime catalog alignment tests."""

from __future__ import annotations

from pathlib import Path

import yaml

from roark_plates.catalog import CATALOG


def load_documented_catalog() -> list[dict]:
    catalog_path = Path("docs/roark/cases_catalog.yaml")
    with catalog_path.open("r", encoding="utf-8") as stream:
        return yaml.safe_load(stream)


def test_documented_catalog_matches_runtime_metadata_for_implemented_cases() -> None:
    documented_entries = {
        entry["case_id"]: entry
        for entry in load_documented_catalog()
        if entry["entry_kind"] == "case" and entry["case_id"] is not None
    }

    for case in CATALOG.list_cases(implemented_only=False):
        entry = documented_entries[case.metadata.case_id]
        assert entry["solver_module"] == case.metadata.solver_module
        assert entry["documentation_file"] == case.metadata.documentation_file
        assert entry["documented"] is case.metadata.documented
        assert entry["implemented"] is case.metadata.implemented
        assert entry["verified"] is case.metadata.verified
        assert entry["exposed_in_ui"] is case.metadata.exposed_in_ui
        assert entry["shear_correction_implemented"] is case.metadata.shear_correction_implemented
        assert entry["reference_book"] == case.metadata.reference_book
        assert entry["reference_chapter"] == case.metadata.reference_chapter


def test_documented_case_files_exist() -> None:
    for entry in load_documented_catalog():
        documentation_file = entry["documentation_file"]
        if documentation_file:
            assert Path(documentation_file).is_file()
