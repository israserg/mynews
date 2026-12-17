"""mynews with the sample data in ci/sample instead of tldr.tech. For tests only, never deployed.

Run through scripts/test_local.py with MYNEWS_OFFLINE=1.
"""
from pathlib import Path
from urllib.parse import urlparse

import httpx

from app import feed
from app.main import app  # noqa: F401  (served by uvicorn as ci.offline_app:app)

SAMPLE = Path(__file__).parent / "sample"


def _sample_get(url: str, **_) -> httpx.Response:
    if url == feed.FEED_URL:
        name = "feed.xml"
    else:  # an issue page: every other day has a sponsor
        day = urlparse(url).path.rsplit("-", 1)[-1]
        if not url.startswith("https://tldr.tech/ai/") or not day.isdigit():
            raise httpx.ConnectError(f"offline: no sample for {url}")
        name = "sponsored.html" if int(day) % 2 == 0 else "plain.html"
    return httpx.Response(200, content=(SAMPLE / name).read_bytes(), request=httpx.Request("GET", url))


feed.httpx.get = _sample_get  # this process only serves the tests
