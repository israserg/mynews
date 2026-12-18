"""Black-box tests for the dark colour scheme of the mynews page (BASE_URL, like test_api.py)."""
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


def _background_for(css, marker):
    # Returns the background colour set by the first rule whose selector contains `marker`.
    for m in re.finditer(r"([^{}]+)\{([^}]*)\}", css):
        if marker in m.group(1):
            bg = re.search(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{6})\b", m.group(2))
            if bg:
                return bg.group(1)
    return None


def _channels(colour):
    return [int(colour[i:i + 2], 16) for i in (1, 3, 5)]


def _body_rule(css):
    m = re.search(r"(?<![-\w.#])body\s*\{([^}]*)\}", css)
    assert m, "the inline <style> must contain a body rule"
    return m.group(1)


def test_body_background_is_dark(client):
    r = client.get("/")
    assert r.status_code == 200
    m = re.search(r"background(?:-color)?\s*:\s*(#[0-9a-fA-F]{6})\b", _body_rule(_style_block(r.text)))
    assert m, "the body rule must set a 6-digit hex background"
    assert all(c <= 0x3F for c in _channels(m.group(1))), f"body background {m.group(1)} must be dark"


def test_body_text_is_light(client):
    r = client.get("/")
    assert r.status_code == 200
    m = re.search(r"(?<![-\w])color\s*:\s*(#[0-9a-fA-F]{6})\b", _body_rule(_style_block(r.text)))
    assert m, "the body rule must set a 6-digit hex text colour"
    assert all(c >= 0xC0 for c in _channels(m.group(1))), f"body text {m.group(1)} must be light"


def test_odd_rows_are_dark(client):
    r = client.get("/")
    assert r.status_code == 200
    colour = _background_for(_style_block(r.text), "nth-child(odd)")
    assert colour is not None, "a rule with nth-child(odd) must set a background colour"
    assert all(c <= 0x3F for c in _channels(colour)), f"odd row colour {colour} must be dark"


def test_even_rows_are_dark(client):
    r = client.get("/")
    assert r.status_code == 200
    colour = _background_for(_style_block(r.text), "nth-child(even)")
    assert colour is not None, "a rule with nth-child(even) must set a background colour"
    assert all(c <= 0x3F for c in _channels(colour)), f"even row colour {colour} must be dark"


def test_row_colours_differ_when_dark(client):
    r = client.get("/")
    assert r.status_code == 200
    css = _style_block(r.text)
    odd = _background_for(css, "nth-child(odd)")
    even = _background_for(css, "nth-child(even)")
    assert odd is not None and even is not None, "both odd and even row backgrounds must be set"
    assert odd.lower() != even.lower(), f"odd ({odd}) and even ({even}) rows need different colours"
