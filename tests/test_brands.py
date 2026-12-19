"""Black-box tests for /api/brands (BASE_URL, default http://127.0.0.1:8000)."""
import os

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")

KNOWN = {"claude", "gemini", "openai", "deepseek", "perplexity", "mistral", "huggingface", "meta", "ollama", "copilot",
         "apple", "argo", "github", "gitlab", "jenkins", "kubernetes", "linux", "nginx", "nomad", "nvidia",
         "python", "spacex", "tesla"}


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=30) as c:
        yield c


def test_brands_status_and_type(client):
    r = client.get("/api/brands")
    assert r.status_code == 200
    assert isinstance(r.json(), list)


def test_brands_known_keys_no_duplicates(client):
    data = client.get("/api/brands").json()
    assert len(data) > 0
    assert all(k in KNOWN for k in data)
    assert len(set(data)) == len(data)


def test_brands_sample_contains_claude_and_gemini(client):
    data = client.get("/api/brands").json()
    assert "claude" in data and "gemini" in data
