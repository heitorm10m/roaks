"""Circular plate with concentrated central load and clamped edge."""

from __future__ import annotations

from roark_plates.cases.base import PlateCase
from roark_plates.cases.circular.common import (
    CIRCULAR_POINT_LOAD_OUTPUT_FIELDS,
    solve_central_patch_load,
)
from roark_plates.core.models import BoundaryKind, CaseInputs, CaseMetadata


class CircularCentralLoadClampedCase(PlateCase):
    """Thin circular plate under a concentrated central load, regularized by a small contact area."""

    boundary_kind = BoundaryKind.CLAMPED
    required_load_fields = ("point_load", "contact_radius")
    metadata = CaseMetadata(
        case_id="plate.circular.central_load_clamped",
        title="Circular plate, concentrated central load, clamped edge",
        family="plates",
        geometry="circular plate with constant thickness",
        boundary_condition="clamped edge",
        loading_type="concentrated central load over a very small circular area",
        source_reference=(
            "Roark Chapter 11 / Table 11.2 family for circular plates under load over a very small "
            "central circular area, clamped edge; implemented with equivalent contact radius "
            "regularization when ro < 0.5 t."
        ),
        reference_book="Roark's Formulas for Stress and Strain",
        reference_edition="pending",
        reference_chapter="Chapter 11",
        reference_table="Table 11.2",
        reference_page_start=None,
        reference_page_end=None,
        reference_notes=(
            "Exact edition and page range pending. Solver uses the very-small-central-area interpretation "
            "with equivalent radius regularization."
        ),
        assumptions=(
            "Thin plate formulation.",
            "Isotropic, homogeneous, linear-elastic material.",
            "Constant thickness.",
            "Small deflection kinematics.",
            "Static loading with consistent SI units.",
            "Axisymmetric response.",
            "Clamped boundary at r = a.",
            "Load represented as total load W applied over a very small central circular area.",
        ),
        required_inputs=("a", "t", "E", "nu", "W", "ro"),
        output_fields=CIRCULAR_POINT_LOAD_OUTPUT_FIELDS,
        solver_module="roark_plates.cases.circular.clamped_central_load",
        documentation_file="docs/roark/circular/PL-CIRC-004.md",
        documented=True,
        implemented=True,
        verified=True,
        exposed_in_ui=True,
        shear_correction_implemented=False,
    )

    def solve(self, inputs: CaseInputs):
        self.validate(inputs)
        (
            D,
            r,
            deflection,
            radial_moment,
            circumferential_moment,
            ro_eq,
            extra_rows,
            extra_warnings,
        ) = solve_central_patch_load(inputs=inputs, boundary_kind=self.boundary_kind)

        return self._build_results(
            inputs=inputs,
            flexural_rigidity=D,
            radial_coordinate=r,
            deflection=deflection,
            radial_moment=radial_moment,
            circumferential_moment=circumferential_moment,
            extra_summary_rows=extra_rows,
            extra_warnings=extra_warnings,
            equivalent_contact_radius=ro_eq,
            physical_contact_radius=inputs.load.contact_radius,
            applied_total_load=inputs.load.point_load,
        )
