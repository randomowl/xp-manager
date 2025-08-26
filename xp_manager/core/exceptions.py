"""Custom exceptions for xp_manager."""

class XpManagerError(Exception):
    """Base exception for all xp_manager errors."""
    pass

class ExperimentNotFoundError(XpManagerError):
    """Raised when an experiment is not found."""
    pass

class RunNotFoundError(XpManagerError):
    """Raised when a run is not found."""
    pass

class InvalidInputError(XpManagerError):
    """Raised when user input is invalid."""
    pass

class ConfigError(XpManagerError):
    """Raised when there is a configuration error."""
    pass
