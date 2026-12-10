# SPDX-License-Identifier: Apache-2.0
"""Spec mesh-registry v0.12.12 §42.1: a cell's condition on `PUT /meshes/{mesh_id}/peers/self`. A small validator
that follows §42.1 exactly checks every vector of `vectors/cell-condition.json`: the valid shapes are accepted and
each refused one answers `400 bad_field` with the `details.field` the vector names."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

VEC = Path(__file__).parent / "cell-condition.json"
RAW = VEC.read_text()
V = json.loads(RAW)
NOW = V["server_now"]
CREATED = V["cell_created_at"]

# §42.1: the codes, and the further keys each one takes
FURTHER = {
    "running": {"since"},
    "waiting_signin": {"since"},
    "signin_expired": {"since"},
    "usage_limit": {"since", "reset_at"},
    "harness_bad": {"since"},
    "mesh_tools_down": {"since"},
    "failing": {"since"},
    "restarted": {"since", "reason"},
}
REASONS = ("asked", "process_ended", "computer_restarted")
TAKEN = {"code"} | set().union(*FURTHER.values())


def _int(v) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def check(cond):
    """None when the condition is accepted, else the details.field of the `400 bad_field`."""
    if not isinstance(cond, dict):
        return "condition"
    if set(cond) - TAKEN:
        return "condition"
    code = cond.get("code")
    if not isinstance(code, str) or code not in FURTHER:
        return "condition.code"
    for k in sorted(set(cond) - {"code"}):
        if k not in FURTHER[code]:
            return f"condition.{k}"
    if "since" in cond:
        t = cond["since"]
        if not (_int(t) and t % 60 == 0 and CREATED - CREATED % 60 <= t <= NOW + 120):
            return "condition.since"
    if "reset_at" in cond:
        t = cond["reset_at"]
        if not (_int(t) and t % 60 == 0 and NOW - 600 <= t <= NOW + 8 * 86400):
            return "condition.reset_at"
    if code == "restarted":
        if cond.get("reason") not in REASONS or not isinstance(cond.get("reason"), str):
            return "condition.reason"
    return None


def test_the_file_is_ascii_and_names_this_version():
    assert RAW.isascii()
    assert V["v"] == 1 and V["spec"] == "v0.12.12"
    assert V["route"] == "PUT /meshes/{mesh_id}/peers/self"


def test_every_id_once():
    ids = [r["id"] for r in V["vectors"]]
    assert len(ids) == len(set(ids))


def test_every_code_has_a_valid_case_and_every_reason_too():
    ok = [r["condition"] for r in V["vectors"] if r["expect"]["status"] == 200]
    assert {c["code"] for c in ok} == set(FURTHER)
    assert {c["reason"] for c in ok if c["code"] == "restarted"} == set(REASONS)


@pytest.mark.parametrize("row", V["vectors"], ids=[r["id"] for r in V["vectors"]])
def test_vector(row):
    got = check(row["condition"])
    exp = row["expect"]
    if exp["status"] == 200:
        assert got is None, (row["id"], got)
    else:
        assert exp["status"] == 400 and exp["code"] == "bad_field"
        assert got == exp["field"], (row["id"], got, exp["field"])


def test_every_time_bound_has_a_vector():
    """§42.1: whole minutes, `since` at most 120 s ahead and not older than the cell, `reset_at` at most 8 days ahead."""
    ids = {r["id"] for r in V["vectors"]}
    assert {"CC-13", "CC-14", "CC-15", "CC-16"} <= ids                       # the bounds themselves, accepted
    assert {"CC-N13", "CC-N14", "CC-N26", "CC-N19", "CC-N20", "CC-N21"} <= ids  # one step past each, refused


def test_no_free_text_is_accepted():
    """§42.1: codes and times only; any extra key, whatever its name, is refused."""
    for k in ("text", "message", "error", "detail", "n", "count", "sender", "name"):
        assert check({"code": "failing", k: "x"}) == "condition", k


def test_the_since_bound_both_sides():
    rows = {r["id"]: r for r in V["vectors"]}
    assert rows["CC-13"]["condition"]["since"] == NOW + 120 and check(rows["CC-13"]["condition"]) is None
    assert rows["CC-N14"]["condition"]["since"] == NOW + 180 and check(rows["CC-N14"]["condition"]) == "condition.since"


def test_the_client_rule_is_stated():
    """§42.3: the repeat without `condition` after its 400 is a client rule, stated as a conformance case."""
    (c,) = V["conformance"]
    assert c["id"] == "CC-C1" and c["rule"] == "\u00a742.3"
    assert "without `condition`" in c["what"] and "until its proxy restarts" in c["what"]
