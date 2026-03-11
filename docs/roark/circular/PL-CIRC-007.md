# PL-CIRC-007

## case_id

`plate.circular.parabolic_pressure_ss`

## Title

Circular plate, parabolically increasing pressure, simply supported edge.

## Case description

Thin solid circular plate of constant thickness under axisymmetric pressure increasing parabolically from `0` at the center to `q_max` at the outer radius, with simply supported boundary at `r = a`.

## Validity assumptions

- thin plate formulation;
- isotropic, homogeneous, linear-elastic material;
- constant thickness;
- small deflections;
- static loading;
- axisymmetric response;
- simply supported boundary at `r = a`;
- pressure law interpreted as `q(r) = q_max (r / a)^2`.

## Required inputs

- `a` : plate radius `[m]`
- `t` : plate thickness `[m]`
- `E` : elastic modulus `[Pa]`
- `nu` : Poisson ratio `[-]`
- `q_max` : maximum pressure at the plate edge `[Pa]`

## Expected outputs

- flexural rigidity `D`
- radial coordinate vector `r`
- bending deflection field `w_bending(r)`
- shear deflection field `w_shear(r)`
- total deflection field `w_total(r)`
- legacy deflection alias `w(r)` mapped to `w_total(r)`
- slope field `dw/dr`
- radial moment field `M_r(r)`
- tangential moment field `M_theta(r)`
- radial shear resultant `Q_r(r)`
- extreme-fiber bending stress estimates
- standardized summary table

## Interpretation notes

- The implemented solver uses the solid circular plate interpretation of the Roark nonuniform circular-loading family.
- The load profile is zero at the center and reaches `q_max` only at the edge.
- This is a cataloged analytical screening model, not a generic nonuniform load solver.

## Equivalent-radius notes

- Not applicable to this case.

## Roark reference

- reference_book: `Roark's Formulas for Stress and Strain`
- reference_edition: `pending`
- reference_chapter: `Chapter 11`
- reference_table: `Table 11.2`
- reference_page_start: `null`
- reference_page_end: `null`
- reference_notes: `Exact edition and page freeze pending; runtime uses the solid-plate limit with q(r) = q_max (r / a)^2`

## Status

- documented: `true`
- implemented: `true`
- verified: `true`
- exposed_in_ui: `true`
- shear correction: `implemented`
