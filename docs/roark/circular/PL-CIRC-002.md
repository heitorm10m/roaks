# PL-CIRC-002

## case_id

`plate.circular.uniform_clamped`

## Friendly title

Circular plate, uniformly distributed load, clamped edge.

## Case description

Axisymmetric thin circular plate of constant thickness under uniformly distributed transverse load, with clamped boundary at the outer radius.

## Validity assumptions

- thin plate formulation;
- isotropic, homogeneous, linear-elastic material;
- constant thickness;
- small deflections;
- static loading;
- axisymmetric response;
- consistent SI units.

## Required inputs

- `a` : plate radius `[m]`
- `t` : plate thickness `[m]`
- `E` : elastic modulus `[Pa]`
- `nu` : Poisson ratio `[-]`
- `q` : uniformly distributed pressure `[Pa]`

## Expected outputs

- flexural rigidity `D`
- radial coordinate vector `r`
- bending deflection field `w_bending(r)`
- shear deflection field `w_shear(r)`
- total deflection field `w_total(r)`
- legacy deflection alias `w(r)` mapped to `w_total(r)`
- radial slope field `dw/dr`
- radial shear resultant `Q_r(r)`
- radial moment field `M_r(r)`
- circumferential moment field `M_theta(r)`
- radial surface bending stress `sigma_r(r)`
- circumferential surface bending stress `sigma_theta(r)`
- standardized summary table

## Interpretation notes

- The implemented response is axisymmetric and radial only.
- The clamped boundary changes both peak deflection and moment sign distribution relative to the simply supported case.
- This case is intended for catalog-based analytical screening, not nonlinear final design sign-off.

## Roark reference

- reference_book: `Roark's Formulas for Stress and Strain`
- reference_edition: `pending`
- reference_chapter: `Chapter 11`
- reference_table: `pending`
- reference_page_start: `null`
- reference_page_end: `null`
- reference_notes: `Exact edition, table, and page freeze pending`

## Status

- documented: `true`
- implemented: `true`
- verified: `true`
- exposed_in_ui: `true`
- shear correction: `implemented`
