"""Smoke tests for the public package surface."""

import pytest

from threeq import (
    FileResource,
    JWT3QClient,
    JWT3QClientService,
    LoginFailedError,
    RefreshFailedError,
    get_client,
)


def test_public_exports():
    assert JWT3QClient is not None
    assert JWT3QClientService is not None
    assert FileResource is not None
    assert callable(get_client)
    assert issubclass(LoginFailedError, Exception)
    assert issubclass(RefreshFailedError, Exception)


def test_file_resource_requires_client():
    with pytest.raises(TypeError):
        FileResource(project_id=1, file_id=2)  # type: ignore[call-arg]


def test_file_resource_rejects_none_client():
    with pytest.raises(TypeError, match="explicit JWT3QClient"):
        FileResource(project_id=1, file_id=2, client=None)  # type: ignore[arg-type]
