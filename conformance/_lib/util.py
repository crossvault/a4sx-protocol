# SPDX-License-Identifier: Apache-2.0
"""Helpers the tests share: making test cells, the unknown-path comparison of §15, polling."""
from __future__ import annotations

import time
from typing import Any, Callable

import pytest

from . import client as C
from . import crypto


def ready(cell: C.Cell, *, mint: bool = True) -> C.Cell:
    """Register (and mint for) `cell`; skip with the reason when the test mesh can't host test cells."""
    r = cell.register()
    if r.status == 403 and r.code in ("cell_limit_reached", "key_not_instance_capable", "member_inactive"):
        pytest.skip(f"the test credentials can't register cells: {r.code} (README 'Configure')")
    assert r.status in (200, 201), r
    if mint:
        m = cell.mint()
        if m.status == 403 and m.code == "instance_pending":
            pytest.skip("the test mesh holds new cells for admin approval (§17.11); use one with approval off")
        assert m.status == 200, m
    return cell


class CellFactory:
    def __init__(self, api: C.Api, mesh_id: str):
        self.api, self.mesh_id, self.made = api, mesh_id, []

    def __call__(self, key: str, *, mint: bool = True, register: bool = True) -> C.Cell:
        c = C.Cell(self.api, key, self.mesh_id)
        self.made.append(c)
        return ready(c, mint=mint) if register else c

    def cleanup(self) -> None:
        for c in self.made:
            try:
                c.delete()
            except Exception:  # noqa: BLE001 — cleanup is best effort; the instance's tokens expire anyway
                pass


def unknown_path_like(api: C.Api, method: str, path: str, headers: dict[str, str], body: Any = None) -> bool:
    """Does `method path` answer exactly like a path the target certainly doesn't serve (status and code)? That is
    the §15 rule for a route whose flag is off."""
    real = api.request(method, path, headers=headers, json_body=body)
    fake_path = path.rstrip("/") + "-zz-conformance-unknown"
    fake = api.request(method, fake_path, headers=headers, json_body=body)
    return (real.status, real.code) == (fake.status, fake.code)


def wait_until(fn: Callable[[], Any], timeout: float = 6.0, step: float = 0.25) -> Any:
    end = time.time() + timeout
    while True:
        v = fn()
        if v or time.time() >= end:
            return v
        time.sleep(step)


def own_list(cell: C.Cell, jwks: dict[str, Any], query: str = "") -> tuple[dict, dict]:
    """The caller's own mesh list (§4.7), verified against the JWKS: (header, claims)."""
    r = cell.revocations(query)
    assert r.status == 200, r
    lists = r.json()["lists"]
    assert isinstance(lists, list) and lists, r
    for tok in lists:
        assert crypto.rs256_verify(tok, jwks), "a revocation list doesn't verify against the published JWKS"
    parsed = [crypto.jws_parts(t)[:2] for t in lists]
    own = [p for p in parsed if p[1].get("aud") == cell.mesh_id]
    assert len(own) == 1, [p[1].get("aud") for p in parsed]
    return own[0]
