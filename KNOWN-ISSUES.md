<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Known issues — a4sx mesh registry DRAFT v0.12.4

This draft is published so it can be read, implemented against and criticised. It is not finished. The items below
are known and open; each names the section it affects.

## Review status of the cryptography

**Nothing in this draft has been independently reviewed.** The cryptographic design of the human cell (§34: device
chains, sealed frames, signed decisions, presence), the suites and their negotiation (§34.15), the approval levels
(§34.17), the use of HPKE, X-Wing, ML-DSA-65, the composite signature of RFC 10073, Ed25519 and X25519, and the
proxy-to-proxy TLS pinning (§8.2) have been designed and checked only by the authors, against the published test
vectors of the standards they use and the vectors in this repository. Signed decisions are experimental and opt-in,
never on by default, and no version that offers them may be called stable before an independent review (§34.11).
Until then, treat every security claim in the specification as the authors' claim, not as a reviewed result.

## The browser crypto paths

A browser device (§34.15.8) gets its primitives in one of two ways, behind the same composition. **The browser crypto
paths are not independently reviewed**, and neither is the composition (the HPKE use, the binding, the frame and the
presence wiring), on either path:

- **Native (intended, not shown to work end to end).** Where a browser's WebCrypto offers every primitive the suite
  needs (X-Wing, Ed25519, X25519, AES-GCM and HKDF), the device takes them from WebCrypto, with non-extractable keys.
  This path rests on the browser vendor's implementation. It has not been completed end to end in any browser (below).
- **Bundled (every browser whose WebCrypto lacks a primitive; Chromium 153 and Firefox 155 as run).** The primitives
  WebCrypto lacks there (X-Wing, and ChaCha20-Poly1305 where used) come from JavaScript libraries bundled with the
  page and pinned by hash. Their keys are JavaScript values, so a script running on the key origin can read a device's
  keys (§34.2). The composite signature of RFC 10073 has no library implementation; it is the authors' own code over
  the primitives and must pass the RFC 10073 vectors.

**What passed.** The shared vectors (`vectors/human-cell-v1.json`, `vectors/human-cell-pq1.json`) passed in Node, in
Chromium 153 (153.0.8010.12) and in Firefox 155 on the bundled path; Safari and other WebKit browsers were not run; no
human-cell device has been used by a person in any browser. On Chromium 153 an X-Wing key made through WebCrypto with
the browser's experimental post-quantum features switched on did not survive storage in IndexedDB, so the bundled path
is used there; without those features no browser's WebCrypto has been shown to offer X-Wing. Edge and Opera are
Chromium-based and were not run separately. WebAuthn registration and assertion were exercised with Chromium's virtual
authenticator through a test kit against a test deployment; the level-1 hybrid path only with its virtual `cable`
transport, with no real phone. Each browser path must pass the shared vectors in that browser before it is used there
(§34.15.8). **WebKit** (Safari on a Mac and every browser on an iPhone or iPad): no You cell device is made in a
WebKit browser until the vectors pass in WebKit. An iPhone or iPad may be the cross-device authenticator of a level-1
credential (FIDO hybrid, through the computer's browser's own QR code, §34.17.2), which runs no a4sx page on it; this
is not run on a real iPhone. Browsers use the interim suite `a4sx-hc-pqk1` (X-Wing sealing, a hybrid post-quantum key
exchange, not independently reviewed; classical Ed25519 signatures), and the registry refuses every `a4sx-hc-pq1`
record. No implementation may fall back to the legacy suite `a4sx-hc-c1` on its own.

## Open items

### KI-1 — Cells run in reduced isolation today (§8.8)

No released client offers tier (a) yet (its check that a sandboxed agent can't read the key has not passed), and a
host set up for tier (b) refuses cells; so cells run in tier (c), reduced isolation. There the agent can read the
proxy's key, its member tokens and the key that mints them, change its own proxy and skip its outbound gate, and, with
a sign-in saved on the computer or a signed-in browser it can drive, act as the person (§8.8 (c)). Every "can't" of
the specification about reading local keys, tokens and sign-ins holds only in tiers (a) and (b).

In the reference deployment, in reduced isolation a cell's agent can read the cell's model-access credential (§21),
and with it, in plain text, the provider credentials of the workspace the cell runs for: the provider credentials
shared by that workspace's members; a member's cell can read what members of that workspace may use.

### KI-2 — The reference implementation doesn't yet follow every rule of this version

The reference registry, proxy and client are not part of this repository. At the time of writing they don't follow
these rules of the specification:

- **The wake sender's share** (§37.4 rule 3): the reference registry enforces only the daily total, not each sender's
  share, and doesn't answer `sender_cap`.
- **`409 email_required` and the queued add-notice email** (§34.17.6, §34.14): in review in the reference registry and
  not yet released; until then a GitHub-only account can add a touch-only approver without the mandatory, queued
  add-notice email.
- **Removing one's own You cell** (`POST /me/mesh/human/remove`, §34.1): the reference registry's removal route is in
  review and not yet released.
- **Other paths that end a You cell** (§34.1): a link detach that removes the link's members, a merge's exclusion, a
  merged-away mesh and the account's erasure revoke the You cell but don't yet retire its id, delete its chain or send
  the removal email (in review, not released). A mesh's deletion (an owner's delete, or an erased owner without an
  heir) sends no removal email to the other members and doesn't delete their You cells' chains yet.
- **The `chain_full` refusal text** tells the person to make a new You cell without saying first to remove the full
  one, as the text of §34.14 does.
- **Reach holds** and the person-scoped reach routes (`GET /me/mesh/reach-holds`,
  `POST /me/mesh/reach-holds/{hold_id}/lift`, `POST /me/mesh/human/reach`, `DELETE /me/mesh/human/reach/{instance_id}`,
  §34.1) are not served.
- Not confirmed as implemented: the person check of §34.3 as written (all eight words, the committed root, `pin_id`
  and the hashed confirmed mark, `forget-pin`), eight words for cell keys and devices (§34.5, §34.17.2), approval
  requests to credentialed level-2 devices on a same-user keystore (§34.9), the instance list's rule for human cells
  (§34.1), the c1 device's own removal in a mixed chain (§34.18), and the refusal of a wake-hook setup for a human
  cell (§34.18).

Also, in the reference registry an add notice still pending when its You cell is removed is dropped; only the removal
email goes out. The specification has no rule for that case.

### KI-3 — The vectors and reference layouts lag the specification

`vectors/*.json` and `vectors/*_ref.py` were written against v0.12 and v0.12.1 and were not brought up to v0.12.2,
v0.12.3 or v0.12.4 (`human-cell-v1.json` says v0.12, `human-cell-pq1.json` says "mesh-registry v0.12.1"); only some
descriptions were updated. Where they differ from the specification, the specification wins. Known differences in the
reference layouts:

- **Clock skew.** `human_cell_v1_ref.py` (and its copy `conformance/_lib/hc.py`) allows **120 s** of skew on a sealed
  frame's and a decision's `exp`, and `human_cell_pq1_ref.py` uses the same value for v2 frames; the specification
  allows **60 s** for sealed frames and decisions (§34.6.4). A frame 61 to 120 s past its `exp` is accepted there and
  refused by the specification. No negative vector sits in that window.
- **`fido-u2f` attestation.** `human_cell_pq1_ref.py` refuses every attestation format but `packed`
  (`attestation_format`); the specification accepts `fido-u2f` (§34.16.1).
- **The pq1 label.** `human_cell_pq1_ref.py` labels `a4sx-hc-pq1` as the default suite (its docstring and its suite
  table's `status`); in this draft pq1 is specified, not enabled, and `a4sx-hc-pqk1` is the default (§34.15.1).
- **Upgrades.** `human_cell_pq1_ref.py` still re-checks a credential's creation or attestation on an `upgrade`, which
  §34.17.1 no longer does.
- **Attestation time.** It checks attestation certificates at the verifier's clock, not at the record's signed `at`.

**pqk1, the suite every new human cell uses, has no vector of its own** for a decision, for `F` or `D`, for a PoP, a
device auth or a keys entry, and no refused pqk1 frame: every decision frame and every fingerprint in
`human-cell-pq1.json` is `a4sx-hc-pq1` (§34.15.1a). The vectors also have no case for `fido-u2f` attestation and
ACKIs, `record_time_ahead`, the `decision_result` frame, attestation validity at the signed `at`, the person check's
hashed mark and `pin_id`, or the cell-key word hash with its label and ids (§34.5); `email_required` is registry-only
and has none by design. The cross-origin negative vectors the spec requires are not yet in this tree (§34.16.3).

### KI-4 — The human-cell flows of this version (§34.17.2)

Level 1 is a root or an add made through the computer's ceremony window with a cross-device authenticator (the
browser's own QR code, FIDO hybrid), or a root made in a phone's own browser with its platform passkey (not in
WebKit). Every hand-off flow is specified but **not part of this version**: the phone-device add (a phone with its own
suite keys, added by a hand-off code), the read-only new-device add (a new browser added by a code) and "Approve at
this computer with my phone". A registry must not serve their routes and a tab must not offer them. The CLI is not
added as a device either; the terminal decides held messages through the terminal path (§34.8).

At level 1 nothing is attested, so the registry can't check that the authenticator was a phone: a security key without
attestation or an emulated authenticator passes. An agent that can drive the person's browser through a debugging
interface can emulate one. What shows it are the new-device notice on every device and the email. The device list says
so in the level-1 detail line: "a passkey on another device, used through your browser's QR code; a4sx can't check
that it is a phone". The hybrid path was run only with Chromium's virtual authenticator on its `cable` transport, with
no real phone (§34.15.8).

### KI-5 — A verified address changing at the provider (§34.17.6)

The add-notice email goes to the account's verified address, which comes from the sign-in provider. What happens
when the provider's address changes (whether it replaces the verified address at the next sign-in, and whether the
old address is told) is not specified, so an agent with the person's GitHub session could redirect the email. This is
a residual risk until the account rule is written.

### KI-6 — The `person` peer-record field (§2.6)

The field tells which cells belong to the same person. §2.6 argues that this is already visible to everyone it is
served to; that argument has not been verified against every listing.

### KI-7 — Per-provider sign-in tests (§34.4)

Which identity providers really re-authenticate on a step-up, and what `auth_time` they report after a silent
redirect, is to be confirmed by one test per provider; a tab offers those steps only once all three pass.

### KI-8 — The conformance suite is a subset, written against v0.12

`conformance/` checks the 91 requirements listed in `conformance/_lib/reqs.py`, written against v0.12; most of the
specification has no requirement there (the list is in `conformance/README.md`), and a pass of the suite says nothing
about those parts. Its requirement texts, its `spec` field in the results (`a4sx mesh registry v0.12`) and its c1
reference layout (`_lib/hc.py`, see KI-3 for the 120 s skew) are v0.12's. Where it and the specification differ, the
specification wins. The peer-record check accepts `person`, `pq_tls` and `keys_ref`. **`MR-KEYS-2` doesn't test
v0.12.4's keys document:** it still publishes a cell's keys inside the peer record (the v0.12 form) and is skipped
when the registry doesn't advertise `keys` in `accepts`, which a v0.12.4 registry doesn't; the keys route of §34.5
(`PUT …/cells/self/keys`) has no requirement in the suite.

### KI-9 — The CLI's WebAuthn relying-party id on each platform (§34.16.2)

The CLI's rp id is a host name under `.invalid`. That the platform APIs (Windows `webauthn.dll`, libfido2 on macOS
and Linux) accept it has not been confirmed on each platform.

## Residual risks that are by design

These are not defects; the specification states them so that nobody relies on more than the design gives. See
§8.8, §26.17, §30.5, §34.11 and §34.17.6 for the full text.

- **Reduced isolation.** The signed decision is designed as a boundary against other cells and against a server that
  doesn't alter the key-origin code; against a server that alters that code it is none (§34.8). It is not a boundary
  against the agent on the person's own computer unless that cell runs isolated (§8.8); in reduced isolation, which is
  how cells run today, the agent can change its own proxy and release held messages without any decision (§34.8).
  There the host's own outbound gate is advisory too.
- **A touch proves a touch, not who.** A security key without PIN or biometric proves that someone touched it, not who
  touched it, and not what the touch was for: a process of the person's user can leave a request waiting at the key,
  and the person's next touch signs it (§34.16.4, §34.17.6). On an account that signs in only with GitHub, the recent
  sign-in such a key needs is only an OAuth round-trip an agent driving the browser can complete; such a key is
  allowed there with a warning and the mandatory add-notice email (§34.17.6).
- **The registry is the trust root.** The relay forwards ciphertext and reads only the cleartext routing header of a
  sealed frame; you trust the registry for who is who. A registry that misbehaves could admit a key of its own for an
  instance, and on links between agent cells nobody could detect the substitution (§24.3, §26.17).
- **The key origin's code.** The registry serves the code that makes the device keys and signs. The signed decision is
  no boundary against a server that alters that code (§34.8, §34.10).
- **Classical signatures in pqk1.** In `a4sx-hc-pqk1`, the suite of this draft, every signature is classical. A
  quantum attacker can recover the signing keys from the public chain and forge decisions and chain records at any
  time; pqk1 protects recorded ciphertext only (§34.16.4, §34.11).
- **The unattended-cell rule holds in grants mode only.** Every mesh starts in preset mode, where the rule is not
  enforced (§25, §26.7). The switch to grants mode is a widening change that a deployment limit may refuse; a limit
  that refuses it leaves the rule unenforced on that mesh (§27.3).
- **The person check has limits.** The eight words of §34.3 hold only while the key origin's code is honest and the
  person types the words; an agent of the same OS user can compute them and type them through a pseudo-terminal.
- **A cell can be taken over from a reduced-isolation cell (§8.8 (c), §30.5).** An agent in a reduced-isolation cell
  can read the person's saved sign-in on that computer and start any of the person's cells that isn't running, handing
  itself that cell's key. Approval of new cells, the `mesh.cell.moved` event, the console's notice, the old computer's
  refusal text and isolated cells limit it; none of them prevents it for a cell that was already approved.
- **The inbox and browser device keys at rest.** The tab keeps decrypted items for up to 30 days in the browser's site
  data, and a bundled-path device's keys are JavaScript values there; any process of the person's OS user can read
  them (§34.10, §34.11).
- **A "phone" passkey need not be a phone.** The registry can't check that a level-1 authenticator is a phone: a
  security key without attestation or an emulated authenticator passes, and it then decides behind whatever unlocks it
  (§34.17.2, §34.17.6).
- A phone passkey synced into a computer's keychain can be used there; a process of the person's own user can ask the
  authenticator for an assertion of its own on every operating system, and in this version only a human cell whose
  root was made on a phone shows the item out of the computer agent's reach (KI-4); and an agent that gets the person
  to sign in again can use that sign-in until the new-device announcement reaches the person (§34.17.6).
