<!-- SPDX-License-Identifier: Apache-2.0 -->
# a4sx mesh conformance suite (skeleton)

**Status: DRAFT, not independently reviewed. Written against spec v0.12 and updated for v0.12.5 where listed; it covers
a subset of the requirements.**

A black-box test suite for the **a4sx mesh protocol**: point it at a mesh registry and it reports pass, fail or skip
for the requirements listed in [`_lib/reqs.py`](_lib/reqs.py) (92 of them), each with the spec section it comes from.
Those requirements are a **subset** of the mesh registry spec, written against v0.12 and updated for v0.12.5 where
listed (the 60 s delivery skew, the keys document); where the two differ the spec wins (`KNOWN-ISSUES.md`, KI-8). It also checks the human-cell test vectors of the
legacy suite `a4sx-hc-c1` (§34.12) offline, so a proxy or browser implementation can check its cryptography without
a server; the `a4sx-hc-pq1` / `a4sx-hc-pqk1` vectors (§34.15.9) are not in the suite yet (see "Vectors"); `pqk1` is
the suite of every new human cell in this draft, and the registry refuses `pq1` records (§34.13).

It needs only the Python standard library, `pytest` and `cryptography` (pyca, with HPKE, version 50 or later). It
talks to the registry over plain HTTP(S), or to an in-process server through an adapter.

This is a **skeleton**. What it covers:

- wire conventions, JWKS, the error envelope and discovery (§1.5, §4.6, §5.0, §6.1, §7.3);
- instance registration, member tokens and PoP (§2.5, §4.3, §4.4, §5.6);
- peer records (§2.6, §5.7, §8.1, §8.3), the held count (§32), a cell's c1 keys in the record or its `keys_ref`
  (§34.5, §34.15.5), and the keys document route `PUT …/cells/self/keys` (§34.15.5, `MR-KEYS-3`);
- revocation lists (§4.7, §5.8);
- the delivery claim and the delivery setting (§28.8);
- the human-cell hold routes while the human cell is off (§34, §15);
- wake hooks (§37, §35.3), exact refusal codes per credential (§6.2) and pausing a cell (§35);
- the c1 vectors, offline (§34.12).

Everything else is not covered; see "What is not covered yet".

## Run it

```sh
pip install pytest "cryptography>=50"

# offline only: the vectors and the suite's own checks
python -m conformance --offline

# against a registry (credentials from the environment, see "Configure")
export A4SX_CONF_MESH_ID=msh_...
export A4SX_CONF_JOIN_KEY=...            # never on the command line
python -m conformance --base-url https://registry.example.com --results results.json

# pass pytest options after `--`
python -m conformance --base-url https://registry.example.com -- -k "pause or held" -v
```

`python -m pytest conformance/` works as well (the directory carries its own `pytest.ini`). The exit status is
pytest's: `0` when every check that ran passed.

**Use a dedicated test mesh.** The suite registers short-lived cells, publishes peer records, deletes and pauses its
own cells, and re-sets the mesh's delivery limit to its current value. It never touches cells it didn't make, and it
deletes every cell it made when a test ends, but it does write.

## Configure

Everything comes from the environment; nothing is hard-coded and nothing is read from files.

| Variable | Required | What |
|---|---|---|
| `A4SX_CONF_BASE_URL` | one of the two | The registry's origin, e.g. `https://registry.example.com`. |
| `A4SX_CONF_ADAPTER` | one of the two | `module:callable` returning an in-process target (below). |
| `A4SX_CONF_MESH_ID` | yes | The test mesh (`msh_…`). Person A and person B are active members; new cells must not wait for admin approval (§17.11). |
| `A4SX_CONF_JOIN_KEY` | yes | Person A's instance-capable `mesh:join` key: a pairing key, or one pinned to the test mesh (§4.2). The suite keeps at most a handful of its own cells live at once (§27 cell limits). |
| `A4SX_CONF_JOIN_KEY_B` | no | Person B's instance-capable `mesh:join` key in the same mesh. |
| `A4SX_CONF_SESSION` | no | An account session of person A. A fresh browser sign-in (H, §1.5) exercises the most; any session works. Needed for the pause (§35) and the delivery setting (§28.8, only if A is an admin). |
| `A4SX_CONF_SESSION_B` | no | An account session of person B (the "another member" checks of §35.2). |
| `A4SX_CONF_RESULTS` | no | Where to write the JSON results (same as `--results`). |
| `A4SX_CONF_TIMEOUT_S` | no | HTTP timeout per request, default 40. |

A test whose credential is missing is **skipped with the variable's name**, never failed. Without a target at all,
only the offline tests run.

**Adapter.** `A4SX_CONF_ADAPTER=mypkg.mod:make` imports `make()` and uses what it returns: an object with
`request(method, path, headers, body) -> conformance._lib.client.Response`, an optional `credentials` dict (keys:
`mesh_id`, `join_key`, `join_key_b`, `session`, `session_b`; environment variables win), and an optional `close()`.
That is how an implementation runs the suite in its own CI without a network.

## How results map to the spec

Every test is marked `@pytest.mark.req("MR-…")`; the ids, their spec sections and texts are in
[`_lib/reqs.py`](_lib/reqs.py). Collection refuses a test without a requirement, and `MR-SUITE-2` fails when a
requirement has neither a test nor a listed gap.

| Module | Requirements | Spec |
|---|---|---|
| `test_10_wire.py` | `MR-WIRE-*` | §1.5 conventions, §4.6 JWKS, §5.0, §6.1 error envelope, §7.3 |
| `test_20_tokens_pop.py` | `MR-INST-*`, `MR-TOK-*`, `MR-POP-*` | §2.5, §4.3 PoP, §4.4 member token, §5.6 |
| `test_30_peers.py` | `MR-PEER-*`, `MR-HELD-*`, `MR-KEYS-*` | §2.6, §5.7, §8.1, §8.3; §32 held count; §34.5 cell keys (the v0.12 record form or `keys_ref`); §34.15.5 the keys document route (`MR-KEYS-3`) |
| `test_40_revocations.py` | `MR-REV-*` | §4.7 lists, §5.8 link tokens |
| `test_50_receipts.py` | `MR-RCPT-*` | §28.8 the delivery claim and setting |
| `test_55_holds.py` | `MR-HOLD-*` | §34 human cell routes (§15 flag rule) |
| `test_60_wake.py` | `MR-WAKE-*` | §37 wake hooks (§37.2 routes, §37.3 the wake request); §35.3 |
| `test_70_refusals.py` | `MR-ERR-*` | §6.2 exact codes per credential |
| `test_80_pause.py` | `MR-PAUSE-*` | §35 pause |
| `test_90_vectors.py` | `MR-HC-*`, `MR-HOLD-2` | §34.12 c1 vectors HC-1…6, HC-N1…N37 (offline) |
| `test_00_suite.py` | `MR-SUITE-*` | the suite's own hygiene |
| `test_99_gaps.py` | every listed gap | an explicit skip with its section |

**Flags.** Optional parts of the spec sit behind flags (§15). The suite finds out from the answers, never from
configuration: a route whose flag is off answers exactly like a path the server doesn't serve, and a publish advertises
`accepts: ["held"]` only while the server takes `held` (§32.2). A test for a feature that is off is skipped with the
reason, and the flag-off behaviour itself is a requirement (`MR-HELD-1`, `MR-KEYS-1`, `MR-WAKE-1`, `MR-PAUSE-1`,
`MR-HOLD-3`). What the suite saw is in the results' `observed` map.

## Results

`--results PATH` writes one JSON document:

```json
{
  "suite": "a4sx-mesh-conformance", "suite_version": "0.1.0", "spec": "a4sx mesh registry v0.12.5",
  "finished_at": "2026-12-03T12:00:00Z", "target": "url",
  "observed": {"held_count": "on", "pause": "off", "wake_hooks": "off", "human_cell": "off"},
  "summary": {"requirements": {"pass": 50, "skip": 30, "fail": 1}, "tests": {"passed": 100, "skipped": 40, "failed": 2},
              "exit_status": 1},
  "requirements": [{"id": "MR-PEER-3", "section": "§2.6, §6.2", "text": "…", "kind": "server",
                    "provisional": false, "gap": null, "status": "pass", "reasons": [], "failures": [],
                    "tests": ["test_30_peers.py::test_a_stale_seq_is_refused"]}],
  "tests": [{"test": "…", "requirements": ["MR-PEER-3"], "sections": ["§2.6, §6.2"], "outcome": "passed",
             "reason": "", "duration_s": 0.12}]
}
```

A requirement's `status` rolls up its tests: `fail` if any failed, else `pass` if any passed, else `skip` (with the
`reasons`), `xfail`, or `not_run` (deselected). `kind` says who the requirement binds: `server`, `offline` (pure
functions of the vectors), `client` (proxies and clients) or `suite`. `provisional: true` marks a requirement whose spec
section is newer than its test. The target's base URL is not written to the file.

## Vectors

The human cell has **three suites** (§34.15.1) and **two shared vector files**, both in this repository's
`vectors/`:

| File | Suites | What | Spec |
|---|---|---|---|
| `human-cell-v1.json` | `a4sx-hc-c1` (legacy, classical only) | HC-1…HC-6, 37 negatives (HC-N36 and HC-N37, v0.12.5: the 60 s delivery skew), the RFC 9180 cases | §34.12 |
| `human-cell-pq1.json` | `a4sx-hc-pq1` (specified, not enabled in this draft: `suite_pq1_not_yet`) and `a4sx-hc-pqk1` (the default in this draft, and interim: every new human cell) | PQ-1…PQ-23 (PQ-9: a `pqk1` chain whose `decide` device is upgraded to `pq1`, re-registering its own credential, and a `pqk1` frame. The registry refuses every `pq1` record today (`suite_pq1_not_yet`, its policy gate), but that gate is the registry's alone: **every verifier must still pass PQ-9**, and since v0.12.2 it checks the upgrade's credential by equality with the stored one, without a second creation check (§34.17.1). PQ-11: a c1 device upgraded to `pqk1`; PQ-12…PQ-14, new in v0.12.1: the approval levels, the bootstrap and a c1 self-removal; PQ-15, new in v0.12.5: a level-2 `fido-u2f` registration; PQ-16…PQ-23, new in v0.12.6: the person's chat, `pqk1` `msg` and `ack` both ways, and the shared padding steps on the approval path; PQ-24…PQ-26, v0.12.7: presentation fixtures), 98 negatives (PQ-N49…PQ-N61 new in v0.12.1; PQ-N62…PQ-N69 new in v0.12.5: the 60 s delivery skew and the `fido-u2f` refusals; PQ-N70…PQ-N78 new in v0.12.6 and v0.12.7: refused chat frames and bodies, a decision whose pad isn't spaces, a padless decision frame and a body one step too big, both dropped at the frame layer; PQ-N79…PQ-N84, v0.12.7: presentation fixtures; PQ-N85…PQ-N95 new in v0.12.8: bodies the frame layer drops for their bytes, fields or `v`: two `pad` keys, keys out of order, an unknown field, a missing required field, an unknown field inside `item`, `presence.pad` on an `ack`, a decision with `v: 1`, a `msg` with `v: 2`, `in_reply_to` without `reply`, `reply: false` and a free-string `reason`, two values off their format the device refuses (`bad_body`) and a lone surrogate (`bad_frame`); PQ-23 regenerated with its item in the proxy's formats; PQ-3 is a decision-layer vector, PQ-23 the frame-layer example), the presence and attestation cases of §34.16 and the test MDS snapshot (with `allow_acki`, `compromised_acki` and `roots_acki` since v0.12.5) | §34.15.9 |

This suite carries a copy of the c1 file only (`vectors/human-cell-v1.json`), computed with pyca `cryptography` from
fixed seeds, and runs it offline; `_lib/hc.py` is the reference layout and check order those tests use. The pq1 file
isn't run here yet: an implementation runs it from `vectors/` (its `make_` and `_ref` scripts and the vector tests are next to it).
An implementation under test (a proxy, a browser tab) runs each file through its own code: it must reproduce every
recorded input, open every frame to the recorded body, and refuse every negative at the named step.

**HC-3 is a wire-format vector (`MR-HC-3`).** It is a c1 `decision`: it opens and passes the decision checks of §34.9
step 5 against HC-4, which is what `MR-HC-3` and `MR-HOLD-2` test. Under §34.16 a c1 device's decision **doesn't
count** (c1 records carry no presence credential), so a verifier that applies the presence rule refuses it
(`presence_required`); a pass of `MR-HC-3` never means a c1 decision would release a hold. The requirement texts in
`_lib/reqs.py` say "passes the decision checks"; read them with this note.

## What is not covered yet

The suite has **no requirements at all** for these parts of the spec: meshes, visibility and join policies (§3, §5),
members and invites (§4, §5), federation (§10), merge (§11), events, erasure, export and transfer (§12, §13, §18),
abuse limits (§14), the mesh console (§17), cell-first pairing (§19), cell claims (§20), traffic policies (§23), the
relay (§24), tags (§25), grants, groups and the cell matrix (§26), deployment and per-owner limits (§27, §31), the
delivery receipts beyond the delivery claim (§28), provisioning tokens (§29), starting a cell on another computer
(§30), browser cells (§33), the human cell beyond the flag-off routes and the c1 vectors (§34: device chains,
approvals, reach, the suites of §34.15, presence and approval levels of §34.16 and §34.17), hybrid post-quantum link
encryption (§36, `pq_tls`) and `kind` (§38).

Within the parts it covers, each of these is an explicit skip in `test_99_gaps.py`, with its section:

- Proxy-to-proxy behaviour: receipts (`rcpt`, §28.1–§28.6), holds (§28.4, §34.8), fail-closed list handling (§4.8).
  These need a proxy-under-test harness that runs two proxies against a registry.
- WebSockets: the relay's `op=post` / `op=human` and the device challenge (§34.4, §34.7).
- The `a4sx-hc-pq1` / `a4sx-hc-pqk1` vectors (§34.15.9) and the approval levels (§34.17).
- Flows that need a browser confirmation: a resume intent (§35.2 `pause_changed`), the cell key's own pause (§19.5).
- Rate limits and restarts: `429` and `503 warming` (§6.1) can't be triggered safely against a shared target.
- What is unobservable from outside: memory-only storage of the held count (§32.3).
- Client rules (§16 unknown fields, §6.1 unknown codes).

**The registration `proof` (§5.6)** signs the canonical JSON of the body without `proof` (sorted keys, no spaces,
ASCII escapes); the suite computes it the same way (`_lib/crypto.py`).

## Licence

This suite and the vectors are licensed under the Apache License 2.0 (`LICENSE` at the top of this repository);
the spec text is under CC BY 4.0 (`LICENSE-SPEC`). See `NOTICE`.
