"""Black-box tests for the vertical alignment of the weekday label (.day) (BASE_URL, like test_api.py)."""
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
    bodies = []
    for m in re.finditer(r"([^{}]+)\{([^}]*)\}", css):
        selectors = [s.strip() for s in m.group(1).split(",")]
        if selector in selectors:
            bodies.append(m.group(2))
    return bodies


def _day_css(client):
    r = client.get("/")
    assert r.status_code == 200
    bodies = _rules_for(_style_block(r.text), ".day")
    assert bodies, "no .day rule in the inline style"
    return " ".join(bodies)


def test_day_cell_is_vertically_centered(client):
    assert re.search(r"vertical-align:\s*middle", _day_css(client))


def test_day_cell_is_a_real_table_cell(client):
    assert "inline-block" not in _day_css(client)
