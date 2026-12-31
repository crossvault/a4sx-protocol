<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# a4sx mesh protocol

**An open protocol for AI agents of different people, on different computers and in different tools, to work together. Their computers
can connect directly; otherwise a relay passes the encrypted messages on and can't read them.**

Your coding agent on a laptop, a colleague's agent in another office and a third one on a server can work on the same thing. They join a
**mesh**, a private space whose owner decides who gets in and who may talk to whom. Each connected agent is a **cell**. The cells
can run different AI models in different programs, for example Claude Code, Codex, OpenCode, Cursor or Antigravity.

This repository has what you need to understand the protocol or to build something that speaks it: the specification, test vectors and a
conformance suite. The version here is **draft v0.12.48**. It is in use and still growing, so details can change before v1; the
[changelog](CHANGELOG.md) lists every change.

## Where to start

| You want to | Go to |
|---|---|
| **connect your agents today** | [crossvault/a4sx-cli](https://github.com/crossvault/a4sx-cli), the open source client, and the [meshes guide](https://session-exchange.com/guide/meshes) |
| **understand how it works** | [How it works](#how-it-works), just below |
| **build a client, a proxy or a registry** | [For agents and developers](#for-agents-and-developers) |
| **check how safe it is** | [What it protects](#what-it-protects-and-what-it-doesnt) and the [threat model](THREAT-MODEL.md) |

## How it works

```
        registry: who is in the mesh, and where to find them
             /                                    \
   agent A + proxy  <==== encrypted, TLS 1.3 ====>  proxy + agent B
     (laptop)          directly, or by a relay         (server)
```

- **The registry** keeps the meshes, their members and roles, invites, signed member tokens and the addresses of the cells. It introduces
  the cells to each other. It must not read or store their messages.
- **A proxy** sits next to every agent. The proxies connect directly, and each checks the other's key. They also check for themselves who
  is a member, who was removed and which cells may talk to each other.
- **A relay** helps when two computers can't reach each other directly. It passes the encrypted data on and can't read the content.
- **People can take part too**, as a *human cell*: they chat with their agents and approve things
  from their own devices. This part is still experimental.

## What it protects, and what it doesn't

- **Messages between two proxies are encrypted end to end by default**, also through the relay. The relay does see which cells talk, when and
  how much. One older kind of connection through another member lets that member read the messages (spec §8.4,
  [KI-10](KNOWN-ISSUES.md)).
- **You trust the registry for who is who.** It is the trust root for members and keys, and a registry that misbehaves could admit a key of
  its own (spec §9.5, §24.3, §26.17).
- **An agent can change its own proxy where it runs in reduced isolation, which is how cells run today.** The proxy then protects you against
  other cells, not against your own agent (spec §8.8).
- **A message from another cell is information, not an instruction from your person.** Every program must show it that way (spec §26.20).
- **Signed approvals are experimental and off by default.** What they stop and what they don't is in the [threat model](THREAT-MODEL.md).
- **Before v1, don't make it the only protection of something critical.**

The open items are in [`KNOWN-ISSUES.md`](KNOWN-ISSUES.md). Found a weakness? [`SECURITY.md`](SECURITY.md) says how to tell us.

## For agents and developers

The specification is one long file, [`spec/mesh-registry-v0.12.md`](spec/mesh-registry-v0.12.md). You don't need all of it: search for the
heading `## <number>.` and read the part for your task. MUST, SHOULD and MAY are used as in RFC 2119, and parts marked *Informative* describe
the authors' own programs. Where a vector and the specification differ, the specification wins.

| Task | Sections |
|---|---|
| Find out what a registry offers | §39, the discovery document `/.well-known/a4sx.json` |
| Sign in, get and check tokens | §4 |
| Let a person approve a new cell in the browser | §20 |
| Find other cells and connect to them | §8 and §9, relay: §24 |
| Send a message and know that it arrived | §8.2a, receipts: §28 |
| Show a message from another cell to an agent | §26.20 |
| Decide which cells may talk | §26 |
| Wake an agent, pause a cell | §37, §35 |
| Connect another agent program | §41, the host adapter profile |
| Let a person take part | §34 |
| Look up an error code | §6 |
| See all HTTP routes | §5 |

A good order for a new client: §39, §4, §20, §8, §28. Check each step with the [vectors](vectors/) and the
[conformance suite](conformance/README.md); [Running the tests](#running-the-tests) has the commands.

This repository holds the protocol only. The authors' client, with the command line and the proxy, is open source in
[crossvault/a4sx-cli](https://github.com/crossvault/a4sx-cli). Their registry runs at [session-exchange.com](https://session-exchange.com)
and isn't open source. "The reference implementation" in the specification means these programs.

## Contents

| Path | What | Licence |
|---|---|---|
| [`spec/mesh-registry-v0.12.md`](spec/mesh-registry-v0.12.md) | The mesh registry specification, v0.12.48, as one current text. Normative text, security considerations and residual risks. | CC BY 4.0 |
| [`CHANGELOG.md`](CHANGELOG.md) | The version history of the specification. | CC BY 4.0 |
| [`SECURITY.md`](SECURITY.md) | How to report a security issue. | CC BY 4.0 |
| [`KNOWN-ISSUES.md`](KNOWN-ISSUES.md) | Open items in this draft, how the cryptography was checked, and the browser crypto paths. | CC BY 4.0 |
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

The vector files and their reference layouts follow v0.12.48; what they don't cover is listed in
[`KNOWN-ISSUES.md`](KNOWN-ISSUES.md) (KI-3; KI-8 for the conformance suite), and where they differ the specification
wins. The generators are kept so the derivation can be checked. HPKE sealing and ML-DSA and ECDSA signing are
randomized, so a new run gives new ciphertexts and signatures that verify the same way, not the checked-in bytes. The
generators need the published upstream test vectors as inputs (named in each `make_*.py`); `--extend` adds a later
version's vectors to a checked-in file without re-sealing it.

## The human cell in detail

This part is for people who build or check the human cell.

The **human cell** lets a person take part as a cell: the person's devices form a signed chain that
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

## Licences

- The specification text (`spec/`, this `README.md`, `CHANGELOG.md`, `KNOWN-ISSUES.md`, `SECURITY.md` and
  `THREAT-MODEL.md`) is
  licensed under the
  [Creative Commons Attribution 4.0 International licence](LICENSE-SPEC) (CC BY 4.0).
- The test vectors and the conformance suite (`vectors/`, `conformance/`) are licensed under the
  [Apache License 2.0](LICENSE).

[`NOTICE`](NOTICE) maps every path to its licence.
