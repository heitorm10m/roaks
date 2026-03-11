# PL-CIRC-017

## case_id

`plate.circular.uniform_ss_large_deflection`

## Title

Circular plate, uniform load, simply supported edge, large deflection.

## Case description

Thin solid circular plate of constant thickness under uniform pressure over the full plate, using the documented 11.11 large-deflection / diaphragm-stress relation for the simply supported case (`neither fixed nor held`).

## Validity assumptions

- thin plate formulation;
- isotropic, homogeneous, linear-elastic material;
- constant thickness;
- static loading;
- axisymmetric response;
- simply supported boundary at `r = a`;
- maximum-only large-deflection relation of the form `(q a^4)/(E t^4) = K1 (y/t) + K2 (y/t)^3`;
- maximum-stress relation of the form `(s a^2)/(E t^2) = K3 (y/t) + K4 (y/t)^2`;
- this case does not replace the linear small-deflection solver.

## Regime of validity

- use this case when the linear uniform-load solution indicates that `w/t` is no longer clearly small;
- the runtime warns when the nonlinear correction remains close to the linear solution, because the linear regime may still dominate.

## Nonlinear scalar solution method

- solve the scalar equation for `y/t` by a Newton step with bracketed bisection fallback;
- accept the solution when the absolute residual of the algebraic large-deflection relation is below the default tolerance;
- defaults:
  - `tolerance = 1e-12`
  - `max_iterations = 50`

## Required inputs

- `a` : plate radius `[m]`
- `t` : plate thickness `[m]`
- `E` : elastic modulus `[Pa]`
- `nu` : Poisson ratio `[-]`
- `q` : uniform transverse pressure over the full plate `[Pa]`

## Expected outputs

- flexural rigidity `D`
- deflection ratio `y/t`
- maximum deflection
- maximum stress
- bending stress component
- diaphragm stress component
- solver method
- iteration count
- final residual
- converged flag
- standardized summary table

## Interpretation notes

- The solver reports maxima only. It does not expose `w(r)`, `M_r(r)`, or `M_theta(r)` for this large-deflection family in the current phase.
- The stress components reported are those of the documented maximum-stress relation, not a reconstructed spatial field.
- The linear uniform simply supported case remains available separately and is not overwritten by this nonlinear case.

## Roark reference

- reference_book: `Roark's Formulas for Stress and Strain`
- reference_edition: `pending`
- reference_chapter: `Chapter 11`
- reference_table: `pending`
- reference_page_start: `null`
- reference_page_end: `null`
- reference_notes: `Exact edition, table, and page freeze pending; runtime uses the documented scalar large-deflection / diaphragm-stress relation for maxima only`

## Status

- documented: `true`
- implemented: `true`
- verified: `true`
- exposed_in_ui: `true`
- shear correction: `not applicable in this scalar maximum-only solver`
