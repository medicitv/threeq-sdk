import logging
from typing import Optional, Dict, Any

from .client import JWT3QClient

logger = logging.getLogger(__name__)


class FileResource:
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

    def __init__(
        self,
        project_id: int,
        file_id: int,
        client: JWT3QClient,
        params: Optional[Dict[str, Any]] = None,
    ):
        """
        Initialize a FileResource.

        Args:
            project_id: The 3Q project ID
            file_id: The file ID within the project
            client: Authenticated JWT3QClient instance (required)
            params: Optional query parameters to override defaults
        """
        if client is None:
            raise TypeError("FileResource requires an explicit JWT3QClient instance")

        self.project_id = project_id
        self.file_id = file_id
        self.params = {**self.default_params, **(params or {})}
        self._client = client

        # Cache for API response data
        self._raw_response: Optional[Dict[str, Any]] = None
        self._result_data: Optional[Dict[str, Any]] = None
        self._loaded = False

    @property
    def endpoint(self) -> str:
        """Get the API endpoint for this file."""
        return self.path_template.format(project_id=self.project_id, file_id=self.file_id)

    def fetch(self, force: bool = False) -> Dict[str, Any]:
        """
        Fetch file data from the API.

        Args:
            force: If True, fetch even if data is already cached

        Returns:
            The complete API response (with metadata and result)

        Raises:
            Exception: If the API request fails
        """
        if not force and self._loaded:
            return self._raw_response

        logger.debug(f"Fetching file resource: project_id={self.project_id}, file_id={self.file_id}")

        try:
            response = self._client.get(self.endpoint, params=self.params)
            response.raise_for_status()

            self._raw_response = response.json()
            self._result_data = self._raw_response.get('result', {})
            self._loaded = True

            logger.debug(f"File resource fetched successfully: {self.file_id}")
            return self._raw_response

        except Exception as e:
            logger.error(f"Error fetching file resource (project={self.project_id}, file={self.file_id}): {e}")
            raise

    def refresh(self) -> Dict[str, Any]:
        """
        Refresh file data from the API, bypassing cache.

        Returns:
            The refreshed API response data
        """
        return self.fetch(force=True)

    @property
    def raw_response(self) -> Dict[str, Any]:
        """
        Get the complete raw API response (metadata + result).

        Returns:
            The complete response dictionary
        """
        if not self._loaded:
            self.fetch()
        return self._raw_response

    @property
    def result(self) -> Dict[str, Any]:
        """
        Get the result portion of the API response.

        Returns:
            The 'result' dictionary from the API response
        """
        if not self._loaded:
            self.fetch()
        return self._result_data

    @property
    def api_metadata(self) -> Dict[str, Any]:
        """
        Get the API metadata (status, version, processing time, etc.).

        Returns:
            The 'metadata' dictionary from the API response
        """
        return self.raw_response.get('metadata', {})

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

    def __repr__(self) -> str:
        """String representation of the FileResource."""
        return f"<FileResource project_id={self.project_id} file_id={self.file_id} loaded={self._loaded}>"

    def __str__(self) -> str:
        """User-friendly string representation."""
        if self._loaded and self.title:
            return f"FileResource({self.file_id}): {self.title}"
        return f"FileResource({self.file_id})"
