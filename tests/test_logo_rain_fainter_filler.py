"""Black-box tests for the fainter filler logos and larger news target (BASE_URL, default http://127.0.0.1:8000)."""
import os

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture
def client():
    with httpx.Client(base_url=BASE_URL, timeout=10) as c:
        yield c


def test_filler_opacity_is_010(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "0.10" in r.text
    assert "0.18" not in r.text
    assert "alpha: isNews ? 0.35 : 0.10" in r.text


def test_news_target_is_20(client):
    html = client.get("/").text
    assert "NEWS_TARGET = 20" in html
    assert "NEWS_TARGET = 15" not in html


def test_news_opacity_and_max_unchanged(client):
    html = client.get("/").text
    assert "0.35" in html
    assert "const MAX = 25" in html
    # also pin the new values so this test fails on the old code
    assert "NEWS_TARGET = 20" in html
