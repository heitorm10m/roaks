# PL-CIRC-015

## case_id

`plate.circular.foundation_uniform_ss`

## Title

Circular plate, uniform load, simply supported edge, Winkler foundation.

## Case description

Thin solid circular plate of constant thickness under uniform transverse pressure over the full plate, with simply supported edge at `r = a`, resting on a Winkler elastic foundation.

## Validity assumptions

- thin plate formulation;
- isotropic, homogeneous, linear-elastic material;
- constant thickness;
- small deflections;
- static loading;
- axisymmetric response;
- simply supported boundary at `r = a`;
- Winkler foundation reaction `q_f(r) = k_f w(r)` opposes the plate deflection;
- the runtime uses a controlled iterative reaction update projected onto the documented full-plate `{uniform, linear, parabolic}` axisymmetric basis.

## Iterative solution method

- start from the unsupported uniform-load circular plate;
- compute the current total deflection `w_total(r)`;
- form the Winkler reaction `q_f(r) = -k_f w_total(r)`;
- project that reaction onto the documented full-plate axisymmetric basis `{uniform, linear, parabolic}`;
- superpose the projected reaction as an opposing distributed load and repeat;
- stop when the coefficient update norm falls below the configured tolerance.

Default numerical controls used by the runtime:

- `max_iterations = 100`
- `tolerance = 1e-8`
- `relaxation_factor = 0.7`

The solver may reduce the effective relaxation factor automatically for very large stiffness ratios `k_f a^4 / D`.

## Required inputs

- `a` : plate radius `[m]`
- `t` : plate thickness `[m]`
- `E` : elastic modulus `[Pa]`
- `nu` : Poisson ratio `[-]`
- `q` : uniform transverse pressure over the full plate `[Pa]`
- `k_f` : Winkler foundation modulus `[N/m^3]`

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
- foundation reaction profile `q_f(r)`
- applied load profile
- effective resultant load profile used by the converged iteration
- iteration count
- final convergence metric
- standardized summary table

## Interpretation notes

- This is a controlled first implementation of Chapter 11.6, not a general solver for arbitrary foundation-loaded circular plates.
- The foundation reaction reported in the result is the converged projected reaction used by the iterative scheme.
- Because the reaction is projected onto a restricted documentary basis, the physical opposition of the foundation should be interpreted in the global response sense, not as a pointwise guarantee.
- For `k_f = 0`, the case collapses to the unsupported full-plate uniform-load simply supported solution.

## Roark reference

- reference_book: `Roark's Formulas for Stress and Strain`
- reference_edition: `pending`
- reference_chapter: `Chapter 11`
- reference_table: `pending`
- reference_page_start: `null`
- reference_page_end: `null`
- reference_notes: `Exact edition, table, and page freeze pending; runtime uses a controlled iterative Winkler method projected onto the documented full-plate axisymmetric basis`

## Status

- documented: `true`
- implemented: `true`
- verified: `true`
- exposed_in_ui: `true`
- shear correction: `implemented`
