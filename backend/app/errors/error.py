from typing import Any, Optional


class AppError(Exception):
    """Base class for all application-level exceptions."""


class ServiceError(AppError):
    """Raised when an IntelliCore operation fails unexpectedly."""

    def __init__(self, message: str = "Unexpected service error") -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(ValueError):
    """Raised when a requested resource cannot be found."""

    def __init__(
        self,
        resource: str,
        id: Any = None,
        message: Optional[str] = None,
    ) -> None:
        self.resource = resource
        self.id = id
        self.message = message or (
            f"{resource} not found with id: {id}" if id else f"{resource} not found"
        )
        super().__init__(self.message)


class InvalidPayloadError(ValueError):
    """Raised when the request payload contains invalid or immutable fields."""

    def __init__(self, resource: str, invalid_fields: list[str]) -> None:
        self.resource = resource
        self.invalid_fields = invalid_fields
        self.message = f"Invalid payload for {resource}: cannot update {invalid_fields}"
        super().__init__(self.message)
