"""
3Q API Client SDK Package

Provides JWT authentication client for the 3Q API with automatic
token refresh and 100% reach rate guarantee.

Usage:
    from threeq import get_client, FileResource, FileOutputResource

    client = get_client(
        base_url="https://api.example.com",
        username="...",
        password="...",
    )
    response = client.get('/files')

    file = FileResource(project_id=9378, file_id=12355901, client=client)
    print(file.duration)

    output = FileOutputResource(project_id=9378, file_id=12355901, client=client)
    print(output.hls, output.source)
"""

from .client import JWT3QClient
from .exceptions import LoginFailedError, RefreshFailedError
from .resources import FileOutputResource, FileResource
from .service import JWT3QClientService, get_client

__all__ = [
    'JWT3QClient',
    'JWT3QClientService',
    'FileResource',
    'FileOutputResource',
    'get_client',
    'LoginFailedError',
    'RefreshFailedError',
]
