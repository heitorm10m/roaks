# Model Assumptions

The current implementation is restricted to:

- thin plates;
- isotropic, homogeneous, linear-elastic material;
- constant thickness;
- axisymmetric circular geometry for the implemented cases;
- small deflections;
- static loading;
- either uniform transverse pressure, axisymmetric edge-maximum pressure increasing linearly or parabolically from the center, concentrated central load represented over a very small circular contact area, or outer-annulus pressure beginning at `ro`;
- first controlled Winkler-foundation extension only for the documented full-plate uniform-load circular cases;
- first controlled large-deflection / diaphragm-stress extension only for full-plate uniform-load circular cases, with maximum-only outputs;
- additive shear-deflection correction only for the documented distributed axisymmetric circular cases with clear Chapter 11.3 correspondence;
- consistent SI units.

Phase 1 does not include rectangular plates, beams, shells, columns, generic geometry builders, or non-catalog analytical combinations.

## Validity notes

- The canonical external Chapter 11 source is the PDF frozen in `docs/roark/chapter_11_source_manifest.yaml`.
- The repository keeps only derived notes and traceable case mappings from that source; it does not store Chapter 11 or full tables verbatim.
- `0 < nu < 0.5` is enforced for the current isotropic elastic scope.
- A warning is issued when `t / a > 0.10`, because the thin-plate assumption may weaken.
- A warning is issued when `w_max / t > 0.50`, because small-deflection assumptions may weaken.
- The application does not solve contact, plasticity, geometric nonlinearity, or orthotropic laminates.
- For concentrated central load cases, `ro < 0.5 t` activates equivalent-radius regularization rather than a singular point-load model.
- For the implemented nonuniform pressure cases, the solid-plate load laws are restricted to `q(r) = q_max (r / a)` and `q(r) = q_max (r / a)^2`.
- For the implemented annular-loading cases, the load is zero for `r < ro` and follows only the documented profiles over `ro <= r <= a`.
- For the implemented Winkler-foundation cases, the solution is iterative and controlled: the foundation reaction is updated from `q_f(r) = -k_f w(r)` and projected back onto the documented full-plate `{uniform, linear, parabolic}` axisymmetric basis rather than solved as a free `q(r)` field.
- For the implemented Winkler-foundation cases, defaults are `max_iterations = 100`, `tolerance = 1e-8`, and `relaxation_factor = 0.7` with automatic reduction for very large stiffness ratios `k_f a^4 / D`.
- When shear correction is implemented, the solver distinguishes `w_bending`, `w_shear`, and `w_total`; legacy `w` is kept as an alias to `w_total`.
- The concentrated central-load family does not yet apply the shear correction, because that extension has not been frozen in the current implementation strategy.
- For the implemented 11.11 large-deflection cases, the solver uses only the documented scalar maximum relations of the form `(q a^4)/(E t^4) = K1 (y/t) + K2 (y/t)^3` and stress relations of the form `(s a^2)/(E t^2) = K3 (y/t) + K4 (y/t)^2`.
- The implemented large-deflection clamped case is interpreted as `fixed but not held`, not as `fixed and held`.
- The implemented 11.11 cases do not expose radial fields `w(r)`, `M_r(r)`, or `M_theta(r)` in this phase; they expose maxima and convergence metadata only.

## Status vocabulary

- `documented`: the case is recorded under `docs/roark/`.
- `implemented`: the case has an executable solver in the runtime catalog.
- `verified`: the solver is covered by automated regression checks.
- `exposed_in_ui`: the case is intentionally visible in Streamlit.
