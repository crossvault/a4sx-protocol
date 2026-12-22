"""Spec mesh-registry v0.12.10 §8.2a: the proxy message envelope vectors (`vectors/peer-envelope.json`)."""
from __future__ import annotations

import base64
import hashlib
import json
from pathlib import Path

import pytest
from cryptography.hazmat.primitives.asymmetric import ed25519

from vectors import make_peer_envelope as env

V = json.loads((Path(__file__).parent / "peer-envelope.json").read_text())
CTX = V["context"]


def unb64u(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def test_the_file_is_the_generators_output():
    assert V == json.loads(json.dumps(env.build(), ensure_ascii=True))


def test_env1_frame_bytes():
    raw = bytes.fromhex(V["ENV-1"]["frame_hex"])
    n = int.from_bytes(raw[:4], "big")
    assert n == len(raw) - 4 <= 256 * 1024
    assert json.loads(raw[4:].decode("utf-8")) == V["ENV-1"]["frame"]


@pytest.mark.parametrize("vid", ["ENV-1", "ENV-3", "ENV-5", "ENV-6"])
def test_accepted(vid):
    assert env.receive(V[vid]["frame"]["m"], CTX, set()) is None


def test_env3_unknown_fields_are_ignored():
    """ENV-3 differs from ENV-1 only by unknown fields, and is accepted the same way."""
    m1, m3 = V["ENV-1"]["frame"]["m"], V["ENV-3"]["frame"]["m"]
    assert set(m3) - set(m1) == {"x_future"} and "x_note" in m3["from"] and "x_note" in m3["to"]
    assert env.receive(m3, CTX) is None


def test_env2_via_signature():
    e = V["ENV-2"]
    m = e["frame"]["msg"]
    assert env.ascii_json(m).decode() == e["msg_ascii_json"] and e["msg_ascii_json"].isascii()
    assert hashlib.sha256(e["msg_ascii_json"].encode()).hexdigest() == e["msg_sha256_hex"]
    lines = [e["frame"]["vs"], e["from_mesh"], e["from_instance"], e["to_mesh"], e["to_instance"],
             str(e["frame"]["ctr"]), str(e["frame"]["ts"]), e["msg_sha256_hex"]]
    assert e["sig_input"] == "a4sx-mesh-vmsg/1\n" + "\n".join(lines)
    pk = ed25519.Ed25519PrivateKey.from_private_bytes(bytes.fromhex(e["ed25519_seed_hex"])).public_key()
    assert base64.urlsafe_b64encode(pk.public_bytes_raw()).rstrip(b"=").decode() == e["ed25519_public_b64u"]
    pk.verify(unb64u(e["frame"]["sig"]), e["sig_input"].encode())     # raises if wrong
    assert m == V["ENV-1"]["frame"]["m"] and env.receive(m, CTX) is None


def test_env4_announcement():
    m = V["ENV-4"]["frame"]["m"]
    ann = json.loads(m["ann"])
    assert m["op"] == ann["kind"] == "announce" and ann == V["ENV-4"]["announcement"]
    assert ann["origin_proxy"] == CTX["link_sub"] and ann["aid"] == CTX["link_aid"] and ann["name"] == CTX["link_name"]
    assert len(ann["caps"]) <= 16 and isinstance(ann["seq"], int)


@pytest.mark.parametrize("neg", V["negatives"], ids=lambda n: n["id"])
def test_every_negative_is_refused_with_its_reason(neg):
    assert env.receive(neg["m"], CTX, set()) == neg["expected"]


def test_a_duplicate_is_dropped_and_reserved_ops_are_unsupported():
    seen: set = set()
    m = V["ENV-1"]["frame"]["m"]
    assert env.receive(m, CTX, seen) is None and env.receive(m, CTX, seen) == "duplicate"
    assert env.receive({"v": 1, "op": "ack", "msg_id": "x"}, CTX) == "unsupported"
    assert env.receive({"v": 1, "op": "something-new"}, CTX) == "ignored"


LIMIT = CTX["own_limit_ms"]


@pytest.mark.parametrize("bad", [None, "1796700000000", True, 1.5, 0, -1, 2**53, [], {}], ids=repr)
def test_an_unusable_time_never_means_no_limit(bad):
    """§28.8 (v0.12.44): without a usable `ts` and `exp` the end is the first arrival plus the receiver's own limit."""
    m = {**V["ENV-1"]["frame"]["m"], "ts": bad, "exp": bad}
    assert env.end_ms(m, CTX["now"], LIMIT) == CTX["now"] + LIMIT
    assert env.receive(m, CTX) is None


def test_a_repeat_gets_no_new_start_and_the_60_s_count():
    m = V["ENV-6"]["frame"]["m"]
    arrivals: dict = {}
    assert env.receive(m, CTX, arrivals=arrivals) is None
    last = CTX["now"] + LIMIT + env.SKEW_MS
    assert env.receive(m, {**CTX, "now": last}, arrivals=arrivals) is None
    assert env.receive(m, {**CTX, "now": last + 1}, arrivals=arrivals) == "expired"
    assert env.receive(m, {**CTX, "now": last + 1}, arrivals={}) is None              # the memory is lost: it counts as new
    old = V["ENV-5"]["frame"]["m"]                                                    # a usable `ts` still counts then
    assert env.receive(old, {**CTX, "now": last + 1}, arrivals={}) == "expired"


def test_a_sender_whose_clock_is_ahead_gains_nothing():
    m = {**V["ENV-1"]["frame"]["m"], "ts": CTX["now"] + 10**9, "exp": CTX["now"] + 2 * 10**9}
    assert env.end_ms(m, CTX["now"], LIMIT) == CTX["now"] + LIMIT


def test_the_first_arrival_starts_once_link_and_sender_are_checked():
    """Refused before that: no time is kept. Refused after it (as expired): the time is kept."""
    m, arrivals = V["ENV-6"]["frame"]["m"], {}
    for bad in V["negatives"][:5]:                                                    # hop, origin, from, to, body
        assert env.receive(bad["m"], CTX, arrivals=arrivals) == bad["expected"] and not arrivals
    old = next(n["m"] for n in V["negatives"] if n["id"] == "ENV-N8")
    assert env.receive(old, CTX, arrivals=arrivals) == "expired"
    assert list(arrivals.values()) == [CTX["now"]]
    assert env.receive(m, {**CTX, "now": CTX["now"] + 5}, arrivals=arrivals) is None and list(arrivals.values()) == [CTX["now"]]


def test_the_end_is_checked_again_before_the_hand_over():
    """In time on arrival; the computer then sleeps, and the same end counts with the same 60 s."""
    m = V["ENV-1"]["frame"]["m"]
    assert env.receive(m, CTX) is None
    end = env.end_ms(m, CTX["now"], LIMIT)
    assert not env.late(m, CTX["now"], LIMIT, end + env.SKEW_MS)
    assert env.late(m, CTX["now"], LIMIT, end + env.SKEW_MS + 1)
