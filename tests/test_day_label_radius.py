"""Black-box tests for the weekday label (.day) border radius (BASE_URL, like test_api.py)."""
import os
import re

import httpx
import pytest

BASE_URL = os.environ.get("BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="module")
def client():
    with httpx.Client(base_url=BASE_URL, timeout=30) as c:
        yield c


def _style_block(html):
    m = re.search(r"<style[^>]*>(.*?)</style>", html, re.S)
    assert m, "no inline <style> block in /"
    return m.group(1)


def _rules_for(css, selector):
    # Returns the declaration bodies of every rule whose selector list includes `selector`.
    bodies = []
    for m in re.finditer(r"([^{}]+)\{([^}]*)\}", css):
        selectors = [s.strip() for s in m.group(1).split(",")]
        if selector in selectors:
            bodies.append(m.group(2))
    return bodies


def test_day_label_has_small_radius(client):
    r = client.get("/")
    assert r.status_code == 200
    css = _style_block(r.text)
    bodies = _rules_for(css, ".day")
    assert bodies, "no .day rule in the inline style"
    joined = " ".join(bodies)
    assert re.search(r"border-radius:\s*5px", joined)
    assert "999px" not in joined


def test_chip_radius_unchanged(client):
    r = client.get("/")
    css = _style_block(r.text)
    bodies = _rules_for(css, ".chip")
    assert bodies, "no .chip rule in the inline style"
    assert re.search(r"border-radius:\s*999px", " ".join(bodies))


def test_day_class_still_used(client):
    r = client.get("/")
    assert 'className = "day"' in r.text
