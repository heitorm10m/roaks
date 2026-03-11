"""Minimal dimensional bookkeeping for core analytical formulas."""

from __future__ import annotations

from dataclasses import dataclass

from roark_plates.core.exceptions import DimensionalConsistencyError


@dataclass(frozen=True, slots=True)
class Dimension:
    """Represents base SI dimensions in terms of M, L, T exponents."""

    mass: int = 0
    length: int = 0
    time: int = 0

    def __mul__(self, other: "Dimension") -> "Dimension":
        return Dimension(
            mass=self.mass + other.mass,
            length=self.length + other.length,
            time=self.time + other.time,
        )

    def __truediv__(self, other: "Dimension") -> "Dimension":
        return Dimension(
            mass=self.mass - other.mass,
            length=self.length - other.length,
            time=self.time - other.time,
        )

    def __pow__(self, power: int) -> "Dimension":
        return Dimension(
            mass=self.mass * power,
            length=self.length * power,
            time=self.time * power,
        )


DIMENSIONLESS = Dimension()
LENGTH = Dimension(length=1)
FORCE = Dimension(mass=1, length=1, time=-2)
PRESSURE = FORCE / (LENGTH**2)
ELASTIC_MODULUS = PRESSURE
FLEXURAL_RIGIDITY = FORCE * LENGTH
MOMENT_PER_UNIT_LENGTH = FORCE
STRESS = PRESSURE


def assert_same_dimension(name: str, lhs: Dimension, rhs: Dimension) -> None:
    """Raises when two symbolic dimensions differ."""

    if lhs != rhs:
        raise DimensionalConsistencyError(
            f"Dimensional inconsistency in '{name}': expected {rhs}, received {lhs}."
        )


def validate_plate_formula_dimensions() -> None:
    """Checks the key dimensional relations used by the MVP."""

    assert_same_dimension(
        "flexural_rigidity",
        ELASTIC_MODULUS * (LENGTH**3),
        FLEXURAL_RIGIDITY,
    )
    assert_same_dimension(
        "bending_stress",
        MOMENT_PER_UNIT_LENGTH / (LENGTH**2),
        STRESS,
    )
    assert_same_dimension(
        "deflection",
        PRESSURE * (LENGTH**4) / FLEXURAL_RIGIDITY,
        LENGTH,
    )
