# Model Assumptions

The current implementation is restricted to:

- thin plates;
- isotropic, homogeneous, linear-elastic material;
- constant thickness;
- axisymmetric circular geometry for the implemented cases;
- small deflections;
- static loading;
- uniform transverse pressure;
- consistent SI units.

## Validity notes

- `0 < nu < 0.5` is enforced for the current isotropic elastic scope.
- A warning is issued when `t / a > 0.10`, because the thin-plate assumption may weaken.
- A warning is issued when `w_max / t > 0.50`, because small-deflection assumptions may weaken.
- The application does not solve contact, plasticity, geometric nonlinearity, or orthotropic laminates.
