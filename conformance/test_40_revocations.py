# SPDX-License-Identifier: Apache-2.0
"""Revocation lists and link tokens: §4.6, §4.7, §5.8; what a revoked instance's token gets (§6.2)."""
from __future__ import annotations

import time

import pytest

from conformance._lib import crypto
from conformance._lib.util import own_list, wait_until

LIST_TYP = "a4sx-mesh-revocations+jwt"


@pytest.mark.req("MR-REV-1", "MR-REV-2")
def test_the_own_list_is_signed_and_well_formed(pair, jwks, mesh_id):
    a, _b = pair
    header, c = own_list(a, jwks)
    assert header.get("alg") == "RS256" and header.get("typ") == LIST_TYP, header
    assert c["aud"] == mesh_id and isinstance(c.get("iss"), str)
    assert isinstance(c["seq"], int) and c["seq"] >= 0
    assert c["mesh_status"] == "active"
    assert "merged_into" not in c
    assert isinstance(c["entries"], list)
    for e in c["entries"]:
        assert set(e) >= {"kind", "id", "at"}, e
        assert e["kind"] in ("member", "instance", "key", "fed", "mesh"), e
        assert isinstance(e["at"], int) and not isinstance(e["at"], bool), e
    assert isinstance(c.get("feds", {}), dict)
    assert isinstance(c.get("kids_revoked", []), list)
    assert c["exp"] - c["iat"] == 900
    if "traffic" in c:
        assert c["traffic"] in ("open", "own", "closed"), c["traffic"]


@pytest.mark.req("MR-REV-3", "MR-REV-4")
def test_deleting_an_instance_revokes_it_within_5_s(cells, join_key, pair, jwks):
    a, _b = pair
    victim = cells(join_key)
    old_token = victim.fresh_token()
    _h, before = own_list(a, jwks)
    t0 = int(time.time())
    r = victim.delete()
    assert r is not None and r.status == 204, r

    def entry():
        _h2, c = own_list(a, jwks)
        hit = [e for e in c["entries"] if e["kind"] == "instance" and e["id"] == victim.instance_id]
        return (c, hit[0]) if hit else None

    got = wait_until(entry, timeout=5.5, step=0.5)
    assert got, "no `instance` entry within 5 s of the deletion (§4.7)"
    after, e = got
    assert e["at"] >= t0, (e, t0)
    assert after["seq"] > before["seq"], (before["seq"], after["seq"])
    # §6.2: its token reaches no member-token route; a new mint is refused
    r = victim.mt("GET", "/peers", token=old_token)
    assert (r.status, r.code) == (403, "member_revoked"), r
    m = victim.mint()
    assert (m.status, m.code) == (403, "instance_revoked"), m


@pytest.mark.req("MR-REV-5")
def test_a_list_long_poll_returns_by_wait(pair, jwks):
    a, _b = pair
    _h, c = own_list(a, jwks)
    t0 = time.time()
    r = a.revocations(f"since={c['seq']}&wait=2")
    assert r.status == 200, r
    assert time.time() - t0 < 12


@pytest.mark.req("MR-REV-6")
def test_link_tokens(pair, observe):
    a, _b = pair
    r = a.mt("GET", "/link-tokens")
    assert r.status == 200, r
    lt = r.json()["link_tokens"]
    assert isinstance(lt, list), r
    observe("federation_link_tokens", len(lt))
    for t in lt:
        assert {"fed_id", "peer_mesh_id", "epoch", "token", "exp"} <= set(t), t
        header, claims, _ = crypto.jws_parts(t["token"])
        assert header.get("typ") == "a4sx-mesh-link+jwt" and header.get("alg") == "RS256"
        assert isinstance(claims["aud"], list) and sorted(claims["aud"]) == claims["aud"] and len(claims["aud"]) == 2
