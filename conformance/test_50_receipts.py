# SPDX-License-Identifier: Apache-2.0
"""Delivery receipts (§28). What a registry answers: the signed delivery claim of the own mesh's list (§28.8) and the
delivery setting's refusals. The receipts themselves (`rcpt`, §28.1–§28.6) are proxy to proxy; their requirements are
listed as gaps until a proxy-under-test harness exists (`test_99_gaps.py`).

The invariant the receipts exist for, which a proxy harness must check: a message a cell sent ends either in the
receiver's harness or in a notice to the sender naming it, never "sent" and then nothing.
"""
from __future__ import annotations

import pytest

from conformance._lib import client as C
from conformance._lib.util import own_list


@pytest.mark.req("MR-RCPT-1")
def test_the_own_list_carries_a_well_formed_delivery_claim(pair, jwks, observe):
    a, _b = pair
    _h, c = own_list(a, jwks)
    if "delivery" not in c:
        observe("delivery_claim", "absent")
        pytest.skip("the list has no delivery claim (an older registry: proxies use the default, §28.8)")
    observe("delivery_claim", "present")
    d = c["delivery"]
    assert d.get("v") == 1, d
    assert isinstance(d.get("ttl_s"), int) and 30 <= d["ttl_s"] <= 86400, d
    assert d.get("offline") in ("drop", "queue"), d
    assert isinstance(c.get("mesh_name"), str) and c["mesh_name"], "the own list names its mesh next to delivery"


@pytest.mark.req("MR-RCPT-2")
def test_the_delivery_setting_refuses_out_of_range_limits(api, mesh_id, session_a):
    card = api.get(f"/meshes/{mesh_id}", headers=C.bearer(session_a))
    assert card.status == 200, card
    if card.json().get("role") not in ("owner", "admin"):
        pytest.skip("person A isn't an admin of the test mesh; the delivery setting is admin-only (§28.8)")
    cur = card.json().get("delivery")
    if not isinstance(cur, dict) or "ttl_s" not in cur:
        pytest.skip("the card carries no delivery setting (§28.8 not served)")
    path = f"/meshes/{mesh_id}/delivery"
    for bad in (29, 86401, 60.5, "900"):
        r = api.request("PUT", path, headers=C.bearer(session_a), json_body={"ttl_s": bad})
        assert (r.status, r.code) == (400, "bad_delivery_ttl"), (bad, r)
        assert {"field", "min", "max"} <= set(r.details), r.details
        assert (r.details["min"], r.details["max"]) == (30, 86400)
    same = api.request("PUT", path, headers=C.bearer(session_a), json_body={"ttl_s": cur["ttl_s"]})
    assert same.status == 200, same
    assert same.json()["delivery"]["ttl_s"] == cur["ttl_s"] and isinstance(same.json().get("rev"), int)
