import logging
from typing import Optional, Dict, Any

from .client import JWT3QClient

logger = logging.getLogger(__name__)


class _LazyResource:
    """Shared lazy GET, cache, and metadata/result unwrapping for one file endpoint."""

    path_template = ""
    default_params: Dict[str, Any] = {}

    def __init__(
        self,
        project_id: int,
        file_id: int,
        client: JWT3QClient,
        params: Optional[Dict[str, Any]] = None,
    ):
        if client is None:
            raise TypeError(f"{type(self).__name__} requires an explicit JWT3QClient instance")

        self.project_id = project_id
        self.file_id = file_id
        self.params = {**self.default_params, **(params or {})}
        self._client = client

        self._raw_response: Optional[Dict[str, Any]] = None
        self._result_data: Optional[Dict[str, Any]] = None
        self._loaded = False

    @property
    def endpoint(self) -> str:
        """Get the API endpoint for this resource."""
        return self.path_template.format(project_id=self.project_id, file_id=self.file_id)

    def fetch(self, force: bool = False) -> Dict[str, Any]:
        """
        Fetch the resource from the API.

        A payload that already has a result key is kept as-is. A bare object
        is stored under result so both classes read fields the same way.

        Args:
            force: If True, fetch even if data is already cached

        Returns:
            The API payload, with a top-level result object

        Raises:
            Exception: If the API request fails
        """
        if not force and self._loaded:
            return self._raw_response

        name = type(self).__name__
        logger.debug("Fetching %s: project_id=%s, file_id=%s", name, self.project_id, self.file_id)

        try:
            request_kwargs: Dict[str, Any] = {}
            if self.params:
                request_kwargs["params"] = self.params

            response = self._client.get(self.endpoint, **request_kwargs)
            response.raise_for_status()

            payload = response.json()
            if isinstance(payload, dict) and "result" in payload:
                self._raw_response = payload
                result = payload.get("result") or {}
            else:
                result = payload if isinstance(payload, dict) else {}
                self._raw_response = {"result": result}

            self._result_data = result
            self._loaded = True

            logger.debug("%s fetched successfully: %s", name, self.file_id)
            return self._raw_response

        except Exception as e:
            logger.error(
                "Error fetching %s (project=%s, file=%s): %s",
                name,
                self.project_id,
                self.file_id,
                e,
            )
            raise

    def refresh(self) -> Dict[str, Any]:
        """Refresh from the API, bypassing cache."""
        return self.fetch(force=True)

    @property
    def raw_response(self) -> Dict[str, Any]:
        """Get the response, with result always present."""
        if not self._loaded:
            self.fetch()
        return self._raw_response

    @property
    def result(self) -> Dict[str, Any]:
        """Get the result object from the API response."""
        if not self._loaded:
            self.fetch()
        return self._result_data or {}

    @property
    def api_metadata(self) -> Dict[str, Any]:
        """Get the API metadata (status, version, processing time, etc.)."""
        return self.raw_response.get("metadata", {})

    def __repr__(self) -> str:
        return (
            f"<{type(self).__name__} project_id={self.project_id} "
            f"file_id={self.file_id} loaded={self._loaded}>"
        )


class FileResource(_LazyResource):
    """
    3Q File Resource - SDK-style interface for file data.

    Lazy-loads data from the API and caches it. Access file properties
    as attributes for a clean, SDK-like experience.

    Usage:
        client = get_client(base_url="...", username="...", password="...")
        file = FileResource(project_id=9378, file_id=12355901, client=client)

        # Data is fetched on first property access
        print(file.title)
        print(file.duration)
        print(file.video_width)

        # Force refresh from API
        file.refresh()
    """

    path_template = "/projects/{project_id}/files/{file_id}"

    # Default query params - can be overridden per instance
    default_params = {
        'includeStatistics': False,
        'includeUploaderInfo': False,
        'includeAudioTracks': False,
        'includeTextTracks': False
    }

    # File identification properties
    @property
    def id(self) -> Optional[int]:
        """Get the file ID."""
        return self.result.get('id')

    @property
    def project_id_from_api(self) -> Optional[int]:
        """Get the project ID from API response."""
        return self.result.get('projectId')

    # File metadata properties
    @property
    def metadata(self) -> Dict[str, Any]:
        """Get the file metadata (title, description, tags, etc.)."""
        return self.result.get('metadata', {})

    @property
    def title(self) -> Optional[str]:
        """Get the file title from metadata."""
        return self.metadata.get('title')

    @property
    def properties(self) -> Dict[str, Any]:
        """Get the file properties (duration, codecs, dimensions, etc.)."""
        return self.result.get('properties', {})

    @property
    def duration(self) -> Optional[float]:
        """Get the file duration in seconds."""
        return self.properties.get('duration')

    @property
    def original_duration(self) -> Optional[float]:
        """Get the original file duration in seconds."""
        return self.properties.get('originalDuration')

    @property
    def size(self) -> Optional[int]:
        """Get the file size in bytes."""
        return self.properties.get('size')

    @property
    def video_codec(self) -> Optional[str]:
        """Get the video codec."""
        return self.properties.get('videoCodec')

    @property
    def video_bitrate(self) -> Optional[int]:
        """Get the video bitrate."""
        return self.properties.get('videoBitrate')

    @property
    def video_width(self) -> Optional[int]:
        """Get the video width in pixels."""
        return self.properties.get('videoWidth')

    @property
    def video_height(self) -> Optional[int]:
        """Get the video height in pixels."""
        return self.properties.get('videoHeight')

    @property
    def video_fps(self) -> Optional[int]:
        """Get the video FPS."""
        return self.properties.get('videoFPS')

    @property
    def aspect_ratio(self) -> Optional[str]:
        """Get the aspect ratio (e.g., 'landscape', 'portrait')."""
        return self.properties.get('aspectRatio')

    @property
    def audio_codec(self) -> Optional[str]:
        """Get the audio codec."""
        return self.properties.get('audioCodec')

    @property
    def audio_bitrate(self) -> Optional[int]:
        """Get the audio bitrate."""
        return self.properties.get('audioBitrate')

    @property
    def audio_sample_rate(self) -> Optional[int]:
        """Get the audio sample rate."""
        return self.properties.get('audioSampleRate')

    @property
    def audio_channels(self) -> Optional[int]:
        """Get the number of audio channels."""
        return self.properties.get('audioChannels')

    @property
    def storyboard(self) -> Optional[Dict[str, Any]]:
        """Get the storyboard/sprite sheets."""
        return self.properties.get('storyboard')

    # Timestamps
    @property
    def created_at(self) -> Optional[str]:
        """Get the file creation timestamp."""
        return self.result.get('createdAt')

    @property
    def last_updated_at(self) -> Optional[str]:
        """Get the file last update timestamp."""
        return self.result.get('lastUpdatedAt')

    def __str__(self) -> str:
        """User-friendly string representation."""
        if self._loaded and self.title:
            return f"FileResource({self.file_id}): {self.title}"
        return f"FileResource({self.file_id})"


class FileOutputResource(_LazyResource):
    """
    3Q File Output Resource - playback and download URLs for one file.

    Maps GET /projects/{projectId}/files/{fileId}/output (operation getFileOutput).
    The client base URL is expected to include the /v3 prefix, same as FileResource.

    The published schema returns the URL object at the top level. Other v3 file
    endpoints, and observed clients, wrap it as {"metadata": ..., "result": ...}.
    Both shapes are accepted.

    Usage:
        client = get_client(base_url="https://api.3qsdn.com/v3", username="...", password="...")
        output = FileOutputResource(project_id=9378, file_id=12355901, client=client)

        print(output.hls)
        print(output.source)
        print(output.download)

        output.refresh()
    """

    path_template = "/projects/{project_id}/files/{file_id}/output"

    @property
    def streaming(self) -> Optional[Dict[str, Any]]:
        """Adaptive streaming manifests: smoothstreaming, hls, hds, dash."""
        return self.result.get("streaming")

    @property
    def streaming_hevc(self) -> Optional[Dict[str, Any]]:
        """HEVC manifests: hls, dash."""
        return self.result.get("streamingHEVC")

    @property
    def streaming_h26x(self) -> Optional[Dict[str, Any]]:
        """Mixed HEVC/H.264 manifests: hls, dash."""
        return self.result.get("streamingH26x")

    @property
    def progressive(self) -> Optional[Dict[str, Any]]:
        """Progressive URLs, keyed by file-format label."""
        return self.result.get("progressive")

    @property
    def progressive_with_subclips(self) -> Optional[Dict[str, Any]]:
        """Progressive URLs including subclips, keyed by file-format label."""
        return self.result.get("progressiveWithSubclips")

    @property
    def download(self) -> Optional[Dict[str, Any]]:
        """Download URLs, keyed by file-format label, plus the source download."""
        return self.result.get("download")

    @property
    def download_muxed(self) -> Optional[Dict[str, Any]]:
        """Muxed download URLs, keyed by file-format label."""
        return self.result.get("downloadMuxed")

    @property
    def source(self) -> Optional[str]:
        """Download URL of the source file. None once the source is removed from storage."""
        return self.result.get("source")

    @property
    def hls(self) -> Optional[str]:
        """HLS manifest URL from the adaptive streaming set."""
        streaming = self.streaming or {}
        return streaming.get("hls")

    @property
    def dash(self) -> Optional[str]:
        """DASH manifest URL from the adaptive streaming set."""
        streaming = self.streaming or {}
        return streaming.get("dash")

    @property
    def download_source(self) -> Optional[str]:
        """Source file URL from the download map (v2 FileOutputURIs.Download.source)."""
        download = self.download or {}
        return download.get("source")

    def __str__(self) -> str:
        return f"FileOutputResource({self.file_id})"
