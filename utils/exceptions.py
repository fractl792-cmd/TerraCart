class TerraCartError(Exception):
    """Base exception."""

class AuthError(TerraCartError):
    """Authentication / authorisation failure."""

class ValidationError(TerraCartError):
    """Input validation failure."""

class DatabaseError(TerraCartError):
    """Database operation failure."""

class StockError(TerraCartError):
    """Insufficient stock."""
