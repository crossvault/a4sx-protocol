# SPDX-License-Identifier: Apache-2.0
"""Instances, member tokens and request proof of possession: §2.5, §4.3, §4.4, §4.6, §5.6."""
from __future__ import annotations

import os
import time

import pytest

from conformance._lib import client as C
from conformance._lib import crypto

MEMBER_TYP = "a4sx-mesh-member+jwt"


@pytest.mark.req("MR-INST-1", "MR-INST-2")
def test_registration_and_its_idempotent_repeat(cells, join_key):
    c = cells(join_key, mint=False)
    ins = c.instance
    assert ins["instance_id"].startswith("ins_") and ins["aid"] == c.key.aid, ins
    assert ins.get("status") in ("active", "pending"), ins
    again = c.register()                                  # the same key, the same mesh, still active
    assert again.status == 200, again
    assert again.json()["instance"]["instance_id"] == ins["instance_id"]


@pytest.mark.req("MR-INST-3")
def test_an_aid_not_derived_from_the_key_is_bad_aid(cells, join_key):
    c = cells(join_key, register=False)
    other = crypto.InstanceKey()
    r = c.register(aid=other.aid)
    assert (r.status, r.code) == (400, "bad_aid"), r


@pytest.mark.req("MR-INST-4")
def test_a_key_that_is_not_ed25519_is_bad_pop_key(cells, join_key):
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec
    c = cells(join_key, register=False)
    der = ec.generate_private_key(ec.SECP256R1()).public_key().public_bytes(
        serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)
    r = c.register(pop_spki=crypto.b64u(der))
    assert (r.status, r.code) == (400, "bad_pop_key"), r


@pytest.mark.req("MR-INST-5")
def test_a_registration_proof_that_does_not_verify_is_pop_invalid(api, cells, join_key, mesh_id):
    c = cells(join_key, register=False)
    path = f"/meshes/{mesh_id}/instances"
    body = c.key.registration_body(path, name=c.name)
    body["proof"] = c.key.pop("POST", path, b"{}", iid="new")       # signed over another body
    r = api.request("POST", path, headers=C.bearer(join_key), json_body=body)
    assert (r.status, r.code) == (401, "pop_invalid"), r


@pytest.mark.req("MR-TOK-1", "MR-TOK-2", "MR-TOK-3")
def test_the_member_token(cells, join_key, mesh_id, jwks):
    c = cells(join_key, mint=False)
    r = c.mint()
    assert r.status == 200, r
    d = r.json()
    assert {"member_token", "exp", "link_tokens_url", "revocations_url", "jwks_url"} <= set(d), d
    tok = d["member_token"]
    assert len(tok) <= 2048
    header, claims, _sig = crypto.jws_parts(tok)
    assert header.get("alg") == "RS256" and header.get("typ") == MEMBER_TYP, header
    assert crypto.rs256_verify(tok, jwks), "the member token doesn't verify against the published JWKS"
    assert claims["aud"] == mesh_id and isinstance(claims["aud"], str)
    assert claims["sub"] == c.instance_id
    assert claims["aid"] == c.key.aid == crypto.mesh_aid(c.key.raw)
    assert claims["cnf"].get("spki_s256") == c.key.s256
    assert claims["role"] in ("owner", "admin", "member")
    assert isinstance(claims.get("mbr"), str) and claims["mbr"].startswith("mbr_")
    assert isinstance(claims.get("jti"), str) and claims["jti"]
    assert isinstance(claims.get("iss"), str) and claims["iss"]
    assert claims["exp"] - claims["iat"] == 600
    assert abs(claims["iat"] - time.time()) < 300
    if isinstance(d["exp"], int):
        assert d["exp"] == claims["exp"], (d["exp"], claims["exp"])


@pytest.mark.req("MR-POP-1")
@pytest.mark.parametrize("skew", [-121 - 30, 121 + 30])
def test_a_pop_outside_the_window_is_refused(pair, skew):
    a, _b = pair
    r = a.mt("GET", "/peers", pop_kw={"ts": int(time.time()) + skew})
    assert (r.status, r.code) == (401, "pop_invalid"), r


@pytest.mark.req("MR-POP-2")
def test_a_replayed_nonce_is_refused(pair):
    a, _b = pair
    nonce = crypto.b64u(os.urandom(16))
    first = a.mt("GET", "/peers", pop_kw={"nonce": nonce})
    assert first.status == 200, first
    again = a.mt("GET", "/peers", pop_kw={"nonce": nonce})
    assert (again.status, again.code) == (401, "pop_invalid"), again


@pytest.mark.req("MR-POP-3")
def test_a_pop_over_another_request_is_refused(pair, mesh_id):
    a, _b = pair
    wrong_path = a.key.pop("GET", f"/meshes/{mesh_id}/revocations", b"", iid=a.instance_id)
    r = a.mt("GET", "/peers", pop=wrong_path)
    assert (r.status, r.code) == (401, "pop_invalid"), r
    body = {"presence": "online", "candidates": [], "relay_for_mesh": False, "seq": 10 ** 9}
    wrong_body = a.key.pop("PUT", f"/meshes/{mesh_id}/peers/self", b"{}", iid=a.instance_id)
    r = a.mt("PUT", "/peers/self", body, pop=wrong_body)
    assert (r.status, r.code) == (401, "pop_invalid"), r


@pytest.mark.req("MR-POP-4")
def test_a_pop_for_another_instance_is_refused(pair, mesh_id):
    a, b = pair
    path = f"/meshes/{mesh_id}/peers"
    # b's key signs a PoP naming b, sent with a's token: the header's instance_id isn't the token's sub
    r = a.mt("GET", "/peers", pop=b.key.pop("GET", path, b"", iid=b.instance_id))
    assert (r.status, r.code) == (401, "pop_invalid"), r
    # a's own instance id, but b's key: the signature doesn't verify against a's registered key
    r = a.mt("GET", "/peers", pop=b.key.pop("GET", path, b"", iid=a.instance_id))
    assert (r.status, r.code) == (401, "pop_invalid"), r


@pytest.mark.req("MR-POP-5")
def test_no_pop_header_is_refused(api, pair, mesh_id):
    a, _b = pair
    r = api.get(f"/meshes/{mesh_id}/peers", headers=C.bearer(a.fresh_token()))
    assert (r.status, r.code) == (401, "pop_invalid"), r
