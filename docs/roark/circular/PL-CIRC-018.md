# PL-CIRC-018

## case_id

`plate.circular.uniform_clamped_large_deflection`

## Title

Circular plate, uniform load, fixed edge, large deflection.

## Case description

Thin solid circular plate of constant thickness under uniform pressure over the full plate, using the documented 11.11 large-deflection / diaphragm-stress relation for the `fixed but not held` case. In the runtime catalog this is intentionally mapped to the `clamped` large-deflection case id, with the interpretation stated explicitly.

## Validity assumptions

- thin plate formulation;
- isotropic, homogeneous, linear-elastic material;
- constant thickness;
- static loading;
- axisymmetric response;
- fixed edge interpreted as `fixed but not held`, with no edge tension;
- maximum-only large-deflection relation of the form `(q a^4)/(E t^4) = K1 (y/t) + K2 (y/t)^3`;
- maximum-stress relations are evaluated at the documented center and edge locations and the governing maximum is reported;
- this case does not represent the `fixed and held` family.

## Regime of validity

- use this case when the linear clamped solution indicates that `w/t` is no longer clearly small;
- the runtime warns when the nonlinear correction remains close to the linear solution, because the linear regime may still dominate.

## Nonlinear scalar solution method

- solve the scalar equation for `y/t` by a Newton step with bracketed bisection fallback;
- evaluate the documented center and edge stress maxima and keep the governing one;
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
- bending stress component at the governing location
- diaphragm stress component at the governing location
- solver method
- iteration count
- final residual
- converged flag
- standardized summary table

## Interpretation notes

- The runtime keeps the case id `uniform_clamped_large_deflection` for continuity with the boundary taxonomy already used in the project, but the 11.11 interpretation is strictly `fixed but not held`.
- The solver reports maxima only. It does not expose `w(r)`, `M_r(r)`, or `M_theta(r)` for this large-deflection family in the current phase.
- The linear clamped case remains available separately and is not overwritten by this nonlinear case.

## Roark reference

- reference_book: `Roark's Formulas for Stress and Strain`
- reference_edition: `pending`
- reference_chapter: `Chapter 11`
- reference_table: `pending`
- reference_page_start: `null`
- reference_page_end: `null`
- reference_notes: `Exact edition, table, and page freeze pending; runtime interprets this case as the documented fixed-but-not-held large-deflection relation`

## Status

- documented: `true`
- implemented: `true`
- verified: `true`
- exposed_in_ui: `true`
- shear correction: `not applicable in this scalar maximum-only solver`
