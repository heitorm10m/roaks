"""Secondary Streamlit page with project summary."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import streamlit as st

from roark_plates.application import list_exposed_cases
from roark_plates.catalog import CATALOG

st.set_page_config(page_title="Roark Plates Overview", layout="wide")

st.title("Roark Plates - Overview")
st.write(
    "The current application is a catalog-based analytical solver for circular thin plates "
    "under uniform pressure or concentrated central load. Only implemented cases are shown to the user."
)

st.subheader("Implemented cases")
for case in list_exposed_cases(CATALOG):
    st.markdown(f"- `{case.metadata.case_id}`: {case.metadata.title}")

st.subheader("Engineering assumptions")
for assumption in list_exposed_cases(CATALOG)[0].metadata.assumptions:
    st.markdown(f"- {assumption}")
