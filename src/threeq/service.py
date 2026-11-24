"""
3Q API Client Service (Singleton)

This module provides a singleton service for the JWT3QClient.
The client is initialized once and reused across all Django apps
to maintain token caching and avoid unnecessary logins.

Usage:
    from threeq.service import get_client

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

    Ensures only one client instance exists across the entire Django application,
    maintaining token state and session pooling.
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


def get_client(*args, **kwargs) -> JWT3QClient:
    """
    Get the singleton JWT3QClient instance.

    This is the recommended way to access the 3Q API client throughout your application.

    Args:
        token_expiry_buffer: Seconds before expiry to refresh token (default: 60)
                            Only used when creating the instance for the first time.

    Returns:
        JWT3QClient: The singleton client instance
    """
    return JWT3QClientService.get_instance(*args, **kwargs)
