# tests/auto/test_resources.py
import re
from pathlib import Path

import pytest
from app.resources import REFERENCES_DIR, _build_resource_list

EODHD_KEY_SHAPE = re.compile(r"[0-9a-f]{32,}|[0-9a-f]{14,}\.[0-9a-f]{8,}", re.IGNORECASE)
REPO_ROOT = Path(__file__).resolve().parents[2]
PLACES_WITH_EXAMPLES = ("app", "entrypoints", "tests/manual", "README.md")
HEX = "0123456789abcdef"
SYNTHETIC_KEYS = {
    "current: 32 hex": HEX + HEX,
    "legacy: 14 hex, dot, 8 digits": HEX[:14] + "." + "12345678",
    "16 hex, dot, 8 hex": HEX + "." + HEX[-8:],
}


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


def _lines_with_a_key(root: Path) -> list[str]:
    files = [root] if root.is_file() else sorted(root.rglob("*"))

    return [
        f"{path}:{number}"
        for path in files
        if path.is_file() and path.suffix != ".pyc"
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), start=1)
        if EODHD_KEY_SHAPE.search(line)
    ]


@pytest.mark.parametrize("place", PLACES_WITH_EXAMPLES)
def test_examples_use_a_placeholder_instead_of_a_key(place):
    offenders = _lines_with_a_key(REPO_ROOT / place)

    assert offenders == [], "examples must use a placeholder such as YOUR_API_TOKEN, not a key-shaped value"


@pytest.mark.parametrize("key", SYNTHETIC_KEYS.values(), ids=SYNTHETIC_KEYS.keys())
def test_the_guard_sees_every_key_shape(tmp_path, key):
    example = tmp_path / "example.md"
    example.write_text(f"# Example\ncurl https://eodhd.com/api/user?api_token={key}&fmt=json\n", encoding="utf-8")

    assert _lines_with_a_key(tmp_path) == [f"{example}:2"]
