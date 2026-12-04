# SPDX-License-Identifier: Apache-2.0
"""Wake hooks: a sender's proxy asks the registry to wake a sleeping cell (`POST /meshes/{mesh_id}/peers/{instance_id}
/wake`, member token + PoP): wake hooks (§37), behind their own flag (§15). Their requirements are still marked
provisional (their §37 sections are newer than the tests). Every test is skipped while the target says the hook is
off (the route answers like an unknown path, the §15 rule)."""
from __future__ import annotations

import secrets

import pytest


def _wake(cell, target_iid: str, body=None, raw: bytes | None = None):
    return cell.mt("POST", f"/peers/{target_iid}/wake", body, raw=raw)


def _wake_on(cell, observe) -> bool:
    iid = "ins_" + secrets.token_hex(16)
    real = cell.mt("POST", f"/peers/{iid}/wake")
    fake = cell.mt("POST", f"/peers/{iid}/wake-zz-conformance-unknown")
    on = (real.status, real.code) != (fake.status, fake.code)
    observe("wake_hooks", "on" if on else "off")
    return on


@pytest.fixture
def wake_on(pair, observe):
    a, _b = pair
    if not _wake_on(a, observe):
        pytest.skip("wake hooks are off on the target (the route answers like an unknown path)")
    return True


@pytest.mark.req("MR-WAKE-1")
def test_off_means_unknown_path(pair, observe):
    a, _b = pair
    if _wake_on(a, observe):
        pytest.skip("wake hooks are on; MR-WAKE-2…4 cover the route")
    iid = "ins_" + secrets.token_hex(16)
    real, fake = _wake(a, iid), a.mt("POST", f"/peers/{iid}/wake-zz-conformance-unknown")
    assert (real.status, real.code) == (fake.status, fake.code) and real.status == 404


@pytest.mark.req("MR-WAKE-2")
def test_an_unknown_or_own_target_is_peer_not_found(pair, wake_on):
    a, _b = pair
    for iid in ("ins_" + secrets.token_hex(16), a.instance_id):
        r = _wake(a, iid)
        assert (r.status, r.code) == (404, "peer_not_found"), (iid, r)


@pytest.mark.req("MR-WAKE-3")
def test_a_cell_without_a_hook_is_wake_unavailable(pair, wake_on):
    a, b = pair
    r = _wake(b, a.instance_id)
    assert (r.status, r.code) == (409, "wake_unavailable"), r
    assert isinstance(r.details.get("reason"), str), r.details


@pytest.mark.req("MR-WAKE-4")
def test_a_body_is_refused(pair, wake_on):
    a, b = pair
    r = _wake(b, a.instance_id, {"url": "https://example.com/hook"})
    assert (r.status, r.code) == (400, "bad_field"), r
