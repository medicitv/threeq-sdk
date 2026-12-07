"""Smoke tests for the public package surface."""

import pytest

from threeq import (
    FileOutputResource,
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
    assert FileOutputResource is not None
    assert callable(get_client)
    assert issubclass(LoginFailedError, Exception)
    assert issubclass(RefreshFailedError, Exception)


def test_file_resource_requires_client():
    with pytest.raises(TypeError):
        FileResource(project_id=1, file_id=2)  # type: ignore[call-arg]


def test_file_resource_rejects_none_client():
    with pytest.raises(TypeError, match="explicit JWT3QClient"):
        FileResource(project_id=1, file_id=2, client=None)  # type: ignore[arg-type]


class _FakeResponse:
    def __init__(self, payload):
        self._payload = payload

    def raise_for_status(self):
        return None

    def json(self):
        return self._payload


class _FakeClient:
    def __init__(self, payload):
        self.payload = payload
        self.calls = []

    def get(self, endpoint, params=None):
        self.calls.append((endpoint, params))
        return _FakeResponse(self.payload)


WRAPPED_OUTPUT = {
    "metadata": {"status": "ok"},
    "result": {
        "streaming": {
            "hls": "https://cdn.example/playlist.m3u8",
            "dash": "https://cdn.example/manifest.mpd",
        },
        "streamingHEVC": {"hls": "https://cdn.example/hevc.m3u8"},
        "download": {"source": "https://cdn.example/source.mxf", "mp4": "https://cdn.example/a.mp4"},
        "source": "https://cdn.example/source.mxf",
    },
}


def test_file_resource_fetches_with_default_params():
    payload = {
        "metadata": {"status": "ok"},
        "result": {"metadata": {"title": "Live"}, "properties": {"duration": 12}},
    }
    client = _FakeClient(payload)
    file = FileResource(project_id=9378, file_id=9, client=client)

    assert file.title == "Live"
    assert file.duration == 12
    assert file.api_metadata == {"status": "ok"}
    endpoint, params = client.calls[0]
    assert endpoint == "/projects/9378/files/9"
    assert params["includeStatistics"] is False
    assert params["includeTextTracks"] is False

    file.title
    assert len(client.calls) == 1


def test_file_output_requires_client():
    with pytest.raises(TypeError):
        FileOutputResource(project_id=1, file_id=2)  # type: ignore[call-arg]


def test_file_output_rejects_none_client():
    with pytest.raises(TypeError, match="explicit JWT3QClient"):
        FileOutputResource(project_id=1, file_id=2, client=None)  # type: ignore[arg-type]


def test_file_output_reads_wrapped_payload():
    client = _FakeClient(WRAPPED_OUTPUT)
    output = FileOutputResource(project_id=9378, file_id=42, client=client)

    assert output.hls == "https://cdn.example/playlist.m3u8"
    assert output.dash == "https://cdn.example/manifest.mpd"
    assert output.streaming_hevc == {"hls": "https://cdn.example/hevc.m3u8"}
    assert output.source == "https://cdn.example/source.mxf"
    assert output.download_source == "https://cdn.example/source.mxf"
    assert output.api_metadata == {"status": "ok"}
    assert client.calls == [("/projects/9378/files/42/output", None)]

    output.hls
    assert len(client.calls) == 1


def test_file_output_reads_bare_payload():
    bare = {
        "streaming": {"hls": "https://cdn.example/playlist.m3u8"},
        "progressive": None,
        "source": None,
    }
    client = _FakeClient(bare)
    output = FileOutputResource(project_id=9378, file_id=7, client=client)

    assert output.result["streaming"]["hls"] == "https://cdn.example/playlist.m3u8"
    assert output.progressive is None
    assert output.source is None
    assert output.download_source is None
    assert output.api_metadata == {}


def test_file_output_refresh_bypasses_cache():
    client = _FakeClient(WRAPPED_OUTPUT)
    output = FileOutputResource(project_id=1, file_id=2, client=client)

    output.fetch()
    output.refresh()

    assert len(client.calls) == 2
