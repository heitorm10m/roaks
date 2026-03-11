# Roark Plates

`roaks` is a catalog-based Python application for analytical thin-plate cases inspired by *Roark's Formulas for Stress and Strain*.

This first version is intentionally narrow:

- domain restricted to plates only;
- no generic geometry builder;
- no beams, shells, tubes, or columns;
- only cataloged analytical cases can be executed.

## MVP scope

Implemented cases:

1. Circular plate, constant thickness, uniform load, simply supported edge.
2. Circular plate, constant thickness, uniform load, clamped edge.

For each case the application:

- validates inputs and scope assumptions;
- computes flexural rigidity `D = E*t^3 / (12*(1 - nu^2))`;
- returns radial fields `w(r)`, `M_r(r)`, `M_theta(r)`, `sigma_r(r)`, `sigma_theta(r)`;
- reports maxima in a standard result object;
- renders a case schematic and 2D plots;
- includes automated tests for the current MVP.

## Project layout

```text
roaks/
├── app/
├── docs/
├── src/roark_plates/
├── tests/
├── pyproject.toml
└── README.md
```

## Installation

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip
python -m pip install -e .[dev]
```

## Run the Streamlit interface

```bash
streamlit run app/streamlit_app.py
```

## Run the test suite

```bash
pytest
```

## Engineering notes

- Theory: thin isotropic Kirchhoff-Love plates with small deflection assumptions.
- Units: consistent SI is assumed throughout.
- Sign convention: downward transverse pressure yields positive deflection; bending moments and stresses preserve solver sign.
- This tool is for analytical consultation and early-stage engineering screening, not final design sign-off.

## Next recommended steps

1. Add more circular cases from the same Roark chapter before introducing new geometries.
2. Add explicit source page mapping once the exact Roark edition is frozen for the project.
3. Add report export and future surface visualization for cases that require 2D fields.
