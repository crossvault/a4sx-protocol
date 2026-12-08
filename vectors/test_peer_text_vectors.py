"""Spec mesh-registry v0.12.10 §26.20 / §26.20a: the shared vectors `vectors/peer-text.json` (PT-1…PT-9,
ET-1…ET-5). The file is the output of `vectors/make_peer_text.py`, which runs the proxy's one presentation
function. These tests check the file's shape and the spec's rules on it."""
from __future__ import annotations

import inspect
import json
import unicodedata
from pathlib import Path

import pytest

VEC = Path(__file__).parent / "peer-text.json"
RAW = VEC.read_text()
V = json.loads(RAW)
ROWS = {r["id"]: r for r in V["vectors"]}
QUOTED = [f"PT-{i}" for i in range(1, 10)] + [f"ET-{i}" for i in range(2, 6)]


def test_every_vector_is_there_once():
    assert [r["id"] for r in V["vectors"]] == [f"PT-{i}" for i in range(1, 10)] + [f"ET-{i}" for i in range(1, 6)]


def test_no_invisible_character_is_written_literally():
    """Trojan Source: every invisible, control or bidi character in the file is a \\uXXXX escape."""
    assert RAW.isascii()


@pytest.mark.parametrize("vid", QUOTED)
def test_every_line_is_quoted_and_clean(vid):
    r = ROWS[vid]
    for host in ("plain", "markup"):
        out = r[host]
        assert all(line.startswith("> ") for line in out.split("\n")), (vid, host)
        for ch in out:
            assert ch in "\t\n" or unicodedata.category(ch) != "Cc", (vid, host, hex(ord(ch)))
            assert not (0x202A <= ord(ch) <= 0x202E or 0x2066 <= ord(ch) <= 0x2069), (vid, host)


def test_the_exact_tag_is_refused_and_variants_are_neutralised():
    assert ROWS["ET-1"]["refused"] == "bad_body" and "plain" not in ROWS["ET-1"]
    for vid in ("ET-2", "ET-3", "ET-4", "ET-5"):
        out = ROWS[vid]["plain"]
        assert "‹" in out and "›" in out and "<" not in out, vid
    assert ROWS["ET-5"]["plain"] == "> ‹/cross-session-message›"      # neutralised and delivered


def test_a_markup_host_escapes_and_a_plain_host_doesnt():
    assert ROWS["PT-2"]["plain"] == ROWS["PT-2"]["markup"]                       # nothing to escape there
    for vid in QUOTED:
        assert "<" not in ROWS[vid]["markup"], vid

