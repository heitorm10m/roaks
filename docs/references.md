# References

## Reference policy

The project keeps bibliographic traceability explicit in code and in `docs/roark/cases_catalog.yaml`.

When the exact Roark edition, table, or page range is not yet frozen, the corresponding fields remain explicit and are marked as `pending` or `null`. Those values must not be invented.

## Canonical external source

The current canonical source document for Chapter 11 is the user-provided PDF:

- path: `C:/Users/heitor.matos/Downloads/Roarks-formulas-for-stress-and-strain.pdf`
- SHA-256: `08E28F98D3088FC6ED3FB049BCE5B3C4B36CC5F8F698A7311B6A76E3905AA137`

That file is treated as the external copyrighted basis of the project.
The repository stores only derived documentation, solver mappings, coefficients,
and traceability metadata. It does not store the full chapter or full Roark
tables verbatim.

The source manifest is kept in `docs/roark/chapter_11_source_manifest.yaml`.

## Implemented analytical cases

### plate.circular.uniform_ss

- Roark's Formulas for Stress and Strain, Chapter 11 plates scope, circular plate under uniformly distributed load with simply supported edge.
- Reference freeze status:
  - edition: pending
  - table: pending
  - pages: pending
- Cross-check basis: classical axisymmetric Kirchhoff-Love plate solution.

### plate.circular.uniform_clamped

- Roark's Formulas for Stress and Strain, Chapter 11 plates scope, circular plate under uniformly distributed load with clamped edge.
- Reference freeze status:
  - edition: pending
  - table: pending
  - pages: pending
- Cross-check basis: classical axisymmetric Kirchhoff-Love plate solution.

### plate.circular.central_load_ss

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for circular plates loaded over a very small central circular area with simply supported edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses the documented equivalent-radius interpretation when `ro < 0.5 t`.

### plate.circular.central_load_clamped

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for circular plates loaded over a very small central circular area with clamped edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses the documented equivalent-radius interpretation when `ro < 0.5 t`.

### plate.circular.linear_pressure_ss

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates under axisymmetric pressure increasing linearly from `0` at the center to `q_max` at the edge, simply supported edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses the solid-plate interpretation `q(r) = q_max (r / a)`.

### plate.circular.linear_pressure_clamped

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates under axisymmetric pressure increasing linearly from `0` at the center to `q_max` at the edge, clamped edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses the solid-plate interpretation `q(r) = q_max (r / a)`.

### plate.circular.parabolic_pressure_ss

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates under axisymmetric pressure increasing parabolically from `0` at the center to `q_max` at the edge, simply supported edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses the solid-plate interpretation `q(r) = q_max (r / a)^2`.

### plate.circular.parabolic_pressure_clamped

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates under axisymmetric pressure increasing parabolically from `0` at the center to `q_max` at the edge, clamped edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses the solid-plate interpretation `q(r) = q_max (r / a)^2`.

### plate.circular.annular_uniform_ss

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates loaded only over the outer annulus `ro <= r <= a` under uniform pressure, simply supported edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver treats `ro` as the start radius of the loaded annulus on a solid plate.

### plate.circular.annular_uniform_clamped

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates loaded only over the outer annulus `ro <= r <= a` under uniform pressure, clamped edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver treats `ro` as the start radius of the loaded annulus on a solid plate.

### plate.circular.annular_linear_ss

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates loaded only over the outer annulus `ro <= r <= a` with pressure increasing linearly from `0` at `ro` to `q_max` at `a`, simply supported edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses `q(r) = q_max ((r - ro)/(a - ro))` on the loaded annulus.

### plate.circular.annular_linear_clamped

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates loaded only over the outer annulus `ro <= r <= a` with pressure increasing linearly from `0` at `ro` to `q_max` at `a`, clamped edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses `q(r) = q_max ((r - ro)/(a - ro))` on the loaded annulus.

### plate.circular.annular_parabolic_ss

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates loaded only over the outer annulus `ro <= r <= a` with pressure increasing parabolically from `0` at `ro` to `q_max` at `a`, simply supported edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses `q(r) = q_max ((r - ro)/(a - ro))^2` on the loaded annulus.

### plate.circular.annular_parabolic_clamped

- Roark's Formulas for Stress and Strain, Chapter 11 / Table 11.2 family for solid circular plates loaded only over the outer annulus `ro <= r <= a` with pressure increasing parabolically from `0` at `ro` to `q_max` at `a`, clamped edge.
- Reference freeze status:
  - edition: pending
  - table: Table 11.2
  - pages: pending
- Implementation note: the runtime solver uses `q(r) = q_max ((r - ro)/(a - ro))^2` on the loaded annulus.

### plate.circular.foundation_uniform_ss

- Roark's Formulas for Stress and Strain, Chapter 11.6 spirit for circular plates on elastic foundations, here restricted to a solid circular plate under uniform load with simply supported edge and Winkler foundation.
- Reference freeze status:
  - edition: pending
  - table: pending
  - pages: pending
- Implementation note: the runtime uses a controlled iterative Winkler update, projecting the reaction onto the documented full-plate `{uniform, linear, parabolic}` axisymmetric basis rather than solving a free foundation-load field.

### plate.circular.foundation_uniform_clamped

- Roark's Formulas for Stress and Strain, Chapter 11.6 spirit for circular plates on elastic foundations, here restricted to a solid circular plate under uniform load with clamped edge and Winkler foundation.
- Reference freeze status:
  - edition: pending
  - table: pending
  - pages: pending
- Implementation note: the runtime uses a controlled iterative Winkler update, projecting the reaction onto the documented full-plate `{uniform, linear, parabolic}` axisymmetric basis rather than solving a free foundation-load field.

### plate.circular.uniform_ss_large_deflection

- Roark's Formulas for Stress and Strain, Chapter 11.11 family for a simply supported (neither fixed nor held) circular plate under uniform pressure over the full plate.
- Reference freeze status:
  - edition: pending
  - table: pending
  - pages: pending
- Implementation note: the runtime solves the scalar large-deflection relation for `y/t` and the associated maximum-stress relation; it does not expose spatial nonlinear fields in this phase.

### plate.circular.uniform_clamped_large_deflection

- Roark's Formulas for Stress and Strain, Chapter 11.11 family for a fixed-but-not-held circular plate under uniform pressure over the full plate.
- Reference freeze status:
  - edition: pending
  - table: pending
  - pages: pending
- Implementation note: the runtime maps this documented 11.11 relation to the case id `uniform_clamped_large_deflection`, while keeping the interpretation explicitly limited to `fixed but not held`, not `fixed and held`.

## Additional validation references used while structuring the formulas

- Wierzbicki, T. *Structural Mechanics*, section on circular plates under uniform pressure.
- Standard thin-plate relations for `M_r`, `M_theta`, and surface bending stress `sigma = 6*M/t^2`.
- Roark Chapter 11.3 shear-deflection discussion for circular plates, used to justify the additive correction form `dw_s / dr = 1.2 Q_r / (G t)` only for the supported distributed axisymmetric cases with statically determinate `Q_r`.

## Status distinction

- A documented case has a maintained record in `docs/roark/`.
- An implemented case has a registered solver in the application code.
- A verified case has automated numerical regression coverage.
- A case exposed in the UI is intentionally available to the user interface.

## Shear-correction status

- `plate.circular.uniform_*`, `plate.circular.linear_pressure_*`, `plate.circular.parabolic_pressure_*`, and the implemented `plate.circular.annular_*` families now carry a documented shear-deflection correction.
- `plate.circular.foundation_uniform_*` follows the same shear-correction policy as the supported distributed axisymmetric circular families and reports bending, shear, and total deflection separately.
- `plate.circular.uniform_*_large_deflection` is a separate nonlinear maximum-only family and does not replace the linear `plate.circular.uniform_*` solvers.
- `plate.circular.central_load_*` remains bending-only in the current runtime, pending a separate documentary freeze for that extension.
