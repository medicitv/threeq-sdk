"""
3Q API Client SDK Package

Provides JWT authentication client for the 3Q API with automatic
token refresh and 100% reach rate guarantee.

Usage:
    from threeq import get_client

    client = get_client(
        base_url="https://api.example.com",
        username="...",
        password="...",
    )
    response = client.get('/files')
"""

from .client import JWT3QClient
from .service import get_client, JWT3QClientService
from .exceptions import LoginFailedError, RefreshFailedError

__all__ = [
    'JWT3QClient',
    'get_client',
    'JWT3QClientService',
    'LoginFailedError',
    'RefreshFailedError',
]
