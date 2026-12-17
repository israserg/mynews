"""Black-box tests for the visible Date column badge (BASE_URL, like test_api.py)."""
import os
import re

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")
ROW_BACKGROUND = "#ececec"  # darkest table row background


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=30) as c:
        yield c


def _style_block(html):
    m = re.search(r"<style[^>]*>(.*?)</style>", html, re.S)
    assert m, "no inline <style> block in /"
    return m.group(1)


def _day_rule_body(css):
    m = re.search(r"\.day\s*\{([^}]*)\}", css)
    assert m, "the inline <style> must contain a .day rule"
    return m.group(1)


def _relative_luminance(colour):
    channels = []
    for i in (1, 3, 5):
        c = int(colour[i:i + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4)
    r, g, b = channels
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _contrast_ratio(a, b):
    la, lb = sorted((_relative_luminance(a), _relative_luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def test_day_rule_exists(client):
    r = client.get("/")
    assert r.status_code == 200
    assert re.search(r"\.day\s*\{([^}]*)\}", _style_block(r.text)) is not None


def test_day_rule_has_no_background(client):
    r = client.get("/")
    assert r.status_code == 200
    body = _day_rule_body(_style_block(r.text))
    assert re.search(r"background", body) is None, "the .day badge must not set a background"


def test_day_text_colour_has_contrast(client):
    r = client.get("/")
    assert r.status_code == 200
    body = _day_rule_body(_style_block(r.text))
    m = re.search(r"color\s*:\s*(#[0-9a-fA-F]{6})\b", body)
    assert m, "the .day rule must set color to a 6-digit hex value"
    ratio = _contrast_ratio(m.group(1), ROW_BACKGROUND)
    assert ratio >= 4.5, f".day colour {m.group(1)} vs {ROW_BACKGROUND} has contrast {ratio:.2f}, need >= 4.5"


def test_date_cells_use_day_class(client):
    r = client.get("/")
    assert r.status_code == 200
    assert 'tdDate.className = "day"' in r.text
