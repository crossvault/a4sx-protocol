# SPDX-License-Identifier: Apache-2.0
"""Holds and the human cell (§34). A hold is the proxy's (§34.8); a registry only stores and serves the human cell's
chain and relays its frames (§34.2, §34.7). This module checks what a registry answers for the human cell's routes;
the decision rules a proxy applies to release a hold are checked offline against the vectors (`test_90_vectors.py`,
MR-HOLD-2), and the proxy-side hold rules are listed as gaps (`test_99_gaps.py`)."""
from __future__ import annotations

import secrets

import pytest

from conformance._lib import client as C
from conformance._lib.util import unknown_path_like


def _human_on(api: C.Api, cell: C.Cell, observe) -> bool:
    """§15: while the human cell is off, its routes answer like unknown paths."""
    iid = "ins_" + secrets.token_hex(16)
    real = cell.mt("GET", f"/human/{iid}/chain")
    fake = cell.mt("GET", f"/human/{iid}/chain-zz-conformance-unknown")
    on = (real.status, real.code) != (fake.status, fake.code)
    observe("human_cell", "on" if on else "off")
    return on


@pytest.mark.req("MR-HOLD-3")
def test_human_cell_routes_are_unknown_while_off_and_reveal_nothing_while_on(api, pair, mesh_id, join_key, observe):
    a, _b = pair
    if not _human_on(api, a, observe):
        assert unknown_path_like(api, "POST", f"/meshes/{mesh_id}/human", C.bearer(join_key), {"root": {}})
        return
    # on: a chain the caller can't message is the unknown-peer answer, never "exists but forbidden" (§34.2)
    for iid in ("ins_" + secrets.token_hex(16), a.instance_id):
        r = a.mt("GET", f"/human/{iid}/chain")
        assert (r.status, r.code) == (404, "peer_not_found"), (iid, r)
