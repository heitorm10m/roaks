# Chapter 11 Scope for This Repository

## Canonical source

The canonical external source for this chapter is recorded in
`docs/roark/chapter_11_source_manifest.yaml`.

For the current project freeze, the reference file is:

- `C:/Users/heitor.matos/Downloads/Roarks-formulas-for-stress-and-strain.pdf`
- SHA-256: `08E28F98D3088FC6ED3FB049BCE5B3C4B36CC5F8F698A7311B6A76E3905AA137`

The repository keeps derived notes, case mappings, and traceability metadata.
It does not store Chapter 11 or its tables verbatim.

## Purpose

This repository uses Chapter 11 of Roark as its documentary universe for plate problems.

That documentary scope is intentionally wider than the active solver scope.

- `documentary scope` means the chapter sections that are tracked, classified, and organized in the repository documentation.
- `active solver scope` means the subset of cases that are actually implemented, verified, and exposed in the application.

Being `in_scope_now` at the documentary level does **not** mean `implemented`.

## Phase 1 active solver restrictions

The active solver remains restricted to:

- plates only;
- circular cases only;
- thin plates;
- isotropic, homogeneous, linear-elastic material;
- small deflections;
- constant thickness;
- static loading;
- consistent SI units.

No straight-boundary solver is activated in this stage, even though straight-boundary plates are inside the documentary universe of Chapter 11.

## Chapter 11 classification

### in_scope_now

These sections belong to the current documentary universe of the project and may feed future implementation planning:

- 11.1 Common Case
- 11.2 Bending of Uniform-Thickness Plates with Circular Boundaries
- 11.3 Circular-Plate Deflection due to Shear
- 11.5 Nonuniform Loading of Circular Plates
- 11.6 Circular Plates on Elastic Foundations
- 11.7 Circular Plates of Variable Thickness
- 11.10 Bending of Uniform-Thickness Plates with Straight Boundaries
- 11.11 Effect of Large Deflection; Diaphragm Stresses
- 11.12 Plastic Analysis of Plates
- 11.13 Ultimate Strength
- 11.14 Tables 11.1–11.4

### future_scope

- 11.4 Bimetallic Plates

### document_only

Within `in_scope_now`, several topics are documentary only in the current phase. They are tracked in the catalog but are not implemented in the solver yet:

- circular shear correction beyond the supported distributed axisymmetric circular families;
- nonuniform circular loading beyond the implemented full-plate and annular-start uniform/linear/parabolic pressure cases;
- circular plates on elastic foundations beyond the implemented uniform full-plate Winkler cases;
- variable-thickness circular plates;
- straight-boundary plates;
- large-deflection / diaphragm-stress effects beyond the implemented uniform full-plate scalar cases;
- plastic analysis;
- ultimate strength.

### out_of_active_solver_scope

- 11.8 Disk Springs
- 11.9 Narrow Ring under Distributed Torque about Its Axis

## Current implemented subset

The active solver currently implements eighteen circular cases:

- circular plate, uniformly distributed load, simply supported edge;
- circular plate, uniformly distributed load, clamped edge;
- circular plate, concentrated central load, simply supported edge;
- circular plate, concentrated central load, clamped edge;
- circular plate, linearly increasing pressure from center to edge, simply supported edge;
- circular plate, linearly increasing pressure from center to edge, clamped edge;
- circular plate, parabolically increasing pressure from center to edge, simply supported edge;
- circular plate, parabolically increasing pressure from center to edge, clamped edge;
- circular plate, uniform pressure applied only from ro to a, simply supported edge;
- circular plate, uniform pressure applied only from ro to a, clamped edge;
- circular plate, linearly increasing pressure from ro to a, simply supported edge;
- circular plate, linearly increasing pressure from ro to a, clamped edge;
- circular plate, parabolically increasing pressure from ro to a, simply supported edge;
- circular plate, parabolically increasing pressure from ro to a, clamped edge.
- circular plate, uniform load over the full plate, simply supported edge, on Winkler foundation;
- circular plate, uniform load over the full plate, clamped edge, on Winkler foundation.
- circular plate, uniform load over the full plate, simply supported edge, large deflection / diaphragm stress;
- circular plate, uniform load over the full plate, fixed edge interpreted as fixed but not held, large deflection / diaphragm stress.

This means Section 11.5 is now partially active at the solver level for the documented solid-plate axisymmetric pressure profiles above, including the outer-annulus-loaded variants that begin at `ro`, while the remainder of that family stays documentary only.

Section 11.3 is also now partially active at the solver level: the runtime distinguishes bending, shear, and total deflection for the implemented distributed axisymmetric circular cases with explicit `Q_r(r)` support. The concentrated central-load family remains outside that correction in the current phase.

Section 11.6 is now partially active at the solver level for two controlled cases only: full-plate uniform pressure on a Winkler foundation with simply supported or clamped edge. The runtime uses an iterative reaction update projected onto the documented uniform/linear/parabolic axisymmetric basis rather than a general foundation solver.

Section 11.11 is now partially active at the solver level for two controlled scalar cases only: full-plate uniform pressure with simply supported edge and full-plate uniform pressure with fixed edge interpreted as fixed but not held. The runtime solves the documented algebraic large-deflection relation for maxima only and does not expose a general nonlinear plate-field solver.

## Expansion policy

- Every new solver must map to exactly one documented `case_id`.
- A case must be documented before it is implemented.
- The UI must expose only cases flagged as both `implemented` and `exposed_in_ui`.
- Reference metadata must stay explicit, even when edition, table, or page are still `pending`.

## Source-of-truth rule

The folder `docs/roark/` is the structured source of truth for:

- chapter scope classification;
- canonical source manifest for the external Roark PDF;
- documented cases;
- documentary placeholders;
- reference traceability policy.
