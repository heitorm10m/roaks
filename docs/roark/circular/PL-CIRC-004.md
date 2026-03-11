# PL-CIRC-004

## case_id

`plate.circular.central_load_clamped`

## Title

Circular plate, concentrated central load, clamped edge.

## Case description

Thin circular plate of constant thickness under total load `W` applied over a very small central circular area, with clamped boundary at the outer radius.

## Validity assumptions

- thin plate formulation;
- isotropic, homogeneous, linear-elastic material;
- constant thickness;
- small deflections;
- static loading;
- axisymmetric response;
- clamped boundary at `r = a`;
- load represented as total load `W` over a very small central circular area.

## Required inputs

- `a` : plate radius `[m]`
- `t` : plate thickness `[m]`
- `E` : elastic modulus `[Pa]`
- `nu` : Poisson ratio `[-]`
- `W` : total applied load `[N]`
- `ro` : physical contact radius `[m]`

## Expected outputs

- flexural rigidity `D`
- radial coordinate vector `r`
- bending deflection field `w_bending(r)`
- total deflection field `w_total(r)`
- legacy deflection alias `w(r)` mapped to `w_total(r)`
- radial moment field `M_r(r)`
- tangential moment field `M_theta(r)`
- extreme-fiber bending stress estimates
- equivalent contact radius `r0_eq`
- standardized summary table

## Interpretation notes

- The implemented solver treats the load as uniformly distributed over the equivalent central contact area.
- The response is piecewise axisymmetric: inner loaded region and outer unloaded region.
- The current runtime keeps this family as bending-only; Chapter 11.3-style shear correction is not yet applied here.
- The clamped edge changes both deflection level and moment sign distribution relative to the simply supported case.

## Equivalent radius notes

- When `ro < 0.5 t`, the solver uses an equivalent radius `r0_eq` to regularize the very small contact area.
- When `ro >= 0.5 t`, the solver uses `ro` directly.
- A warning is emitted when the equivalent radius rule is activated.

## Roark reference

- reference_book: `Roark's Formulas for Stress and Strain`
- reference_edition: `pending`
- reference_chapter: `Chapter 11`
- reference_table: `Table 11.2`
- reference_page_start: `null`
- reference_page_end: `null`
- reference_notes: `Exact edition and page freeze pending; equivalent-radius regularization explicitly retained in the implementation`

## Status

- documented: `true`
- implemented: `true`
- verified: `true`
- exposed_in_ui: `true`
- shear correction: `pending / not implemented`
