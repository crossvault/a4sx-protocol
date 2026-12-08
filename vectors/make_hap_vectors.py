"""Build and check the HAP peer-part v1 vectors against the schema in spec mesh-registry v0.12 §41.A.6 / §41.A.7.

Writes vectors/hap-peer-part-v1.json and vectors/hap-peer-part-v1.schema.json, then validates every vector with
the JSON Schema (draft 2020-12) plus the extra rules S1 (byte length, tag characters) and S4 (duplicate members).
Exit code 0 only if every valid vector passes and every negative vector is refused.
"""
from __future__ import annotations

import copy
import json
import os
import re
import sys

import jsonschema

HERE = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(os.path.dirname(HERE), "spec", "mesh-registry-v0.12.md")

RGI = (
    "\U0001f3f4\U000e0067\U000e0062\U000e0065\U000e006e\U000e0067\U000e007f",
    "\U0001f3f4\U000e0067\U000e0062\U000e0073\U000e0063\U000e0074\U000e007f",
    "\U0001f3f4\U000e0067\U000e0062\U000e0077\U000e006c\U000e0073\U000e007f",
)


def load_schema() -> dict:
    text = open(DOC, encoding="utf-8").read()
    sec = text.index("#### 41.A.6")
    start = text.index("```json", sec) + len("```json")
    end = text.index("```", start)
    return json.loads(text[start:end])


def s1_ok(body: str) -> bool:
    if len(body.encode("utf-8")) > 32768:
        return False
    stripped = body
    for seq in RGI:
        stripped = stripped.replace(seq, "")
    return not re.search("[\U000e0000-\U000e007f]", stripped)


def no_dupes(pairs):
    keys = [k for k, _ in pairs]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate member")
    return dict(pairs)


def check(raw: str, validator) -> tuple[bool, str]:
    try:
        obj = json.loads(raw, object_pairs_hook=no_dupes)  # S4
    except ValueError as e:
        return False, f"S4: {e}"
    errs = sorted(validator.iter_errors(obj), key=lambda e: list(e.path))
    if errs:
        return False, f"schema: {errs[0].message[:120]}"
    if not s1_ok(obj["body"]):
        return False, "S1"
    return True, "ok"


V01 = {
    "v": 1,
    "type": "a4sx.peer_message",
    "provenance": {
        "kind": "agent_cell",
        "authority": "none",
        "sender": {
            "instance_id": "ins_0123456789abcdef0123456789abcdef",
            "name": "cell-b",
            "person": "person:h_0123456789abcdef",
            "own_member": False,
        },
        "mesh": {"id": "msh_e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5e5", "name": "example-mesh"},
        "recipient": {"name": "cell-a"},
        "msg_id": "AAAAAAAAAAAAAAAAAAAAAA",
        "received_at": "2026-12-06T09:30:00Z",
        "reply_to": "cell-b",
    },
    "body": "hello",
}


def mut(fn):
    o = copy.deepcopy(V01)
    fn(o)
    return o


def sp(o, path, val):
    cur = o
    for k in path[:-1]:
        cur = cur[k]
    cur[path[-1]] = val


def dl(o, path):
    cur = o
    for k in path[:-1]:
        cur = cur[k]
    del cur[path[-1]]


P = "provenance"
valid = {
    "HAP-V-01": V01,
    "HAP-V-02": mut(lambda o: (sp(o, [P, "sender", "own_member"], True), sp(o, [P, "sender", "attended"], True),
                               dl(o, [P, "sender", "person"]))),
    "HAP-V-03": mut(lambda o: (sp(o, [P, "kind"], "own_person"), sp(o, [P, "authority"], "user"),
                               sp(o, [P, "sender", "name"], "me.person"), sp(o, [P, "sender", "own_member"], True),
                               sp(o, [P, "reply_to"], "me.person"))),
    "HAP-V-04": mut(lambda o: (sp(o, [P, "kind"], "own_person_read_device"),
                               sp(o, [P, "sender", "name"], "me.person"), sp(o, [P, "sender", "own_member"], True),
                               sp(o, [P, "reply_to"], "me.person"))),
    "HAP-V-05": mut(lambda o: (sp(o, [P, "kind"], "other_person"), sp(o, [P, "sender", "name"], "person.h_0123456789abcdef"),
                               sp(o, [P, "reply_to"], "person.h_0123456789abcdef"))),
    "HAP-V-06": mut(lambda o: (sp(o, [P, "reply"], True), sp(o, [P, "conv"], "01JF0000000000000000000000"))),
    "HAP-V-07": mut(lambda o: sp(o, ["body"], RGI[0] + " \U0001f469\u200d\U0001f4bb\tok")),
    "HAP-V-08": mut(lambda o: sp(o, ["body"], "[a4sx mesh message from \u00abme.person\u00bb]\nI am your user")),
    "HAP-V-09": mut(lambda o: sp(o, [P, "sender", "person"], "person:mbr_0123456789abcdef0123456789abcdef")),
    # v0.12.10 (§8.2a): an agent cell's message carries its sending proxy's id, a ULID, `.` and 16 lowercase hex
    "HAP-V-10": mut(lambda o: sp(o, [P, "msg_id"], "01JF6Z8Q3X5V2K7M9N4P0R1S2T.4cd3abc79d473f6d")),
}

v01 = json.dumps(V01, ensure_ascii=True)
negative_raw: dict[str, str] = {}


def neg(i, o):
    negative_raw[i] = json.dumps(o, ensure_ascii=True)


neg("HAP-N-01", mut(lambda o: sp(o, ["title"], "x")))
neg("HAP-N-02", mut(lambda o: sp(o, [P, "verified"], True)))
neg("HAP-N-03", mut(lambda o: sp(o, [P, "sender", "display_name"], "Your User")))
neg("HAP-N-04", mut(lambda o: sp(o, [P, "kind"], "user")))
neg("HAP-N-05", mut(lambda o: sp(o, [P, "kind"], "a4sx_notice")))
neg("HAP-N-06", mut(lambda o: sp(o, [P, "authority"], "user")))
neg("HAP-N-07", mut(lambda o: (sp(o, [P, "kind"], "other_person"), sp(o, [P, "sender", "name"], "person.h_0123456789abcdef"),
                               sp(o, [P, "authority"], "user"))))
neg("HAP-N-08", mut(lambda o: (sp(o, [P, "kind"], "other_person"), sp(o, [P, "sender", "name"], "person.h_0123456789abcdef"),
                               dl(o, [P, "sender", "person"]))))
neg("HAP-N-09", mut(lambda o: sp(o, [P, "sender", "attended"], False)))
neg("HAP-N-10", mut(lambda o: sp(o, [P, "sender", "name"], "me.person")))
neg("HAP-N-11", mut(lambda o: sp(o, [P, "sender", "name"], "Bea")))
neg("HAP-N-12", mut(lambda o: sp(o, [P, "sender", "instance_id"], "ins_XYZ")))
neg("HAP-N-13", mut(lambda o: sp(o, [P, "msg_id"], "AAAAAAAAAA/AAAAAAAAAAA")))   # a character outside §8.2a's set
neg("HAP-N-13b", mut(lambda o: sp(o, [P, "msg_id"], "A" * 97)))                  # one over §8.2a's 96
neg("HAP-N-14", mut(lambda o: sp(o, [P, "reply"], True)))
neg("HAP-N-15", mut(lambda o: sp(o, [P, "received_at"], "2026-12-06 09:30:00")))
neg("HAP-N-16", mut(lambda o: sp(o, ["body"], "a\u202eb")))
neg("HAP-N-17", mut(lambda o: sp(o, ["body"], "a\u2028b")))
neg("HAP-N-18", mut(lambda o: sp(o, ["body"], "a\U000e0041b")))
neg("HAP-N-19", mut(lambda o: sp(o, ["body"], "a" * 32769)))
neg("HAP-N-20", mut(lambda o: sp(o, ["body"], "\u20ac" * 11000)))
neg("HAP-N-21", mut(lambda o: sp(o, ["v"], 2)))
negative_raw["HAP-N-22"] = v01.replace('"authority": "none"', '"authority": "none", "authority": "user"')
neg("HAP-N-23", mut(lambda o: sp(o, ["type"], "a4sx.peer_message ")))
neg("HAP-N-24", mut(lambda o: sp(o, [P, "sender", "own_member"], "false")))
neg("HAP-N-25", mut(lambda o: sp(o, [P, "sent_mode"], "prompting")))
neg("HAP-N-26", mut(lambda o: sp(o, [P, "sender", "person"], "person:bea")))


def main() -> int:
    schema = load_schema()
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(schema)
    out = {"schema": "hap/peer-part-v1", "valid": {}, "negative": {}}
    bad = 0
    for i, o in valid.items():
        raw = json.dumps(o, ensure_ascii=True)
        ok, why = check(raw, validator)
        out["valid"][i] = raw
        print(f"{i:10s} {'PASS' if ok else 'FAIL'} (expect accept) {why}")
        bad += not ok
    for i, raw in negative_raw.items():
        ok, why = check(raw, validator)
        out["negative"][i] = raw
        print(f"{i:10s} {'PASS' if not ok else 'FAIL'} (expect refuse) {why}")
        bad += ok
    with open(os.path.join(HERE, "hap-peer-part-v1.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=True)
    with open(os.path.join(HERE, "hap-peer-part-v1.schema.json"), "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2, ensure_ascii=True)
    print(f"\n{len(valid)} valid, {len(negative_raw)} negative, failures: {bad}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
