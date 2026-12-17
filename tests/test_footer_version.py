"""Black-box tests: they talk to a RUNNING mynews over HTTP (BASE_URL, default http://127.0.0.1:8000)."""
import os
import re

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=30) as c:
        yield c


def test_footer_shows_version_from_version_endpoint(client):
    version_from_endpoint = client.get("/version").json()["version"]
    assert isinstance(version_from_endpoint, str) and version_from_endpoint.strip()

    r = client.get("/")
    assert r.status_code == 200
    m = re.search(r"<footer>.*?mynews v(.+?)</", r.text, re.S)
    assert m is not None, "no <footer> with 'mynews v<version>' found in index page"
    assert m.group(1).strip() == version_from_endpoint


def test_footer_has_no_unrendered_placeholder(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "{{VERSION}}" not in r.text


def test_version_removed_from_header(client):
    r = client.get("/")
    assert r.status_code == 200
    assert not re.search(r'<header>.*id="version".*</header>', r.text, re.S)
    assert re.search(r'<header>.*id="count".*</header>', r.text, re.S)
