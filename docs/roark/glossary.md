# Glossary

## thin plate

Plate modeled under classical thin-plate assumptions, with bending-dominated response and thickness small relative to the characteristic span.

## clamped

Boundary condition with constrained transverse displacement and constrained rotation at the edge.

## simply supported

Boundary condition with constrained transverse displacement and free edge rotation in the analytical thin-plate sense.

## uniformly distributed load

Transverse load applied continuously over the plate area with constant intensity `q`.

## axisymmetric loading

Loading and response that depend only on the radial coordinate, with no circumferential variation.

## concentrated load

Load treated as acting over a very small region compared with the plate radius, often regularized by an equivalent contact area in analytical plate formulas.

## equivalent radius

Effective contact radius used to regularize a very small loaded area so that stresses and deflections remain physically meaningful in thin-plate formulas.

## shear deflection

Additional transverse deflection component associated with transverse shear, beyond the classical thin-plate bending contribution.

## elastic foundation

Idealized support medium that reacts against plate deflection with distributed restoring pressure, typically proportional to local displacement.

## variable thickness

Plate configuration in which thickness changes with position instead of remaining constant.

## diaphragm stress

In-plane membrane stress that becomes relevant when deflections are large enough to couple bending and stretching.

## plastic collapse

Limit state associated with plastic mechanism formation or ultimate load capacity beyond linear-elastic behavior.

## small deflection

Kinematic regime in which transverse deflections remain small enough that geometric nonlinearity is neglected.

## flexural rigidity

Plate bending stiffness

`D = E t^3 / (12 (1 - nu^2))`

for isotropic thin plates of constant thickness.

## documented

The case has a formal record in `docs/roark/` with scope, assumptions, inputs, outputs, and reference metadata.

## documentary scope

The full set of Chapter 11 topics intentionally tracked in the repository documentation, regardless of implementation status.

## active solver scope

The subset of documented topics that currently have executable, validated solver support in the codebase.

## implemented

The case has an executable solver registered in the runtime catalog.

## verified

The implemented solver is covered by numerical regression or equivalent automated verification.

## exposed_in_ui

The case is intentionally selectable in the Streamlit interface.
