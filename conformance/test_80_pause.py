# SPDX-License-Identifier: Apache-2.0
"""Pausing a cell (§35): who may pause and resume, and what the registry refuses while a cell is paused. Every test
is skipped while the target says the pause is off (the route answers like an unknown path, §35.5), except MR-PAUSE-1,
which checks exactly that. The tests need person A's account session (`A4SX_CONF_SESSION`)."""
from __future__ import annotations

import re
import secrets

import pytest

from conformance._lib import client as C
from conformance._lib.util import own_list, unknown_path_like, wait_until

RFC3339_Z = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?Z$")


def _path(iid: str) -> str:
    return f"/me/mesh/cells/{iid}/pause"


def pause(api: C.Api, cred: str, iid: str, value=True) -> C.Response:
    return api.request("PUT", _path(iid), headers=C.bearer(cred), json_body={"paused": value})


def _pause_on(api, session_a, observe) -> bool:
    iid = "ins_" + secrets.token_hex(16)
    on = not unknown_path_like(api, "PUT", _path(iid), C.bearer(session_a), {"paused": True})
    observe("pause", "on" if on else "off")
    return on


@pytest.fixture
def pause_on(api, session_a, observe):
    if not _pause_on(api, session_a, observe):
        pytest.skip("the pause is off on the target (the route answers like an unknown path, §35.5)")


@pytest.mark.req("MR-PAUSE-1")
def test_off_means_unknown_path(api, session_a, observe):
    if _pause_on(api, session_a, observe):
        pytest.skip("the pause is on; the other MR-PAUSE requirements cover it")
    for method in ("PUT", "GET", "POST", "DELETE"):
        assert unknown_path_like(api, method, _path("ins_" + secrets.token_hex(16)), C.bearer(session_a),
                                 {"paused": True}), method


@pytest.mark.req("MR-PAUSE-2")
@pytest.mark.parametrize("body", [{}, {"paused": "yes"}, {"paused": 1}, {"paused": None}, {"paused": True, "x": 1},
                                  {"pause": True}])
def test_the_body_is_exactly_paused_bool(api, cells, join_key, session_a, pause_on, body):
    c = cells(join_key)
    r = api.request("PUT", _path(c.instance_id), headers=C.bearer(session_a), json_body=body)
    assert (r.status, r.code) == (400, "bad_field"), (body, r)


@pytest.mark.req("MR-PAUSE-3")
def test_an_instance_the_caller_cannot_see_is_instance_not_found(api, session_a, pause_on):
    r = pause(api, session_a, "ins_" + secrets.token_hex(16))
    assert (r.status, r.code) == (404, "instance_not_found"), r


@pytest.mark.req("MR-PAUSE-5")
def test_a_key_that_is_not_the_cells_own_cell_key_is_scope_denied(api, cells, join_key, session_a, pause_on):
    c = cells(join_key)
    for value in (True, False):
        r = pause(api, join_key, c.instance_id, value)
        assert (r.status, r.code) == (403, "scope_denied"), (value, r)


@pytest.mark.req("MR-PAUSE-9")
def test_another_member_is_not_cell_owner(api, cells, join_key, session_b, pause_on):
    c = cells(join_key)
    r = pause(api, session_b, c.instance_id)
    assert (r.status, r.code) == (403, "not_cell_owner"), r


@pytest.mark.req("MR-PAUSE-4", "MR-PAUSE-6", "MR-PAUSE-7", "MR-PAUSE-8")
def test_pause_refuse_and_resume(api, cells, join_key, session_a, pair, jwks, pause_on):
    _a, watcher = pair
    c = cells(join_key)
    assert c.publish().status == 200
    old_token = c.fresh_token()
    assert c.instance_id in [p["instance_id"] for p in watcher.peers().json()["peers"]]
    # resuming a cell that isn't paused changes nothing (§35.2)
    r = pause(api, session_a, c.instance_id, False)
    assert r.status == 200 and r.json() == {"instance_id": c.instance_id, "paused": None}, r
    # MR-PAUSE-4
    r = pause(api, session_a, c.instance_id)
    assert r.status == 200, r
    first = r.json()
    assert first["instance_id"] == c.instance_id and first["paused"]["by"] == "person", first
    assert RFC3339_Z.match(first["paused"]["at"]), first
    again = pause(api, session_a, c.instance_id)
    assert again.status == 200 and again.json() == first, "pausing a paused cell keeps the first pause"
    # MR-PAUSE-6
    m = c.mint()
    assert (m.status, m.code) == (403, "cell_paused"), m
    for method, suffix in (("GET", "/peers"), ("GET", "/revocations"), ("GET", "/link-tokens")):
        r = c.mt(method, suffix, token=old_token)
        assert (r.status, r.code) == (403, "cell_paused"), (suffix, r)
    r = c.mt("PUT", "/peers/self", {"presence": "online", "candidates": [], "relay_for_mesh": False, "seq": 999},
             token=old_token)
    assert (r.status, r.code) == (403, "cell_paused"), r
    # MR-PAUSE-7
    assert c.instance_id not in [p["instance_id"] for p in watcher.peers().json()["peers"]]

    def entry():
        _h, lst = own_list(watcher, jwks)
        return [e for e in lst["entries"] if e["kind"] == "instance" and e["id"] == c.instance_id]
    assert wait_until(entry, timeout=5.5, step=0.5), "no `instance` entry for the paused cell (§35.3)"
    # MR-PAUSE-8
    r = pause(api, session_a, c.instance_id, False)
    if r.status == 200:
        assert r.json() == {"instance_id": c.instance_id, "paused": None}, r
        m = c.mint()
        assert m.status == 200, m
        c.token = m.json()["member_token"]
        assert c.publish().status == 200
    else:
        assert (r.status, r.code) == (409, "needs_signin"), r
        assert isinstance(r.details.get("confirm_url"), str) and r.details["confirm_url"], r.details


@pytest.mark.req("MR-PAUSE-10")
def test_a_wake_aimed_at_a_paused_cell_is_peer_not_found(api, cells, join_key, session_a, pair, pause_on, observe):
    _a, sender = pair
    c = cells(join_key)
    assert c.publish().status == 200
    probe = sender.mt("POST", f"/peers/{'ins_' + secrets.token_hex(16)}/wake")
    fake = sender.mt("POST", f"/peers/{'ins_' + secrets.token_hex(16)}/wake-zz-conformance-unknown")
    if (probe.status, probe.code) == (fake.status, fake.code):
        pytest.skip("wake hooks are off on the target")
    assert pause(api, session_a, c.instance_id).status == 200
    r = sender.mt("POST", f"/peers/{c.instance_id}/wake")
    assert (r.status, r.code) == (404, "peer_not_found"), r
