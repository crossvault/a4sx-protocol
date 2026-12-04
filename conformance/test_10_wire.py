# SPDX-License-Identifier: Apache-2.0
"""Wire format and the error envelope: §1.5 conventions, §4.6 the JWKS, §5.0 common rules, §6.1 the error shape,
§7.3 non-existence."""
from __future__ import annotations

import re
import secrets

import pytest

from conformance._lib import client as C
from conformance._lib import crypto

CODE_RE = re.compile(r"^[a-z][a-z0-9_]*$")
ID_RE = {"msh": re.compile(r"^msh_[0-9a-f]{32}$"), "ins": re.compile(r"^ins_[0-9a-f]{32}$"),
         "mbr": re.compile(r"^mbr_[0-9a-f]{32}$")}
RFC3339_Z = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")


def assert_envelope(r: C.Response) -> dict:
    """§6.1: `{"error": {"code", "message", "details", "request_id"}}` with a stable snake_case code."""
    assert r.status >= 400, r
    assert r.headers.get("content-type", "").startswith("application/json"), r.headers
    body = r.json()
    assert isinstance(body, dict) and set(body) == {"error"}, body
    e = body["error"]
    assert isinstance(e, dict) and {"code", "message", "request_id"} <= set(e), e
    assert isinstance(e["code"], str) and CODE_RE.match(e["code"]), e
    assert isinstance(e["message"], str) and e["message"], e
    assert isinstance(e["request_id"], str) and e["request_id"], e
    assert isinstance(e.get("details", {}), (dict, type(None))), e
    return e


def random_mesh() -> str:
    return "msh_" + secrets.token_hex(16)


@pytest.mark.req("MR-WIRE-2")
def test_jwks_is_public_cached_and_rs256(api, jwks):
    r = api.get("/.well-known/a4sx-mesh-jwks.json")          # no credential at all
    assert r.status == 200
    cc = {p.strip().lower() for p in r.headers.get("cache-control", "").split(",")}
    assert "public" in cc and "max-age=300" in cc, r.headers.get("cache-control")
    keys = jwks.get("keys")
    assert isinstance(keys, list) and keys, jwks
    for k in keys:
        assert k.get("kty") == "RSA" and k.get("alg") == "RS256" and k.get("use") == "sig", k
        assert isinstance(k.get("kid"), str) and k["kid"], k
        assert crypto.rsa_bits(k) >= 2048, k["kid"]
    assert len({k["kid"] for k in keys}) == len(keys)


@pytest.mark.req("MR-WIRE-1", "MR-ERR-1")
def test_errors_use_the_envelope(api, mesh_id):
    r = api.get(f"/meshes/{mesh_id}/peers")                  # a member-token route, no credential
    e = assert_envelope(r)
    assert (r.status, e["code"]) == (401, "auth_missing")


@pytest.mark.req("MR-WIRE-1", "MR-WIRE-3")
def test_a_mesh_nobody_can_see_is_mesh_not_found(api, mesh_id, join_key):
    missing = api.get(f"/meshes/{random_mesh()}", headers=C.bearer(join_key))
    e = assert_envelope(missing)
    assert (missing.status, e["code"]) == (404, "mesh_not_found")
    # the details never say whether the mesh exists (§6.1)
    assert not (e.get("details") or {}), e


@pytest.mark.req("MR-WIRE-4", "MR-WIRE-5", "MR-INST-1")
def test_ids_and_timestamps_have_their_shapes(api, mesh_id, pair):
    a, _b = pair
    assert ID_RE["msh"].match(mesh_id), mesh_id
    assert ID_RE["ins"].match(a.instance_id), a.instance_id
    r = a.publish()
    assert r.status == 200, r
    assert RFC3339_Z.match(r.json()["expires_at"]), r.json()


@pytest.mark.req("MR-WIRE-6", "MR-WIRE-1")
def test_a_body_over_16_kib_is_refused(api, pair):
    a, _b = pair
    big = b'{"presence":"online","pad":"' + b"x" * (17 * 1024) + b'"}'
    r = a.mt("PUT", "/peers/self", raw=big)
    e = assert_envelope(r)
    assert (r.status, e["code"]) == (400, "body_too_large"), r
