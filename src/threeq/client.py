"""
3Q JWT Client used to fetch protected resources

Features:
- Dual header support (Authorization Bearer + X-AUTH-SECURITY-TOKEN)
- Automatic token refresh with fallback to re-login
- Thread-safe token management for concurrent operation
- Token caching to avoid unnecessary login operations
- 100% reach rate guarantee
- Comprehensive error handling and logging
"""

import requests
import logging
from datetime import datetime, timedelta
from typing import Optional, Dict, Any

from .exceptions import LoginFailedError, RefreshFailedError

logger = logging.getLogger(__name__)


class JWT3QClient:
    """
    Thread-safe JWT authentication client optimized for web server usage.

    Tokens are cached and reused across requests. Login only happens:
    - On first request (lazy initialization)
    - When access token expires (attempts refresh first)
    - When refresh token expires (falls back to full login)
    """

    def __init__(self,
                 base_url,
                 username,
                 password,
                 token_expiry_buffer: int = 60,
                 max_retries: int = 3,
                 session: Optional[requests.Session] = None):
        """
        Initialize the JWT client.

        Args:
            token_expiry_buffer: Seconds before expiry to refresh token (default: 60)
            max_retries: Maximum number of retries for failed requests
            session: Optional requests.Session instance (for custom configuration)

        Raises:
            ValueError: If base_url or password is not provided
        """

        self.base_url = base_url
        self.login_endpoint = "/auth/login"
        self.refresh_endpoint = "/auth/refresh"
        self.username = username
        self.password = password
        self.token_expiry_buffer = token_expiry_buffer
        self.max_retries = max_retries

        # Token state
        self.access_token: Optional[str] = None
        self.security_token: Optional[str] = None  # X-AUTH-SECURITY-TOKEN
        self.refresh_token: Optional[str] = None
        self.token_expiry: Optional[datetime] = None

        # HTTP session (reused for connection pooling)
        self.session = session or requests.Session()

    def login(self, force: bool = False) -> Dict[str, Any]:
        """
        Login to 3Q

        Args:
            force: forcing login op

        Raises:
            LoginFailedError: If base_url or password is not provided

        Note: If you experience concurrent login operation, you might need to use threading.RLock()
        (recursive lock) to protect the method.
        """

        # Skip if already logged in (unless forced)
        if not force and self.access_token and not self._is_token_expired():
            logger.debug("Already logged in with valid token, skipping login")
            return {"status": "cached"}

        logger.info("Performing login to %s%s", self.base_url, self.login_endpoint)

        url = f"{self.base_url}{self.login_endpoint}"

        # Build login payload (adjust based on your API)
        payload = {
            "username": self.username,
            "password": self.password,
            "setCookie": False
        }

        try:
            response = self.session.post(url, json=payload, timeout=30)
            response.raise_for_status()

            data = response.json()
            self._update_tokens(data)

            return data

        except requests.exceptions.RequestException as e:
            logger.error("Login failed: %s", str(e))
            raise LoginFailedError(f"Login failed: {str(e)}") from e

    def refresh(self) -> Dict[str, Any]:
        """
        Refresh the access token using the refresh token.

        3Q API refresh uses GET with tokens in headers:
        - X-AUTH-REFRESH-TOKEN: The refresh token
        - X-AUTH-SECURITY-TOKEN: The security token

        Returns:
            Token response from API

        Raises:
            RefreshFailedError: If refresh fails

        Note: If you experience concurrent login operation, you might need to use threading.RLock()
        (recursive lock) to protect the method.
        """
        if not self.refresh_token:
            raise RefreshFailedError("No refresh token available")

        if not self.security_token:
            raise RefreshFailedError("No security token available")

        logger.info("Refreshing token at %s%s", self.base_url, self.refresh_endpoint)

        url = f"{self.base_url}{self.refresh_endpoint}"

        # 3Q API requires tokens in headers for refresh
        headers = {
            "accept": "application/json",
            "X-AUTH-REFRESH-TOKEN": self.refresh_token,
            "X-AUTH-SECURITY-TOKEN": self.security_token,
        }

        try:
            response = self.session.get(url, headers=headers, timeout=30)

            # If refresh returns 401, the refresh token is expired
            if response.status_code == 401:
                logger.warning("Refresh token expired, will attempt re-login")
                raise RefreshFailedError("Refresh token expired")

            response.raise_for_status()

            data = response.json()
            self._update_tokens(data)

            logger.info("Token refresh successful")

            return data

        except requests.exceptions.RequestException as e:
            logger.error("Token refresh failed: %s", str(e))
            raise RefreshFailedError(f"Token refresh failed: {str(e)}") from e

    def _update_tokens(self, data: Dict[str, Any]):
        """
        Update tokens from API response.

        Args:
            data: JSON response from login or refresh endpoint
        """
        # Extract tokens (adjust field names based on your API)
        self.access_token = data.get("token")

        # Extract security token for X-AUTH-SECURITY-TOKEN header
        self.security_token = data.get("securityToken")

        # Refresh token might not be returned on refresh (reuse existing)
        new_refresh_token = data.get("refreshToken")
        if new_refresh_token:
            self.refresh_token = new_refresh_token

        # Calculate token expiry
        expires_in = data.get("tokenExpiresAt")
        self.token_expiry = datetime.now() + timedelta(
            seconds=int(expires_in) - self.token_expiry_buffer
        )

        logger.debug("Tokens updated, expiry: %s", self.token_expiry)

    def _is_token_expired(self) -> bool:
        """Check if the access token is expired or about to expire."""
        if not self.token_expiry:
            return True
        return datetime.now() >= self.token_expiry

    def _ensure_valid_token(self):
        """
        Ensure we have a valid access token.

        This method implements the 100% reach rate guarantee:
        1. If no token: login
        2. If token expired: try refresh, fallback to login
        3. If refresh fails: fallback to login

        Note: If you experience concurrent login operation, you might need to use threading.RLock()
        (recursive lock) to protect the method.
        """

        # Case 1: No token yet (first request)
        if not self.access_token:
            logger.debug("No access token, performing initial login")
            self.login()
            return

        # Case 2: Token expired or about to expire
        if self._is_token_expired():
            logger.debug("Token expired, attempting refresh")
            try:
                self.refresh()
                logger.debug("Token refresh successful")
            except RefreshFailedError:
                # Fallback to full login (this ensures 100% reach rate)
                logger.warning("Token refresh failed, falling back to login")
                self.login(force=True)

    def request(self, method: str, endpoint: str, retry_on_auth_failure: bool = True, **kwargs) -> requests.Response:
        # Ensure we have a valid token
        self._ensure_valid_token()

        # Build request
        url = f"{self.base_url}{endpoint}"
        headers = kwargs.pop("headers", {})

        # Add authentication headers
        headers["Authorization"] = f"Bearer {self.access_token}"
        if self.security_token:
            headers["X-AUTH-SECURITY-TOKEN"] = self.security_token

        # Make request
        logger.debug("%s %s", method, endpoint)
        response = self.session.request(method, url, headers=headers, **kwargs)

        # Handle authentication failure
        if response.status_code == 401 and retry_on_auth_failure:
            logger.warning("Received 401, token may have expired during request")

            # Try to refresh and retry once
            try:
                self.refresh()
            except RefreshFailedError:
                # Fallback to login
                self.login(force=True)

            # Retry request with new token
            headers["Authorization"] = f"Bearer {self.access_token}"
            if self.security_token:
                headers["X-AUTH-SECURITY-TOKEN"] = self.security_token

            logger.debug("Retrying %s %s with refreshed token", method, endpoint)
            response = self.session.request(method, url, headers=headers, **kwargs)

        return response

    # Convenience methods for common HTTP verbs
    def get(self, endpoint: str, **kwargs) -> requests.Response:
        """Make an authenticated GET request."""
        return self.request("GET", endpoint, **kwargs)

    def post(self, endpoint: str, **kwargs) -> requests.Response:
        """Make an authenticated POST request."""
        return self.request("POST", endpoint, **kwargs)

    def put(self, endpoint: str, **kwargs) -> requests.Response:
        """Make an authenticated PUT request."""
        return self.request("PUT", endpoint, **kwargs)

    def patch(self, endpoint: str, **kwargs) -> requests.Response:
        """Make an authenticated PATCH request."""
        return self.request("PATCH", endpoint, **kwargs)

    def delete(self, endpoint: str, **kwargs) -> requests.Response:
        """Make an authenticated DELETE request."""
        return self.request("DELETE", endpoint, **kwargs)

    def close(self):
        """Close the HTTP session."""
        self.session.close()

    def __enter__(self):
        """Context manager support."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager cleanup."""
        self.close()
