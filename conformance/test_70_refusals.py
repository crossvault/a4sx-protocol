# SPDX-License-Identifier: Apache-2.0
"""Refusals with the exact codes of §6.2: which credential reaches which route. (PoP refusals are in
`test_20_tokens_pop.py`, peer-record refusals in `test_30_peers.py`.)"""
from __future__ import annotations

import pytest

from conformance._lib import client as C
from conformance._lib import crypto


@pytest.mark.req("MR-ERR-1")
@pytest.mark.parametrize("method, suffix", [("GET", "/peers"), ("GET", "/revocations"), ("GET", "/link-tokens"),
                                            ("PUT", "/peers/self"), ("DELETE", "/peers/self")])
def test_no_authorization_is_auth_missing(api, mesh_id, method, suffix):
    r = api.request(method, f"/meshes/{mesh_id}{suffix}", json_body={} if method == "PUT" else None)
    assert (r.status, r.code) == (401, "auth_missing"), r


@pytest.mark.req("MR-ERR-2")
@pytest.mark.parametrize("value", ["Basic dXNlcjpwYXNz", "Bearer", "Token abc"])
@pytest.mark.parametrize("route", ["account", "member_token"])
def test_a_header_that_is_not_bearer_is_auth_invalid(api, mesh_id, route, value):
    """§4, §6.2: an Authorization header that isn't `Bearer <token>` (another scheme, an empty token) answers
    `auth_invalid` on a route that isn't a member-token route, and `member_token_required` on a member-token route."""
    path = f"/meshes/{mesh_id}" + ("/peers" if route == "member_token" else "")
    r = api.get(path, headers={"authorization": value})
    want = "member_token_required" if route == "member_token" else "auth_invalid"
    assert (r.status, r.code) == (401, want), (value, r)


@pytest.mark.req("MR-ERR-3")
def test_an_account_key_on_a_member_token_route_is_member_token_required(api, mesh_id, join_key):
    r = api.get(f"/meshes/{mesh_id}/peers", headers=C.bearer(join_key))
    assert (r.status, r.code) == (401, "member_token_required"), r


@pytest.mark.req("MR-ERR-3")
def test_a_session_on_a_member_token_route_is_member_token_required(api, mesh_id, session_a):
    r = api.get(f"/meshes/{mesh_id}/revocations", headers=C.bearer(session_a))
    assert (r.status, r.code) == (401, "member_token_required"), r


@pytest.mark.req("MR-ERR-4")
def test_a_member_token_with_a_broken_signature_is_member_token_invalid(pair):
    a, _b = pair
    r = a.mt("GET", "/peers", token=crypto.tamper_signature(a.fresh_token()))
    assert (r.status, r.code) == (401, "member_token_invalid"), r


@pytest.mark.req("MR-ERR-5")
def test_a_member_token_on_an_account_route_is_auth_invalid(api, pair, mesh_id):
    a, _b = pair
    r = api.get(f"/meshes/{mesh_id}", headers=C.bearer(a.fresh_token()))
    assert (r.status, r.code) == (401, "auth_invalid"), r
