"""Custom exceptions for the analytical plate solver."""


class PlateModelError(Exception):
    """Base class for project errors."""


class ValidationError(PlateModelError):
    """Raised when user inputs violate model constraints."""


class DimensionalConsistencyError(PlateModelError):
    """Raised when a coded formula violates expected dimensions."""


class CatalogError(PlateModelError):
    """Raised when catalog registration or lookup fails."""
