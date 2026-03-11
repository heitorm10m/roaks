# Roark Plates

`roaks` is a catalog-based Python application for analytical thin-plate cases inspired by *Roark's Formulas for Stress and Strain*.

The repository is documentation-driven: `docs/roark/` is the structured source of truth for the supported case scope, case records, and reference traceability policy.

The canonical external source currently used by the project is the user-provided
PDF recorded in `docs/roark/chapter_11_source_manifest.yaml`. The repository keeps
derived notes and case mappings only; it does not embed the full copyrighted
chapter text or full Roark tables verbatim.

This first version is intentionally narrow:

- domain restricted to plates only;
- no generic geometry builder;
- no beams, shells, tubes, or columns;
- only cataloged analytical cases can be executed.

## MVP scope

Implemented cases:

1. Circular plate, constant thickness, uniform load, simply supported edge.
2. Circular plate, constant thickness, uniform load, clamped edge.
3. Circular plate, concentrated central load, simply supported edge.
4. Circular plate, concentrated central load, clamped edge.
5. Circular plate, linearly increasing pressure from center to edge, simply supported edge.
6. Circular plate, linearly increasing pressure from center to edge, clamped edge.
7. Circular plate, parabolically increasing pressure from center to edge, simply supported edge.
8. Circular plate, parabolically increasing pressure from center to edge, clamped edge.
9. Circular plate, uniform pressure applied only from `ro` to `a`, simply supported edge.
10. Circular plate, uniform pressure applied only from `ro` to `a`, clamped edge.
11. Circular plate, linearly increasing pressure from `ro` to `a`, simply supported edge.
12. Circular plate, linearly increasing pressure from `ro` to `a`, clamped edge.
13. Circular plate, parabolically increasing pressure from `ro` to `a`, simply supported edge.
14. Circular plate, parabolically increasing pressure from `ro` to `a`, clamped edge.
15. Circular plate, uniform load over the full plate on Winkler foundation, simply supported edge.
16. Circular plate, uniform load over the full plate on Winkler foundation, clamped edge.
17. Circular plate, uniform load over the full plate, simply supported edge, large deflection / diaphragm stress.
18. Circular plate, uniform load over the full plate, fixed edge interpreted as fixed but not held, large deflection / diaphragm stress.

Status terms used across the project:

- `documented`: the case has a formal project record under `docs/roark/`;
- `implemented`: the solver exists in the runtime catalog;
- `verified`: the implemented solver is covered by automated regression checks;
- `exposed_in_ui`: the case is intentionally selectable in Streamlit.

For each case the application:

- validates inputs and scope assumptions;
- computes flexural rigidity `D = E*t^3 / (12*(1 - nu^2))`;
- returns radial fields `w_bending(r)`, `w_total(r)` and legacy alias `w(r)`;
- returns `w_shear(r)` for the distributed axisymmetric circular cases where Chapter 11.3-style shear correction is implemented;
- returns `foundation_reaction(r)`, `applied_load_profile(r)`, `effective_resultant_load_profile(r)`, and convergence metadata for the controlled Winkler-foundation cases;
- returns maximum-only nonlinear outputs (`y/t`, `w_max`, `sigma_max`, convergence info) for the controlled 11.11 large-deflection cases;
- returns `dw/dr` and `Q_r(r)` when they are part of the documented case output;
- reports maxima in a standard result object;
- renders a case schematic and 2D plots;
- includes automated tests for the current MVP.

## Project layout

```text
roaks/
├── AGENTS.md
├── app/
├── docs/
│   └── roark/
├── src/roark_plates/application/
├── src/roark_plates/
├── tests/
├── pyproject.toml
└── README.md
```

## Runtime layering

The repository is kept ready for a future executable front end by preserving three layers:

- engineering core: formulas, units, validation, typed models, solvers, catalog;
- application layer: case selection, standardized input assembly, solver execution, result preparation;
- interface layer: Streamlit today, desktop UI in a future phase.

The current Streamlit code should remain a thin collector/renderer over the application layer.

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
- Shear correction: Chapter 11.3-style additive shear deflection is implemented only for the documented distributed axisymmetric circular cases with explicit `Q_r(r)` support; the concentrated central-load family remains bending-only for now.
- Elastic foundation: the first Chapter 11.6 implementation is restricted to full-plate uniform loading on a Winkler foundation and uses a controlled iterative reaction update projected onto the documented `{uniform, linear, parabolic}` axisymmetric basis.
- Large deflection: the first Chapter 11.11 implementation is restricted to full-plate uniform loading and uses scalar documented maximum relations; it does not expose general nonlinear plate fields.
- Units: consistent SI is assumed throughout.
- Sign convention: downward transverse pressure yields positive deflection; bending moments and stresses preserve solver sign.
- This tool is for analytical consultation and early-stage engineering screening, not final design sign-off.
- Reference metadata is explicit in both code and `docs/roark/`; edition, table, and page are marked as pending until frozen.

## Next recommended steps

1. Freeze the exact Roark edition/table/page mapping and replace pending reference fields.
2. Add more circular Chapter 11 cases before introducing new geometries.
3. Add report export and future surface visualization for cases that require 2D fields.
