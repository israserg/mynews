"""Black-box tests for the logo rain canvas (BASE_URL, default http://127.0.0.1:8000)."""
import os

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=30) as c:
        yield c


def test_page_has_canvas(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "<canvas" in r.text
    assert 'id="logo-rain"' in r.text


def test_canvas_is_click_through_and_fixed(client):
    html = client.get("/").text
    assert "#logo-rain" in html
    assert "pointer-events: none" in html
    assert "position: fixed" in html


def test_reduced_motion_and_raf(client):
    html = client.get("/").text
    assert "prefers-reduced-motion" in html
    assert "requestAnimationFrame" in html
    assert "visibilitychange" in html
    assert "/api/brands" in html


def test_logo_files_are_svg(client):
    assert "logo-rain" in client.get("/").text
    r = client.get("/api/brands")
    assert r.status_code == 200
    data = r.json()
    assert isinstance(data, list)
    assert len(data) > 0
    with_file = []
    for key in data:
        resp = client.get(f"/static/logos/{key}.svg")
        if resp.status_code == 200:
            with_file.append((key, resp))
    assert any(k in ("claude", "gemini") for k, _ in with_file)
    for key, resp in with_file:
        assert resp.headers["content-type"].startswith("image/svg+xml"), key
        assert "<svg" in resp.text, key
