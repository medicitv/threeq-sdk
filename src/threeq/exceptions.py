class TokenExpiredError(Exception):
    """Raised when token is expired."""
    pass


class RefreshFailedError(Exception):
    """Raised when token refresh fails."""
    pass


class LoginFailedError(Exception):
    """Raised when login fails."""
    pass
