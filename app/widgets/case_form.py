"""Reusable Streamlit widgets for the plate-case browser."""

from __future__ import annotations

import streamlit as st

from roark_plates.catalog.registry import CaseCatalog
from roark_plates.cases.base import PlateCase
from roark_plates.core.models import BoundaryCondition, CaseInputs, Geometry, Load, Material


def render_case_catalog(catalog: CaseCatalog) -> None:
    """Renders the implemented case catalog."""

    st.subheader("Catalog")
    st.dataframe(catalog.as_table_rows(), use_container_width=True, hide_index=True)


def render_case_metadata(case: PlateCase) -> None:
    """Renders the selected case metadata and assumptions."""

    metadata = case.metadata
    st.subheader("Selected case")
    st.markdown(f"**Title:** {metadata.title}")
    st.markdown(f"**Case ID:** `{metadata.case_id}`")
    st.markdown(f"**Reference:** {metadata.source_reference}")
    st.markdown("**Assumptions and limits**")
    for assumption in metadata.assumptions:
        st.markdown(f"- {assumption}")


def build_case_inputs(case: PlateCase) -> CaseInputs:
    """Builds the current case input object from the Streamlit form."""

    st.subheader("Inputs")
    a = st.number_input("Radius a [m]", min_value=1e-6, value=0.50, format="%.6f")
    t = st.number_input("Thickness t [m]", min_value=1e-6, value=0.010, format="%.6f")
    E = st.number_input("Elastic modulus E [Pa]", min_value=1.0, value=210.0e9, format="%.6e")
    nu = st.number_input("Poisson ratio nu [-]", min_value=0.001, max_value=0.499, value=0.30, format="%.4f")
    q = st.number_input("Uniform pressure q [Pa]", value=5_000.0, format="%.6f")
    n_points = st.slider("Radial samples", min_value=51, max_value=2001, value=301, step=50)

    return CaseInputs(
        material=Material(E=E, nu=nu),
        geometry=Geometry(radius=a, thickness=t),
        load=Load(q=q),
        boundary_condition=BoundaryCondition(
            kind=case.boundary_kind,
            description=case.metadata.boundary_condition,
        ),
        n_points=n_points,
    )


def render_results(case: PlateCase, results) -> None:
    """Renders standardized results, warnings, and plots."""

    st.markdown("---")
    st.subheader("Numerical results")

    col_1, col_2, col_3, col_4 = st.columns(4)
    col_1.metric("D [N*m]", f"{results.flexural_rigidity:.4e}")
    col_2.metric("w_max [m]", f"{results.max_deflection:.4e}")
    col_3.metric("max |M_r| [N]", f"{results.max_radial_moment_abs:.4e}")
    col_4.metric("max |sigma| [Pa]", f"{results.max_stress_abs:.4e}")

    if results.warnings:
        for warning in results.warnings:
            st.warning(warning)

    st.markdown("**Summary table**")
    st.dataframe(
        [
            {
                "label": row.label,
                "value": row.value,
                "unit": row.unit,
                "description": row.description,
            }
            for row in results.summary_table
        ],
        use_container_width=True,
        hide_index=True,
    )

    plots = case.build_plots(results)
    plot_left, plot_right = st.columns(2)
    with plot_left:
        st.pyplot(plots["deflection"], use_container_width=True)
    with plot_right:
        st.pyplot(plots["moments_stresses"], use_container_width=True)
