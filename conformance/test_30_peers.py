# SPDX-License-Identifier: Apache-2.0
"""Peer records: §2.6, §5.7, §8.1, §8.3; the held count (§32) and a cell's signed keys (§34.5), both advertised by
`accepts` (§32.2)."""
from __future__ import annotations

import json
import time

import pytest

from conformance._lib import client as C

#: §2.6 (with v0.4 `own`, v0.2 `lan_share`-derived fields, v0.11 `kind`, §34.1 / §35.3 additions, and `person`,
#: `pq_tls` (§36.1) and `keys_ref` (§34.15.5)): the fields a served record may carry. `keys` is the v0.12 form of a
#: cell's c1 keys in the record (§34.5); a later registry serves `keys_ref` instead, and either passes here. Anything
#: else would be a free-form channel (C-3, C-4).
RECORD_FIELDS = {"mesh_id", "instance_id", "aid", "name", "pop_spki_s256", "role", "own", "person", "presence",
                 "candidates", "relay_for_mesh", "pq_tls", "seq", "expires_at", "kind", "keys", "keys_ref", "lan_share",
                 "relay", "net", "wakeable", "member_id", "chain_seq", "chain_head", "resumed_at"}
COPIED = ("mesh_id", "instance_id", "aid", "name", "pop_spki_s256")


def _iso_ts(s: str) -> float:
    return time.mktime(time.strptime(s[:19], "%Y-%m-%dT%H:%M:%S")) - time.timezone


def _ids(r: C.Response) -> list[str]:
    return [p["instance_id"] for p in r.json()["peers"]]


@pytest.mark.req("MR-PEER-1", "MR-PEER-2")
def test_publish_answers_the_record_with_its_copied_fields(cells, join_key, mesh_id):
    c = cells(join_key)
    r = c.publish()
    assert r.status == 200, r
    d = r.json()
    assert {"record", "expires_at", "unverified", "claimed"} <= set(d), d
    rec = d["record"]
    assert rec["mesh_id"] == mesh_id and rec["instance_id"] == c.instance_id and rec["aid"] == c.key.aid
    assert rec["pop_spki_s256"] == c.key.s256 and rec["name"] == c.name
    assert isinstance(d["unverified"], list) and isinstance(d["claimed"], list)
    ttl = _iso_ts(d["expires_at"]) - time.time()
    assert 540 <= ttl <= 660, ttl                       # default 600 s


@pytest.mark.req("MR-PEER-2")
@pytest.mark.parametrize("ttl, ok", [(59, False), (60, True), (3600, True), (3601, False)])
def test_ttl_bounds(cells, join_key, ttl, ok):
    c = cells(join_key)
    r = c.publish(ttl_s=ttl)
    if ok:
        assert r.status == 200, r
        assert abs(_iso_ts(r.json()["expires_at"]) - time.time() - ttl) <= 60
    else:
        assert (r.status, r.code) == (400, "bad_field"), r


@pytest.mark.req("MR-PEER-3")
def test_a_stale_seq_is_refused(cells, join_key):
    c = cells(join_key)
    assert c.publish(seq=5).status == 200
    for seq in (5, 4):
        r = c.publish(seq=seq)
        assert (r.status, r.code) == (409, "stale_seq"), (seq, r)


@pytest.mark.req("MR-PEER-4")
def test_an_unknown_field_is_refused(cells, join_key):
    c = cells(join_key)
    r = c.publish(note="hello")
    assert (r.status, r.code) == (400, "bad_field"), r


@pytest.mark.req("MR-PEER-5")
def test_another_cell_sees_the_record_and_only_record_fields(pair):
    a, b = pair
    r = b.peers()
    assert r.status == 200, r
    d = r.json()
    assert {"peers", "removed", "cursor"} <= set(d), d
    mine = [p for p in d["peers"] if p["instance_id"] == a.instance_id]
    assert mine, "a published record isn't served to another cell of the same mesh"
    for p in d["peers"]:
        extra = set(p) - RECORD_FIELDS
        assert not extra, f"record fields outside §2.6: {sorted(extra)}"


@pytest.mark.req("MR-PEER-6")
def test_delete_and_the_diff_says_removed(cells, join_key, pair):
    _a, b = pair
    c = cells(join_key)
    assert c.publish().status == 200
    cursor = b.peers().json()["cursor"]
    r = c.mt("DELETE", "/peers/self")
    assert r.status == 204, r
    d = b.peers(f"since={cursor}").json()
    assert c.instance_id not in [p["instance_id"] for p in d["peers"]]
    if not d.get("full"):
        assert {"mesh_id": c.mesh_id, "instance_id": c.instance_id} in d["removed"], d


@pytest.mark.req("MR-PEER-7")
@pytest.mark.parametrize("query", ["wait=26", "wait=-1", "wait=x", "federated=2"])
def test_bad_peer_queries(pair, query):
    a, _b = pair
    r = a.peers(query)
    assert (r.status, r.code) == (400, "bad_query"), (query, r)


@pytest.mark.req("MR-PEER-8")
def test_a_long_poll_with_nothing_new_returns_after_wait(pair):
    a, _b = pair
    cursor = a.peers().json()["cursor"]
    t0 = time.time()
    r = a.peers(f"since={cursor}&wait=2")
    took = time.time() - t0
    assert r.status == 200, r
    assert took < 12, took
    d = r.json()
    if took >= 1.5:
        assert d["peers"] == [] and d["removed"] == [], d


@pytest.mark.req("MR-PEER-9")
def test_candidate_kind_and_count(cells, join_key):
    c = cells(join_key)
    r = c.publish(candidates=[{"kind": "carrier-pigeon"}])
    assert (r.status, r.code) == (400, "bad_endpoint"), r
    many = [{"kind": "island", "aid": c.key.aid}] * 17
    r = c.publish(candidates=many)
    assert (r.status, r.code) == (400, "too_many_candidates"), r


# --- §32 the held count ------------------------------------------------------------------------------------------------
def _held_accepted(c: C.Cell, observe) -> bool:
    r = c.publish()
    assert r.status == 200, r
    acc = r.json().get("accepts")
    on = isinstance(acc, list) and "held" in acc
    observe("held_count", "on" if on else "off")
    return on


@pytest.mark.req("MR-HELD-1")
def test_held_is_advertised_or_unknown(cells, join_key, observe):
    c = cells(join_key)
    if _held_accepted(c, observe):
        r = c.publish(held={"n": 1, "oldest_ts": (int(time.time()) // 60) * 60})
        assert r.status == 200 and "held" in r.json()["accepts"], r
    else:
        r = c.publish(held={"n": 1, "oldest_ts": (int(time.time()) // 60) * 60})
        assert (r.status, r.code) == (400, "bad_field"), r
        assert r.details.get("field") == "held", r


@pytest.mark.req("MR-HELD-2", "MR-HELD-4")
def test_a_valid_count_is_taken_and_never_served(cells, join_key, pair, observe):
    _a, b = pair
    c = cells(join_key)
    if not _held_accepted(c, observe):
        pytest.skip("the target doesn't take `held` (no accepts: [\"held\"]; §32.2)")
    minute = (int(time.time()) // 60) * 60
    for held in ({"n": 3, "oldest_ts": minute}, {"n": 0, "oldest_ts": 0}, {"n": 99, "oldest_ts": minute - 3600}):
        r = c.publish(held=held)
        assert r.status == 200, (held, r)
        assert "held" not in r.json()["record"], "the publisher's own echo carries the count (§32.3)"
        assert "held" not in json.dumps(r.json()["record"])
    for view in (b.peers(), c.peers()):
        assert view.status == 200
        for p in view.json()["peers"]:
            assert "held" not in p, f"a peer view carries the held count (§32.3): {p}"


@pytest.mark.req("MR-HELD-3")
@pytest.mark.parametrize("held, fields", [
    ({"n": 1}, {"held", "held.oldest_ts"}),
    ({"n": 1, "oldest_ts": 0, "x": 1}, {"held"}),
    ({"n": -1, "oldest_ts": 0}, {"held.n"}),
    ({"n": 100, "oldest_ts": 0}, {"held.n"}),
    ({"n": 1.0, "oldest_ts": 0}, {"held.n"}),
    ({"n": True, "oldest_ts": 0}, {"held.n"}),
    ({"n": 1, "oldest_ts": 61}, {"held.oldest_ts"}),
    ({"n": 1, "oldest_ts": "now"}, {"held.oldest_ts"}),
    ("3", {"held"}),
])
def test_a_malformed_count_is_bad_field_and_not_echoed(cells, join_key, observe, held, fields):
    c = cells(join_key)
    if not _held_accepted(c, observe):
        pytest.skip("the target doesn't take `held` (§32.2)")
    r = c.publish(held=held, retry_429=True)
    assert (r.status, r.code) == (400, "bad_field"), (held, r)
    assert r.details.get("field") in fields, (held, r.details)
    assert json.dumps(held) not in r.body.decode(errors="replace"), "the rejected value is echoed (§32.1)"


@pytest.mark.req("MR-HELD-3")
def test_a_count_too_far_in_the_future_is_refused(cells, join_key, observe):
    c = cells(join_key)
    if not _held_accepted(c, observe):
        pytest.skip("the target doesn't take `held` (§32.2)")
    far = (int(time.time()) // 60) * 60 + 3600
    r = c.publish(held={"n": 1, "oldest_ts": far})
    assert (r.status, r.code) == (400, "bad_field"), r
    assert r.details.get("field") in ("held", "held.oldest_ts"), r.details


# --- §34.5 a cell's signed keys ------------------------------------------------------------------------------------------
@pytest.mark.req("MR-KEYS-1")
def test_keys_only_after_accepts_lists_them(cells, join_key, observe):
    c = cells(join_key)
    r = c.publish()
    assert r.status == 200, r
    acc = r.json().get("accepts") or []
    observe("cell_keys", "on" if "keys" in acc else "off")
    if "keys" in acc:
        pytest.skip("the target advertises `keys`; MR-KEYS-2 covers it")
    keys = {"pop_spki": c.key.spki, "seal_pk": "A" * 43, "kseq": 1, "ksig": "A" * 86}
    r = c.publish(keys=keys)
    assert (r.status, r.code) == (400, "bad_field"), r


@pytest.mark.req("MR-KEYS-2")
def test_signed_keys_are_checked_and_served_unchanged(cells, join_key, pair, mesh_id):
    from cryptography.hazmat.primitives.asymmetric import x25519

    from conformance._lib import hc
    c = cells(join_key)
    r = c.publish()
    if "keys" not in (r.json().get("accepts") or []):
        pytest.skip("the target doesn't advertise `keys` (§34.5, behind the human cell, §15)")
    seal_pk = hc.x_pk_raw(x25519.X25519PrivateKey.generate())
    ksig = c.key.sk.sign(hc.cell_keys_input(mesh_id, c.instance_id, 1, c.key.raw, seal_pk))
    keys = {"pop_spki": c.key.spki, "seal_pk": hc.b64u(seal_pk), "kseq": 1, "ksig": hc.b64u(ksig)}
    bad = dict(keys, ksig=hc.b64u(bytes(64)))
    r = c.publish(keys=bad)
    assert (r.status, r.code, r.details.get("field")) == (400, "bad_field", "keys"), r
    r = c.publish(keys=keys)
    assert r.status == 200, r
    _a, b = pair
    served = [p for p in b.peers().json()["peers"] if p["instance_id"] == c.instance_id]
    assert served, "the record with keys isn't served to another cell"
    if "keys_ref" in served[0]:
        # §34.15.5: the record carries only a reference {hash, kseq}; the keys document (its own route, MR-KEYS-3)
        # is what the hash covers
        ref = served[0]["keys_ref"]
        assert isinstance(ref, dict) and set(ref) == {"hash", "kseq"} and isinstance(ref["hash"], str), served[0]
        assert ref["kseq"] == keys["kseq"], served[0]
        assert "keys" not in served[0], served[0]
    else:
        assert served[0].get("keys") == keys, served[0]       # the v0.12 form of §34.5


@pytest.mark.req("MR-KEYS-3")
def test_the_keys_document_route(cells, join_key, pair, mesh_id, observe):
    """§34.15.5: a cell publishes its keys document with `PUT …/cells/self/keys`; the registry checks every entry,
    answers the reference and puts it on the record. A c1-only document (its one entry signed by the instance key,
    §34.5) is enough to see the route; the pq1 / pqk1 entries are checked against the vectors, not here."""
    from cryptography.hazmat.primitives.asymmetric import x25519

    from conformance._lib import hc
    from conformance._lib.util import unknown_path_like
    c = cells(join_key)
    assert c.publish().status == 200
    if unknown_path_like(c.api, "PUT", f"/meshes/{mesh_id}/cells/self/keys", C.bearer(c.fresh_token()), {"keys": {}}):
        observe("keys_route", "off")
        pytest.skip("the keys document route answers like an unknown path (the human cell is off, §15)")
    observe("keys_route", "on")
    seal_pk = hc.x_pk_raw(x25519.X25519PrivateKey.generate())
    ksig = c.key.sk.sign(hc.cell_keys_input(mesh_id, c.instance_id, 1, c.key.raw, seal_pk))
    entry = {"suite": "a4sx-hc-c1", "seal_pk": hc.b64u(seal_pk), "kseq": 1, "ksig": hc.b64u(ksig)}
    keys = {"pop_spki": c.key.spki, "kseq": 1, "suites": [entry]}
    r = c.mt("PUT", "/cells/self/keys", {"keys": {**keys, "suites": [{**entry, "ksig": hc.b64u(bytes(64))}]}})
    assert (r.status, r.code, r.details.get("field")) == (400, "bad_field", "keys"), r
    r = c.mt("PUT", "/cells/self/keys", {"keys": keys})
    assert r.status == 200, r
    ref = {"hash": hc.b64u(hc.sha(hc.jcs(keys))), "kseq": 1}
    assert r.json() == {"keys_ref": ref}, r
    _a, b = pair
    served = [p for p in b.peers().json()["peers"] if p["instance_id"] == c.instance_id]
    assert served and served[0].get("keys_ref") == ref and "keys" not in served[0], served
