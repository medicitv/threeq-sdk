# threeq-sdk

Python SDK wrapping the [3Q](https://www.3qsdn.com/) CDN API v3.

Provides JWT authentication with automatic token refresh and thin resource helpers.

## Install

```text
git+https://github.com/medicitv/threeq-sdk.git@0.1.0#egg=threeq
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
from threeq import get_client
from threeq.resources import FileResource

client = get_client(base_url="...", username="...", password="...")
file = FileResource(project_id=9378, file_id=12355901, client=client)
print(file.duration, file.video_width)
```

## Development

```bash
pip install -e ".[test]"
pytest
```
