# threeq-sdk

Python SDK wrapping the [3Q](https://www.3qsdn.com/) CDN API v3.

Provides JWT authentication with automatic token refresh and thin resource helpers.

## Install

```text
git+https://github.com/medicitv/threeq-sdk.git@0.1.3#egg=threeq
```

Local editable install:

```bash
pip install -e /path/to/threeq-sdk
```

## Usage

```python
from threeq import get_client

client = get_client(
    base_url="https://api.example.com",
    username="...",
    password="...",
)
response = client.get("/files")
```

```python
from threeq import FileResource, get_client

client = get_client(base_url="...", username="...", password="...")
file = FileResource(project_id=9378, file_id=12355901, client=client)
print(file.title, file.duration, file.video_width)
```

`FileResource` always takes an explicit `client` so callers control auth lifecycle
and do not rely on process-wide singleton state.

```python
from threeq import FileOutputResource, get_client

client = get_client(base_url="https://api.3qsdn.com/v3", username="...", password="...")
output = FileOutputResource(project_id=9378, file_id=12355901, client=client)
print(output.hls, output.source, output.download_source)
```

`FileOutputResource` calls `GET /projects/{projectId}/files/{fileId}/output`.
It accepts the documented top-level URL object and the `metadata` / `result` envelope.

## Development

```bash
pip install -e ".[test]"
pytest
```
