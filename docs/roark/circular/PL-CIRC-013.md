# PL-CIRC-013

## case_id

`plate.circular.annular_parabolic_ss`

## Title

Circular plate, annular parabolically increasing pressure, simply supported edge.

## Case description

Thin solid circular plate of constant thickness with transverse pressure applied only on the outer annulus `ro <= r <= a`, increasing parabolically from `0` at `r = ro` to `q_max` at `r = a`, with simply supported boundary at `r = a`.

## Validity assumptions

- thin plate formulation;
- isotropic, homogeneous, linear-elastic material;
- constant thickness;
- small deflections;
- static loading;
- axisymmetric response;
- simply supported boundary at `r = a`;
- the plate remains solid for `0 <= r < ro`, but that inner core is unloaded;
- pressure law interpreted as `q(r) = q_max ((r - ro)/(a - ro))^2` for `ro <= r <= a`.

## Required inputs

- `a` : plate radius `[m]`
- `t` : plate thickness `[m]`
- `E` : elastic modulus `[Pa]`
- `nu` : Poisson ratio `[-]`
- `ro` : radius where the loaded annulus begins `[m]`
- `q_max` : maximum pressure at the outer edge `[Pa]`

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

- This is not a new annular-plate geometry. It is still a solid plate with loading starting only at `ro`.
- For `r < ro`, the load is zero.
- For `ro = 0`, the case collapses to the full parabolic-pressure circular plate already implemented.

## Roark reference

- reference_book: `Roark's Formulas for Stress and Strain`
- reference_edition: `pending`
- reference_chapter: `Chapter 11`
- reference_table: `Table 11.2`
- reference_page_start: `null`
- reference_page_end: `null`
- reference_notes: `Exact edition and page freeze pending; runtime uses q(r) = q_max ((r - ro)/(a - ro))^2 on the loaded outer annulus`

## Status

- documented: `true`
- implemented: `true`
- verified: `true`
- exposed_in_ui: `true`
- shear correction: `implemented`
