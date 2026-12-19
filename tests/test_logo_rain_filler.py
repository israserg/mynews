"""Black-box tests for the filler brands in the logo rain (BASE_URL, default http://127.0.0.1:8000)."""
import os

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")

KNOWN = {"claude", "gemini", "openai", "deepseek", "perplexity", "mistral", "huggingface", "meta", "ollama", "copilot",
         "apple", "argo", "github", "gitlab", "jenkins", "kubernetes", "linux", "nginx", "nomad", "nvidia",
         "python", "spacex", "tesla"}

GUARD = "keys.length === 0) return"


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=30) as c:
        yield c


def test_news_brands_still_known(client):
    r = client.get("/api/brands")
    assert r.status_code == 200
    brands = r.json()
    assert isinstance(brands, list) and len(brands) > 0
    assert all(k in KNOWN for k in brands)
    # The page must keep working (and use filler) for any brand list.
    assert GUARD not in client.get("/").text


def test_filler_brands_exist(client):
    rb = client.get("/api/brands")
    rc = client.get("/api/brand-colors")
    assert rb.status_code == 200 and rc.status_code == 200
    brands, colors = rb.json(), rc.json()
    assert len(colors) > len(brands)
    filler = set(colors) - set(brands)
    assert filler
    assert all(isinstance(k, str) and k for k in filler)
    assert "0.18" in client.get("/").text


def test_page_has_both_opacities(client):
    html = client.get("/").text
    assert "0.35" in html
    assert "0.18" in html


def test_page_no_longer_stops_on_empty_brands(client):
    assert GUARD not in client.get("/").text


def test_page_has_filler_logic(client):
    assert "Object.keys(colors)" in client.get("/").text
