# tests/auto/test_resources.py
import re

from app.resources import REFERENCES_DIR, _build_resource_list

EODHD_TOKEN_SHAPE = re.compile(r"\b[0-9a-f]{16}\.[0-9a-f]{8}\b", re.IGNORECASE)


def test_references_dir_exists():
    assert REFERENCES_DIR.is_dir()


def test_resource_list_not_empty():
    resources = _build_resource_list()
    assert len(resources) > 0


def test_resource_uris_unique():
    resources = _build_resource_list()
    uris = [r["uri"] for r in resources]
    assert len(uris) == len(set(uris))


def test_resource_fields():
    resources = _build_resource_list()
    for r in resources:
        assert "uri" in r
        assert "name" in r
        assert "mime_type" in r
        assert r["uri"].startswith("eodhd://references/")
        assert r["mime_type"] == "text/markdown"


def test_references_use_placeholder_tokens_in_examples():
    offenders = [
        f"{path.relative_to(REFERENCES_DIR)}:{number}"
        for path in sorted(REFERENCES_DIR.rglob("*"))
        if path.is_file()
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1)
        if EODHD_TOKEN_SHAPE.search(line)
    ]

    assert offenders == [], "examples must use YOUR_API_TOKEN, not a token-shaped value"
