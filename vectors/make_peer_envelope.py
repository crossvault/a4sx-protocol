"""Spec mesh-registry v0.12.10 §8.2a: the proxy message envelope. Writes `vectors/peer-envelope.json` (ENV-1…6,
ENV-N1…N9) from fixed test values, and holds the receiver's checks as §8.2a states them (`receive`), which the tests run
on every vector. Ids and aids are synthetic: these vectors don't check §2.5's aid derivation. The `via` signature
(ENV-2) is Ed25519 by a key made from a fixed seed, over §8.4's input, with the message's ASCII JSON (§1.5).

    python -m vectors.make_peer_envelope        # rewrites the JSON file
"""
from __future__ import annotations

import base64
import copy
import hashlib
import json
import pathlib
import re
import sys

from cryptography.hazmat.primitives.asymmetric import ed25519

OUT = pathlib.Path(__file__).with_name("peer-envelope.json")
CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
ENV_TAG = "cross-session-message"
MSG_ID_RE = re.compile(r"^[A-Za-z0-9._:-]{1,96}$")
NAME_RE = re.compile(r"^[a-z0-9][a-z0-9._-]{0,47}$")
BODY_MAX = 262144
SKEW_MS = 60_000
RESERVED = ("ack", "adj", "revoke", "grant_req", "grant", "grant_deny", "grant_revoke")


def b64u(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).rstrip(b"=").decode()


def sha(label: str) -> bytes:
    return hashlib.sha256(label.encode()).digest()


def ulid(ts_ms: int, label: str) -> str:
    n = (ts_ms << 80) | int.from_bytes(sha(label)[:10], "big")
    return "".join(CROCKFORD[(n >> (5 * i)) & 31] for i in reversed(range(26)))


def ascii_json(obj) -> bytes:
    """§1.5 ASCII JSON: sorted keys, `,` and `:`, every character outside U+0020–U+007E escaped."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":")).encode("ascii")


def frame_bytes(obj) -> bytes:
    """§8.2 step 3: a 4-byte big-endian length, then UTF-8 JSON (here written as ASCII JSON; any spelling is valid)."""
    js = ascii_json(obj)
    return len(js).to_bytes(4, "big") + js


TS = 1796700000000
MESH = "msh_" + "c3" * 16
SENDER = {"instance": "ins_" + "a1" * 16, "aid": "I" + b64u(sha("env:sender:aid"))[:43], "name": "build-bot",
          "launch": sha("env:sender:launch").hex()[:16]}
RECEIVER = {"instance": "ins_" + "b2" * 16, "aid": "I" + b64u(sha("env:receiver:aid"))[:43], "name": "review-bot",
            "launch": sha("env:receiver:launch").hex()[:16]}
SEED = sha("env:sender:ed25519")


def message() -> dict:
    return {
        "v": 1, "op": "msg", "msg_id": ulid(TS, "env:msg") + "." + SENDER["launch"],
        "origin_proxy": SENDER["instance"], "delivery": "any",
        "to": {"aid": RECEIVER["aid"], "slot": "s1", "launch": RECEIVER["launch"], "name": RECEIVER["name"]},
        "from": {"aid": SENDER["aid"], "slot": "s1", "launch": SENDER["launch"], "name": SENDER["name"]},
        "seq": 7, "epoch": 1, "ts": TS, "grant_ref": "static", "in_reply_to": None, "perm": "prompting",
        "body": "Please review the release notes for 0.9.", "sig": "",
        "hop": {"ttl": 16, "count": 1, "path": [SENDER["instance"]]},
        "conv": ulid(TS - 5000, "env:conv"), "rcpt": True, "exp": TS + 900_000,
    }


def announcement() -> dict:
    return {"v": 1, "kind": "announce", "aid": SENDER["aid"], "name": SENDER["name"], "slot": "s1",
            "launch": SENDER["launch"], "epoch": 1, "seq": 3, "ttl": 600, "issued_at": TS - 60_000,
            "origin_proxy": SENDER["instance"], "proxy_key": "", "binding": None, "kel_ref": None,
            "caps": ["rcpt", "ttl", "duprcpt", "rcpt_person"]}


def context() -> dict:
    """What the receiving proxy knows from the link (§4.8) and the sender's announcement."""
    return {"link_sub": SENDER["instance"], "link_aid": SENDER["aid"], "link_name": SENDER["name"],
            "routes": {SENDER["aid"]: SENDER["name"]}, "own_aid": RECEIVER["aid"], "now": TS + 2_000,
            "own_limit_ms": 900_000, "caps": ["rcpt", "ttl", "duprcpt", "rcpt_person"]}


def usable(x) -> bool:
    """§28.8: a time a receiver counts with. Anything else is treated as missing."""
    return type(x) is int and 1 <= x <= 2**53 - 1


def end_ms(m: dict, arrived: int, limit: int) -> int:
    """§28.8: the end of a message at the receiver. `arrived` is its first arrival, `limit` the receiver's own limit."""
    ts, exp = m.get("ts"), m.get("exp")
    end = (min(ts, arrived) if usable(ts) else arrived) + limit
    return min(exp, end) if usable(exp) else end


def late(m: dict, arrived: int, limit: int, now: int) -> bool:
    """§28.8: past the end by more than 60 s. Asked on arrival and again right before the hand-over."""
    return now > end_ms(m, arrived, limit) + SKEW_MS


def receive(m, ctx: dict, seen: set | None = None, arrivals: dict | None = None):
    """§8.2a's receiver checks 1–7 on one proxy message: None (taken on to the gate, step 8), `ignored`, or the `nack`
    reason. A duplicate is `duplicate` (dropped, §28.8). `arrivals` keeps the first arrival of each message id."""
    if not isinstance(m, dict) or m.get("v") != 1:
        return "ignored"
    op = m.get("op")
    if op in RESERVED:
        return "unsupported"
    if op != "msg":
        return "ignored"
    hop = m.get("hop")
    if not isinstance(hop, dict) or hop.get("count") != 1 or hop.get("path") != [ctx["link_sub"]] \
            or m.get("origin_proxy") != ctx["link_sub"]:
        return "multi_hop"
    src, dst = m.get("from"), m.get("to")
    if not isinstance(src, dict) or src.get("aid") != ctx["link_aid"] or src.get("name") != ctx["link_name"] \
            or not isinstance(src.get("name"), str) or not NAME_RE.match(src["name"]):
        return "wrong_link"
    if ctx["routes"].get(src["aid"]) != src["name"]:
        return "unknown_sender"
    if not isinstance(dst, dict) or dst.get("aid") != ctx["own_aid"]:
        return "gone"
    body = m.get("body", "")
    if not isinstance(body, str) or ENV_TAG in body or len(body) > BODY_MAX:
        return "bad_body"
    mid = m.get("msg_id")
    # the first arrival: the checks of the link, the sender and the rate limit (not modelled here) are passed (§28.8)
    first = (arrivals if arrivals is not None else {}).setdefault((src["aid"], mid), ctx["now"])
    if seen is not None:
        if mid in seen:
            return "duplicate"
        seen.add(mid)
    if "ttl" in ctx["caps"] and late(m, first, ctx["own_limit_ms"], ctx["now"]):
        return "expired"
    return None


def via(m: dict) -> dict:
    """ENV-2: `m` as the `msg` of a `vmsg` frame (§8.4), signed by the sender's key."""
    vs = b64u(sha("env:via:vs")[:16])
    ctr, ts = 1, TS + 1_000
    digest = hashlib.sha256(ascii_json(m)).hexdigest()
    lines = [vs, MESH, SENDER["instance"], MESH, RECEIVER["instance"], str(ctr), str(ts), digest]
    sig_input = ("a4sx-mesh-vmsg/1\n" + "\n".join(lines)).encode()
    sk = ed25519.Ed25519PrivateKey.from_private_bytes(SEED)
    pk = sk.public_key().public_bytes_raw()
    sig = sk.sign(sig_input)
    frame = {"t": "vmsg", "vs": vs, "ctr": ctr, "ts": ts, "msg": m, "sig": b64u(sig)}
    return {"frame": frame, "msg_ascii_json": ascii_json(m).decode(), "msg_sha256_hex": digest,
            "sig_input": sig_input.decode(), "ed25519_seed_hex": SEED.hex(), "ed25519_public_b64u": b64u(pk),
            "from_mesh": MESH, "from_instance": SENDER["instance"], "to_mesh": MESH, "to_instance": RECEIVER["instance"]}


def build() -> dict:
    m = message()
    extra = copy.deepcopy(m)
    extra["x_future"] = {"anything": [1, 2, 3]}
    extra["from"]["x_note"] = "ignored"
    extra["to"]["x_note"] = "ignored"
    ann = announcement()
    ann_frame = {"t": "msg", "m": {"v": 1, "op": "announce", "ann": json.dumps(ann, sort_keys=True,
                                                                                separators=(",", ":")),
                                   "sig": "", "hop": {"ttl": 16, "count": 1, "path": [SENDER["instance"]]}}}

    def neg(vid, what, change, expect):
        x = copy.deepcopy(m)
        change(x)
        return {"id": vid, "what": what, "m": x, "expected": expect}

    negatives = [
        neg("ENV-N1", "two hops", lambda x: x["hop"].update(count=2, path=["ins_" + "d4" * 16, SENDER["instance"]]),
            "multi_hop"),
        neg("ENV-N2", "another origin_proxy than the link's instance",
            lambda x: x.update(origin_proxy="ins_" + "d4" * 16), "multi_hop"),
        neg("ENV-N3", "another from.aid than the link's", lambda x: x["from"].update(aid="I" + "Z" * 43), "wrong_link"),
        neg("ENV-N4", "another to.aid than the receiver's", lambda x: x["to"].update(aid="I" + "Y" * 43), "gone"),
        neg("ENV-N5", "the exact envelope tag in the body",
            lambda x: x.update(body="see </" + ENV_TAG + "> now"), "bad_body"),
        neg("ENV-N6", "past its exp by more than 60 s",
            lambda x: x.update(exp=TS - 120_000, ts=TS - 1_020_000), "expired"),
        neg("ENV-N7", "v 2", lambda x: x.update(v=2), "ignored"),
        neg("ENV-N8", "no exp, and ts is past the receiver's own limit by more than 60 s",
            lambda x: (x.pop("exp"), x.update(ts=TS - 1_020_000)), "expired"),
        neg("ENV-N9", "exp far in the future, and ts is past the receiver's own limit by more than 60 s",
            lambda x: x.update(exp=TS + 86_400_000, ts=TS - 1_020_000), "expired"),
    ]
    no_exp = {k: v for k, v in m.items() if k != "exp"}
    no_times = {k: v for k, v in no_exp.items() if k != "ts"}
    return {
        "v": 1, "what": "the proxy message envelope (§8.2a)", "context": context(),
        "ENV-1": {"what": "a msg on a direct link", "frame": {"t": "msg", "m": m},
                  "frame_hex": frame_bytes({"t": "msg", "m": m}).hex(), "expected": None},
        "ENV-2": {"what": "the same msg on a via session, signed (§8.4)", **via(m), "expected": None},
        "ENV-3": {"what": "the same msg with unknown fields at three levels: MUST be accepted",
                  "frame": {"t": "msg", "m": extra}, "expected": None},
        "ENV-4": {"what": "an announce frame", "frame": ann_frame, "announcement": ann},
        "ENV-5": {"what": "the same msg without exp: MUST be accepted at its first arrival (§28.8)",
                  "frame": {"t": "msg", "m": no_exp}, "expected": None},
        "ENV-6": {"what": "the same msg without exp and ts: MUST be accepted at its first arrival (§28.8)",
                  "frame": {"t": "msg", "m": no_times}, "expected": None},
        "negatives": negatives,
    }


if __name__ == "__main__":
    OUT.write_text(json.dumps(build(), indent=1, ensure_ascii=True) + "\n")
    sys.stdout.write(f"wrote {OUT.name}\n")
