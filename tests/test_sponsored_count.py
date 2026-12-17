"""Black-box tests for the sponsored-items counter in the page header (BASE_URL, like tests/test_api.py)."""
import os
import re

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=30) as c:
        yield c


def test_header_has_sponsored_count_element(client):
    r = client.get("/")
    assert r.status_code == 200
    assert re.search(r'<header>.*id="sponsored-count".*</header>', r.text, re.S)


def test_script_counts_sponsored_items(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "it.together_with && it.together_with.link" in r.text
    assert 'getElementById("sponsored-count")' in r.text


def test_news_has_real_sponsored_items(client):
    r = client.get("/api/news")
    assert r.status_code == 200
    items = r.json()
    assert len(items) >= 1
    assert any(it["together_with"] and it["together_with"]["link"] for it in items)
