"""Smoke tests for the public package surface."""

from threeq import (
    JWT3QClient,
    JWT3QClientService,
    LoginFailedError,
    RefreshFailedError,
    get_client,
)


def test_public_exports():
    assert JWT3QClient is not None
    assert JWT3QClientService is not None
    assert callable(get_client)
    assert issubclass(LoginFailedError, Exception)
    assert issubclass(RefreshFailedError, Exception)
