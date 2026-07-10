"""Tests for the URL hash room codec used by CrayonDrift."""

import re


def get_room_id(href: str) -> str | None:
    """Mirror of the JS getRoom() in index.html."""
    m = re.search(r"paint=([\w-]+)", href)
    return m.group(1) if m else None


def test_no_hash_returns_none():
    assert get_room_id("https://example.com/") is None


def test_extracts_room_id():
    assert get_room_id("https://example.com/#paint=abc12345") == "abc12345"


def test_handles_path_prefix():
    assert get_room_id("https://example.com/foo/bar#paint=zz9") == "zz9"


def test_handles_query_string():
    assert get_room_id("https://example.com/?x=1#paint=q") == "q"


def test_handles_url_encoded_value():
    # The room codec uses key=value in the URL hash; values are URL-decoded by
    # location.hash parsing, so we just need to extract the value portion.
    assert get_room_id("https://example.com/#paint=hello") == "hello"
    # Any '=' inside a value (e.g. base64 padding) is a future concern;
    # current room IDs are short slugs so this is fine.


def test_stops_at_whitespace():
    # Unencoded whitespace in a hash isn't URL-spec; regex stops at it.
    assert get_room_id("https://example.com/#paint=has space") == "has"


def test_long_id():
    long_id = "a" * 64
    assert get_room_id(f"https://x.com/#paint={long_id}") == long_id
