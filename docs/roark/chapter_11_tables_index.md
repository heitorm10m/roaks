# Chapter 11 Tables Index

This file is a derived index for project use. It is not a verbatim copy of the
book tables.

## Purpose

- identify the table groups that must be frozen against the canonical PDF;
- keep case-to-table traceability explicit;
- avoid copying full copyrighted tabulations into the repository.

The canonical source file is recorded in
`docs/roark/chapter_11_source_manifest.yaml`.

## Table groups tracked by the project

### Table 11.1

- status: `traced_not_transcribed`
- role in the project: documentary reference group
- exact title/pages: `pending_freeze`

### Table 11.2

- status: `traced_not_transcribed`
- role in the project: primary circular-case mapping basis
- exact title/pages: `pending_freeze`
- currently linked families:
  - uniform circular full-plate loading
  - central small-area loading
  - linearly increasing axisymmetric loading
  - parabolically increasing axisymmetric loading
  - annular-start distributed loading variants

### Table 11.3

- status: `traced_not_transcribed`
- role in the project: documentary reference group
- exact title/pages: `pending_freeze`

### Table 11.4

- status: `traced_not_transcribed`
- role in the project: documentary reference group
- exact title/pages: `pending_freeze`

## Policy for tabulated values

- Freeze table provenance case by case in `docs/roark/cases_catalog.yaml`.
- Store only the coefficients, formulas, and mappings actually needed by an
  implemented case.
- Do not dump entire Roark tables into the repository.
- When a new case is added, link it to the correct table and freeze edition/page
  metadata as soon as the exact location is confirmed.
