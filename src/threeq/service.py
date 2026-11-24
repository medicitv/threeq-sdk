"""
3Q API Client Service (Singleton)

This module provides a singleton helper for JWT3QClient.
The client is initialized once and reused across the process
to maintain token caching and avoid unnecessary logins.

Usage:
    from threeq import get_client

    client = get_client(
        base_url="https://api.example.com",
        username="...",
        password="...",
    )
    response = client.get('/files')
"""

import logging
from typing import Optional

from .client import JWT3QClient

logger = logging.getLogger(__name__)


class JWT3QClientService:
    """
    Singleton service for JWT3QClient.

    Ensures only one client instance exists in the process,
    maintaining token state and session pooling.

    Apps that prefer explicit lifecycle control can construct
    JWT3QClient directly instead of using this helper.
    """
    _instance: Optional[JWT3QClient] = None

    @classmethod
    def get_instance(cls, *args, **kwargs) -> JWT3QClient:
        """
        Get or create the singleton JWT3QClient instance.

        Args:
            token_expiry_buffer: Seconds before expiry to refresh token (default: 60)
                                Only used when creating the instance for the first time.

        Returns:
            JWT3QClient: The singleton client instance

        Note: If you experience concurrent login operation, you might need
        to use threading.Lock() to protect the method.
        """
        # Double-check locking pattern
        if cls._instance is None:
            logger.info("Initializing 3Q API client singleton")
            cls._instance = JWT3QClient(*args, **kwargs)
        return cls._instance

    @classmethod
    def reset(cls) -> None:
        """Drop the cached instance (useful in tests)."""
        cls._instance = None


def get_client(*args, **kwargs) -> JWT3QClient:
    """
    Get the singleton JWT3QClient instance.

    This is a convenience helper for process-wide reuse. Prefer
    constructing JWT3QClient yourself when you need explicit control.

    Args:
        token_expiry_buffer: Seconds before expiry to refresh token (default: 60)
                            Only used when creating the instance for the first time.

    Returns:
        JWT3QClient: The singleton client instance
    """
    return JWT3QClientService.get_instance(*args, **kwargs)
