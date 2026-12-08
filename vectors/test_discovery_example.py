"""Spec mesh-registry v0.12.9 §39: the discovery document (`/.well-known/a4sx.json`, schema `a4sx.discovery/1`). A small
reader that follows §39 exactly checks the example vector (`vectors/discovery-example-1.json`) and the rules a
reader must keep: an unknown schema or a missing required field ignores the document, a bad entry is ignored alone,
unknown fields are ignored at every level."""
from __future__ import annotations

import copy
import json
import re
from pathlib import Path

VEC = Path(__file__).parent / "discovery-example-1.json"
FAMILY = re.compile(r"^[a-z0-9][a-z0-9-]{0,39}\Z")
STATUS = ("released", "experimental", "testing", "preview")
SURFACE = ("cli", "plugin+sidecar", "sdk", "browser")
ISOLATION = ("reduced", "uid", "sandbox")


def read(raw: bytes):
    """§39.2-§39.5: the document as a reader keeps it, or None when it is ignored; invalid entries are dropped."""
    try:
        d = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return None
    if not isinstance(d, dict) or d.get("schema") != "a4sx.discovery/1":
        return None
    p = d.get("protocol")
    if not (isinstance(d.get("name"), str) and isinstance(p, dict) and isinstance(d.get("harnesses"), list)
            and all(isinstance(p.get(k), str) for k in ("spec", "version")) and p.get("status") in ("draft", "stable")):
        return None
    ok = []
    for h in d["harnesses"]:
        if not (isinstance(h, dict) and isinstance(h.get("family"), str) and FAMILY.match(h["family"])
                and h.get("status") in STATUS and h.get("surface") in SURFACE):
            continue
        iso = h.get("isolation")
        if iso is not None and not (isinstance(iso, list) and all(i in ISOLATION for i in iso)):
            continue
        ok.append(h)
    return {**d, "harnesses": ok}


def test_the_example_is_a_conforming_document():
    raw = VEC.read_bytes()
    doc = read(raw)
    assert doc is not None and doc["harnesses"] == json.loads(raw)["harnesses"]     # every entry is valid
    assert doc["schema"] == "a4sx.discovery/1" and doc["protocol"]["status"] == "draft"
    assert re.fullmatch(r"\d+\.\d+\.\d+", doc["protocol"]["version"])
    # §39: no review flag, no isolation note
    assert "independently_reviewed" not in doc["protocol"] and "isolation_note" not in doc
    assert set(doc) <= {"schema", "name", "summary", "protocol", "agents", "harnesses", "security_contact"}
    assert set(doc["agents"]) <= {"page", "orient_mesh", "capabilities", "authority"}
    # §39.6: its hosts are placeholders (no deployment's own host or contact)
    urls = [doc["protocol"][k] for k in ("spec", "vectors", "conformance") if k in doc["protocol"]]
    urls += [v for k, v in doc["agents"].items() if k != "authority"]
    assert urls and all(u.startswith("https://example.com/") for u in urls), urls
    assert doc["security_contact"] == "security@example.com"


def test_the_examples_version_is_this_spec_version():
    """v0.12.10 erratum (§39.6): the example's `protocol.version` is the version of the spec text it ships with."""
    head = (Path(__file__).resolve().parents[1] / "spec" / "mesh-registry-v0.12.md").read_text().splitlines()[1]
    m = re.match(r"^# a4sx mesh registry — v(\d+\.\d+\.\d+) \((?:public )?Draft\)$", head)
    assert m, head
    assert json.loads(VEC.read_text())["protocol"]["version"] == m.group(1)


def test_what_a_reader_ignores():
    base = json.loads(VEC.read_text())
    assert read(json.dumps({**base, "schema": "a4sx.discovery/2"}).encode()) is None
    for k in ("name", "protocol", "harnesses"):
        assert read(json.dumps({k2: v for k2, v in base.items() if k2 != k}).encode()) is None, k
    assert read(b"not json") is None
    bad = copy.deepcopy(base)
    bad["harnesses"] += [{"family": "Bad Family", "status": "released", "surface": "cli"},
                         {"family": "x", "status": "beta", "surface": "cli"},
                         {"family": "y", "status": "released", "surface": "desktop"},
                         {"family": "z", "status": "released", "surface": "cli", "isolation": ["vm"]},
                         {"family": "a" * 41, "status": "released", "surface": "cli"}]
    assert read(json.dumps(bad).encode())["harnesses"] == base["harnesses"]       # entries dropped, not the document
    ext = copy.deepcopy(base)
    ext["future"] = 1
    ext["protocol"]["future"] = 2
    ext["harnesses"][0]["future"] = 3
    ext["harnesses"].append({"family": "some-new-harness", "status": "testing", "surface": "sdk"})
    kept = read(json.dumps(ext).encode())
    assert kept is not None and len(kept["harnesses"]) == len(base["harnesses"]) + 1   # unknown fields and tokens kept
