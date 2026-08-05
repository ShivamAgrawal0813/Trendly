"""
Custom Exception Hierarchy.

Base domain exceptions for the Trendly application.
"""

from typing import Any, Dict, Optional


class TrendlyException(Exception):
    """Base exception for all domain errors within Trendly."""

    def __init__(
        self,
        message: str = "An internal error occurred",
        code: str = "INTERNAL_ERROR",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.details = details or {}


class ConfigurationException(TrendlyException):
    """Raised when environment or service configuration is invalid."""

    def __init__(
        self,
        message: str = "Invalid configuration setting",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="CONFIGURATION_ERROR",
            details=details,
        )


class ValidationException(TrendlyException):
    """Raised when business input or request validation fails."""

    def __init__(
        self,
        message: str = "Validation failed",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="VALIDATION_ERROR",
            details=details,
        )


class ServiceException(TrendlyException):
    """Raised when an internal application service encounters an operational failure."""

    def __init__(
        self,
        message: str = "Internal service failure",
        details: Optional[Dict[str, Any]] = None,
    ):
        super().__init__(
            message=message,
            code="SERVICE_ERROR",
            details=details,
        )


class ExternalServiceException(TrendlyException):
    """Raised when an external third-party integration (LLM, Vector DB) fails."""

    def __init__(
        self,
        message: str = "External integration service error",
        service_name: str = "external_api",
        details: Optional[Dict[str, Any]] = None,
    ):
        details = details or {}
        details["service_name"] = service_name
        super().__init__(
            message=message,
            code="EXTERNAL_SERVICE_ERROR",
            details=details,
        )
