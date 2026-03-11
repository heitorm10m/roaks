"""Streamlit entry point for the Roark Plates MVP."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if str(SRC) not in sys.path:
    sys.path.insert(0, str(SRC))

import streamlit as st

from roark_plates.application import get_case, list_exposed_cases, solve_case
from roark_plates.catalog import CATALOG
from roark_plates.core.exceptions import PlateModelError
from widgets.case_form import build_case_inputs, render_case_catalog, render_case_metadata, render_results

st.set_page_config(page_title="Roark Plates", layout="wide")

st.title("Roark Plates")
st.caption("Catalog-based analytical circular plate cases. Only implemented cases are selectable.")

implemented_cases = list_exposed_cases(CATALOG)
selected_case_id = st.sidebar.selectbox(
    "Implemented case",
    options=[case.metadata.case_id for case in implemented_cases],
    format_func=lambda case_id: get_case(case_id, CATALOG).metadata.title,
)
selected_case = get_case(selected_case_id, CATALOG)

st.sidebar.markdown("### Scope")
st.sidebar.write("Plates only. No generic geometry builder. No non-catalog cases.")

overview_tab, solver_tab = st.tabs(["Project overview", "Case solver"])

with overview_tab:
    st.subheader("Current scope")
    st.write(
        "This MVP implements four circular plate benchmarks under uniform pressure or concentrated "
        "central load, keeping the architecture open for future catalog expansion."
    )
    render_case_catalog(CATALOG)

with solver_tab:
    left, right = st.columns([1.1, 1.3])

    with left:
        render_case_metadata(selected_case)
        case_inputs = build_case_inputs(selected_case)
        run_case = st.button("Run case", type="primary", use_container_width=True)

    with right:
        st.subheader("Case schematic")
        st.pyplot(selected_case.build_case_figure(), use_container_width=True)
        st.info("Results appear below after execution.")

    if run_case:
        try:
            results = solve_case(selected_case, case_inputs)
        except PlateModelError as exc:
            st.error(str(exc))
        else:
            render_results(selected_case, results)
