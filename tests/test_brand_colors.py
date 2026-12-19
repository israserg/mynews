"""Black-box tests for /api/brand-colors and the logo-rain page script."""
import os
import re

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=30) as c:
        yield c


def test_brand_colors_shape(client):
    r = client.get("/api/brand-colors")
    assert r.status_code == 200
    d = r.json()
    assert isinstance(d, dict)
    assert len(d) >= 23
    for key, value in d.items():
        assert isinstance(value, str) and re.fullmatch(r"#[0-9A-Fa-f]{6}", value), key
    assert d["claude"] == "#D97757"
    assert d["nvidia"] == "#76B900"


def test_brand_colors_cover_brands(client):
    colors = client.get("/api/brand-colors").json()
    brands = client.get("/api/brands").json()
    assert isinstance(brands, list)
    assert colors
    assert set(brands) <= set(colors)


def test_brand_colors_expected_keys(client):
    colors = client.get("/api/brand-colors").json()
    for key in ("openai", "github", "kubernetes"):
        assert key in colors
    assert colors["openai"] == "#C9D1D9"


def test_page_uses_colors_and_opacity(client):
    r = client.get("/")
    assert r.status_code == 200
    assert "/api/brand-colors" in r.text
    assert "globalAlpha = 0.35" in r.text
    assert "globalAlpha = 0.18" not in r.text
    assert "globalAlpha = 0.12" not in r.text


def test_tesla_color_lightened(client):
    colors = client.get("/api/brand-colors").json()
    assert "tesla" in colors and "claude" in colors
    assert colors["tesla"] == "#FF4D4D"
    assert colors["claude"] == "#D97757"


def test_page_mixes_colors_with_white(client):
    text = client.get("/").text
    assert "0.6 *" in text
    assert "0.4 * 255" in text
