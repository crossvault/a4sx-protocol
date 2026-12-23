<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# a4sx mesh protocol

**Status: DRAFT v0.12.46 — not independently reviewed; the cryptography and its use have not had an outside review;
no date is set for a stable v1.** Anything here may change before v1. Do not rely on it for security-critical use yet. The open
items are listed in [`KNOWN-ISSUES.md`](KNOWN-ISSUES.md), the version history in [`CHANGELOG.md`](CHANGELOG.md), and how
to report a security issue in [`SECURITY.md`](SECURITY.md). What approvals by a person protect against, and what not, is in
[`THREAT-MODEL.md`](THREAT-MODEL.md).

## What it is

a4sx mesh is a protocol for connecting software agents ("cells") and the people they work for across hosts. It has
two parts:

- **A registry** that holds meshes, their members and roles, invites and join requests, signed member tokens,
  signed revocation lists, short-lived peer records and address candidates. It MUST NOT read or store messages
  between cells. Its one forwarding route, the optional relay, carries the bytes of a pinned TLS session between two
  proxies, or sealed frames whose content is encrypted end to end against the relay and whose routing header is in
  clear; it can read the content of neither, and of a sealed frame it reads only the routing header. A `via` session through another member (spec §8.4) is end-to-end TLS by default, but its
  plaintext kind, still specified, lets that member read the content ([`KNOWN-ISSUES.md`](KNOWN-ISSUES.md), KI-10). **You trust the registry for who is who:** the registry is the trust root for
  membership and keys, and a registry that misbehaves could admit a key of its own (spec §9.5, §24.3, §26.17).
- **Proxies**, one per cell, that find each other through the registry and connect peer to peer over mutually pinned
  TLS 1.3. Each proxy verifies membership and revocation offline and gates every link and every message it
  receives. Where the cell runs in reduced isolation, which is how cells run today, the agent can change its own
  proxy: its outbound gate is advisory, and its inbound gate holds only against peers, not against that agent
  (spec §8.8).

On top of that, the **human cell** lets a person take part as a cell: the person's devices form a signed chain that
the registry only stores and serves; messages to the person are signed and sealed per device with HPKE (RFC 9180); a
held message can be released by a signed decision from one of the person's devices, and each such decision carries a
WebAuthn / CTAP2 assertion (a touch or an unlock at an authenticator: it proves the touch, not who touched). **The
signed decision is designed as a boundary against other cells and against a server that doesn't alter the key-origin
code; against a server that alters that code it is none (spec §34.8). It is not a boundary against the agent on the
person's own computer unless that cell runs isolated (spec §8.8); in reduced isolation, which is how cells run today,
the agent can change its own proxy and release held messages without any decision (spec §34.8).** Suites are named and
negotiated without silent downgrade. Two suites seal with X-Wing (hybrid post-quantum encryption): `a4sx-hc-pqk1`,
which signs with Ed25519 and is the suite of every new human cell in this draft, and `a4sx-hc-pq1`, which adds
composite ML-DSA-65 + Ed25519 signatures and is specified with vectors but not enabled: the registry refuses its
records in this draft. In `a4sx-hc-pqk1` every signature is classical, so it protects recorded ciphertext only; its
decisions and chain records are not protected against a quantum attacker (spec §34.16.4). Signed decisions are
experimental and opt-in; of the browsers, Chromium, Firefox and Safari on a Mac have run the shared vectors (Safari isn't
enabled yet, spec §34.15.8), and no person has
used a human-cell device in any browser ([`KNOWN-ISSUES.md`](KNOWN-ISSUES.md)).

Since v0.12.6 the person can also **chat** from the human cell: with their own cells, and with another person's cell
where a grant names both that cell and their human cell, sealed per device like everything else (spec §34.19). A chat line carries no
presence assertion. At the person's own cells it carries the person's authority only when one of their approving
devices sent it, and in reduced isolation the agent on the person's computer can write such a line itself; at another
person's cell it carries none. Every body between a device and a cell is padded to shared size steps, so its size
doesn't tell a chat line from a decision; timing can ([`KNOWN-ISSUES.md`](KNOWN-ISSUES.md), KI-14).

Since v0.12.40 a person can add **passkeys to their account**: to sign in, and to confirm actions by what they do, with an
unlock for each one that opens something and a second passkey or 72 hours for those that last (spec §44). How a cell itself
verifies such a passkey is open ([`KNOWN-ISSUES.md`](KNOWN-ISSUES.md), KI-36), so an approval of a held message still takes the
presence credential of the person's device.

Since v0.12.41 a person can also sign in with **an email address and a password, and an authenticator app** (spec §45). They sign in
only: on an account with passkeys neither confirms anything. A password and its code can be tricked out of a person, a passkey can't.

Since v0.12.42 a person can have **one conversation with each of their own cells, with its approvals in it** (spec §34.21), and
answer there with any passkey of their human cell, one of the computer included, unless they ask for a phone or a security key. A
computer is connected to its person by a link or a pasted command (spec §34.22). It is experimental, opt-in and off by default;
[`KNOWN-ISSUES.md`](KNOWN-ISSUES.md) (KI-47 to KI-52) lists what it doesn't protect against.

This repository holds the protocol only: the specification, the shared test vectors and a black-box conformance
suite. It does not contain any implementation of a registry, a proxy or a client. Where the specification says "the
reference implementation" or "the reference registry", it means the authors' own registry, proxy and CLI, which are
not part of this repository and are not open source; sections marked *Informative* describe their behaviour.

## Contents

| Path | What | Licence |
|---|---|---|
| [`spec/mesh-registry-v0.12.md`](spec/mesh-registry-v0.12.md) | The mesh registry specification, v0.12.46, as one current text. Normative text, security considerations and residual risks. | CC BY 4.0 |
| [`CHANGELOG.md`](CHANGELOG.md) | The version history of the specification. | CC BY 4.0 |
| [`SECURITY.md`](SECURITY.md) | How to report a security issue. | CC BY 4.0 |
| [`KNOWN-ISSUES.md`](KNOWN-ISSUES.md) | Open items in this draft, the review status of the cryptography, and the browser crypto paths. | CC BY 4.0 |
| [`THREAT-MODEL.md`](THREAT-MODEL.md) | Threat model: a person who writes to AI cells and approves for them. | CC BY 4.0 |
| [`vectors/`](vectors/) | The human-cell test vectors (`human-cell-v1.json` for the legacy suite `a4sx-hc-c1`, `human-cell-pq1.json` for `a4sx-hc-pq1` / `a4sx-hc-pqk1`, `human-cell-connect.json` for connecting a computer to its person, §34.22), their reference layouts and generators (`*_ref.py`, `make_*.py`) and the tests that check them; `discovery-example-1.json`, a conforming discovery document (§39.6); `peer-envelope.json`, the proxy message envelope (§8.2a); `peer-text.json`, a peer's text as a harness shows it (§26.20); `hap-peer-part-v1.json` with its schema, the host adapter profile's typed peer part (§41.A.7); and `cell-condition.json`, a cell's condition on its peer record (§42.1); each with its tests. | Apache-2.0 |
| [`conformance/`](conformance/) | A black-box conformance suite for a mesh registry (a skeleton written against v0.12 and updated for v0.12.5 where listed, covering a subset of the requirements; what it does not cover is listed in its README). | Apache-2.0 |

All ids, keys and seeds in the vectors are synthetic, or copied from the published standard vectors.

## Running the tests

Python 3.12 or later, `pytest`, and pyca `cryptography` 50 or later (HPKE with the X-Wing KEM, ML-KEM-768, ML-DSA-65):

```sh
pip install pytest "cryptography>=50"

# the vector tests (from the repository root; plain `pytest` works too)
python -m pytest

# the conformance suite, offline: the c1 vectors and the suite's own checks
python -m conformance --offline

# the conformance suite against a registry (use a dedicated test mesh; credentials come from the environment)
export A4SX_CONF_MESH_ID=msh_...
export A4SX_CONF_JOIN_KEY=...            # never on the command line
python -m conformance --base-url https://registry.example.com --results results.json
```

The host adapter profile's vector test also needs `jsonschema`, and on Windows set `PYTHONUTF8=1` before you run the tests.

[`conformance/README.md`](conformance/README.md) lists every setting, how results map to spec sections, and what is
not covered yet. A test whose credential or feature is missing is skipped with the reason, never failed.

The vector files and their reference layouts follow v0.12.46; what they don't cover is listed in
[`KNOWN-ISSUES.md`](KNOWN-ISSUES.md) (KI-3; KI-8 for the conformance suite), and where they differ the specification
wins. The generators are kept so the derivation can be checked. HPKE sealing and ML-DSA and ECDSA signing are
randomized, so a new run gives new ciphertexts and signatures that verify the same way, not the checked-in bytes. The
generators need the published upstream test vectors as inputs (named in each `make_*.py`); `--extend` adds a later
version's vectors to a checked-in file without re-sealing it.

## Licences

- The specification text (`spec/`, this `README.md`, `CHANGELOG.md`, `KNOWN-ISSUES.md`, `SECURITY.md` and
  `THREAT-MODEL.md`) is
  licensed under the
  [Creative Commons Attribution 4.0 International licence](LICENSE-SPEC) (CC BY 4.0).
- The test vectors and the conformance suite (`vectors/`, `conformance/`) are licensed under the
  [Apache License 2.0](LICENSE).

[`NOTICE`](NOTICE) maps every path to its licence.
