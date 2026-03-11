"""Reusable Streamlit widgets for the plate-case browser."""

from __future__ import annotations

import streamlit as st

from roark_plates.application import (
    build_case_inputs as build_case_inputs_for_ui,
    build_case_view,
    build_result_view,
)
from roark_plates.catalog.registry import CaseCatalog
from roark_plates.cases.base import PlateCase
from roark_plates.core.models import CaseInputs


def render_case_catalog(catalog: CaseCatalog) -> None:
    """Renders the implemented case catalog."""

    st.subheader("Catalog")
    st.dataframe(catalog.as_table_rows(), use_container_width=True, hide_index=True)


def render_case_metadata(case: PlateCase) -> None:
    """Renders the selected case metadata and assumptions."""

    metadata = build_case_view(case)
    st.subheader("Selected case")
    st.markdown(f"**Title:** {metadata.title}")
    st.markdown(f"**Case ID:** `{metadata.case_id}`")
    st.markdown(f"**Documentation:** `{metadata.documentation_file}`")
    st.markdown(f"**Reference:** {metadata.reference}")
    st.markdown(
        "**Status:** "
        f"documented=`{metadata.documented}` | "
        f"implemented=`{metadata.implemented}` | "
        f"verified=`{metadata.verified}` | "
        f"exposed_in_ui=`{metadata.exposed_in_ui}`"
    )
    st.markdown("**Assumptions and limits**")
    for assumption in metadata.assumptions:
        st.markdown(f"- {assumption}")


def build_case_inputs(case: PlateCase) -> CaseInputs:
    """Builds the current case input object from the Streamlit form."""

    case_view = build_case_view(case)
    st.subheader("Inputs")
    a = st.number_input("Radius a [m]", min_value=1e-6, value=0.50, format="%.6f")
    t = st.number_input("Thickness t [m]", min_value=1e-6, value=0.010, format="%.6f")
    E = st.number_input("Elastic modulus E [Pa]", min_value=1.0, value=210.0e9, format="%.6e")
    nu = st.number_input("Poisson ratio nu [-]", min_value=0.001, max_value=0.499, value=0.30, format="%.4f")
    q = None
    q_max = None
    point_load = None
    contact_radius = None
    load_start_radius = None
    foundation_modulus = None
    if "q" in case_view.required_inputs:
        q = st.number_input("Uniform pressure q [Pa]", value=5_000.0, format="%.6f")
    if "k_f" in case_view.required_inputs:
        foundation_modulus = st.number_input(
            "Foundation modulus k_f [N/m^3]",
            min_value=0.0,
            value=1.0e8,
            format="%.6e",
        )
    if "q_max" in case_view.required_inputs:
        q_max = st.number_input("Maximum edge pressure q_max [Pa]", value=5_000.0, format="%.6f")
    if "W" in case_view.required_inputs:
        point_load = st.number_input("Total load W [N]", value=1_000.0, format="%.6f")
        contact_radius = st.number_input("Contact radius ro [m]", min_value=0.0, value=0.0, format="%.6f")
    elif "ro" in case_view.required_inputs:
        load_start_radius = st.number_input(
            "Load start radius ro [m]",
            min_value=0.0,
            value=0.25 * a,
            format="%.6f",
        )
    n_points = st.slider("Radial samples", min_value=51, max_value=2001, value=301, step=50)

    return build_case_inputs_for_ui(
        case,
        radius=a,
        thickness=t,
        elastic_modulus=E,
        poisson_ratio=nu,
        radial_samples=n_points,
        uniform_pressure=q,
        maximum_edge_pressure=q_max,
        total_load=point_load,
        contact_radius=contact_radius,
        load_start_radius=load_start_radius,
        foundation_modulus=foundation_modulus,
    )


def render_results(case: PlateCase, results) -> None:
    """Renders standardized results, warnings, and plots."""

    result_view = build_result_view(case, results)
    st.markdown("---")
    st.subheader("Numerical results")

    col_1, col_2, col_3, col_4 = st.columns(4)
    metric_columns = (col_1, col_2, col_3, col_4)
    for column, metric in zip(metric_columns, result_view.metrics, strict=True):
        column.metric(metric.label, metric.value)

    if result_view.warnings:
        for warning in result_view.warnings:
            st.warning(warning)

    st.markdown("**Summary table**")
    st.dataframe(
        result_view.summary_rows,
        use_container_width=True,
        hide_index=True,
    )

    plot_left, plot_right = st.columns(2)
    with plot_left:
        st.pyplot(result_view.plots["deflection"], use_container_width=True)
    with plot_right:
        st.pyplot(result_view.plots["moments_stresses"], use_container_width=True)
