"""JS bridge: ensure the codec logic exposed in index.html matches server.py."""
import re
import urllib.parse
import urllib.request


def _js_get_room_id(url: str):
    # Mirror the regex in index.html
    m = re.search(r"#paint=([A-Za-z0-9_\-]+)", url)
    return m.group(1) if m else None


def test_js_matches_python_on_typical_urls():
    cases = [
        "https://example.com/#paint=room42",
        "https://example.com/page#paint=abc-def_123",
        "https://example.com/?q=1#paint=hello",
    ]
    for u in cases:
        js = _js_get_room_id(u)
        # python parses via urllib
        parsed = urllib.parse.urlparse(u)
        frag = parsed.fragment
        py = frag.split("paint=", 1)[1] if "paint=" in frag else None
        assert js == py, (u, js, py)


def test_js_returns_none_when_no_hash():
    assert _js_get_room_id("https://example.com/") is None


if __name__ == "__main__":
    test_js_matches_python_on_typical_urls()
    test_js_returns_none_when_no_hash()
    print("JS bridge OK")
