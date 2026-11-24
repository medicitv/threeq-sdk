"""
3Q API Client SDK Package

Provides JWT authentication client for the 3Q API with automatic
token refresh and 100% reach rate guarantee.

Usage:
    from threeq import get_client, FileResource

    client = get_client(
        base_url="https://api.example.com",
        username="...",
        password="...",
    )
    response = client.get('/files')

    file = FileResource(project_id=9378, file_id=12355901, client=client)
    print(file.duration)
"""

from .client import JWT3QClient
from .exceptions import LoginFailedError, RefreshFailedError
from .resources import FileResource
from .service import JWT3QClientService, get_client

__all__ = [
    'JWT3QClient',
    'JWT3QClientService',
    'FileResource',
    'get_client',
    'LoginFailedError',
    'RefreshFailedError',
]
