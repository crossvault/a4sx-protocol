<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Known issues — a4sx mesh registry DRAFT v0.12.48

This draft is published so it can be read, implemented against and criticised. It is not finished. The items below
are known and open; each names the section it affects. [`THREAT-MODEL.md`](THREAT-MODEL.md) says what the human cell protects
against and what not.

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
Chromium 153 (153.0.8010.12) and in Firefox 155 on the bundled path, and in Safari 27.2 on a Mac except for
the standard Ed25519 vectors of the same run (§34.15.8); Safari on an iPhone was not run; no
human-cell device has been used by a person in any browser. On Chromium 153 an X-Wing key made through WebCrypto with
the browser's experimental post-quantum features switched on did not survive storage in IndexedDB, so the bundled path
is used there; without those features no browser's WebCrypto has been shown to offer X-Wing. Edge and Opera are
Chromium-based and were not run separately. WebAuthn registration and assertion were exercised with Chromium's virtual
authenticator through a test kit against a test deployment; the level-1 hybrid path only with its virtual `cable`
transport, with no real phone. Each browser path must pass the shared vectors in that browser before it is used there
(§34.15.8). **WebKit** (Safari on a Mac and every browser on an iPhone or iPad): no You cell device is made in a
WebKit browser in this version. An iPhone or iPad may be the cross-device authenticator of a level-1
credential (FIDO hybrid, through the computer's browser's own QR code, §34.17.2), which runs no a4sx page on it; this
is not run on a real iPhone. Browsers use the interim suite `a4sx-hc-pqk1` (X-Wing sealing, a hybrid post-quantum key
exchange, not independently reviewed; classical Ed25519 signatures), and the registry refuses every `a4sx-hc-pq1`
record. No implementation may fall back to the legacy suite `a4sx-hc-c1` on its own.

## Open items

### KI-1 — Cells run in reduced isolation today (§8.8)

No released client offers tier (a) yet (its check that a sandboxed agent can't read the key has not passed). Tier (b),
a separate OS user for the proxy, is specified for cells since v0.12.9 (§8.8 (b)), but no released client offers it
yet; so cells run in tier (c), reduced isolation. There the agent can read the proxy's key, its member tokens and the
key that mints them, change its own proxy and skip its outbound gate, and, with a sign-in saved on the computer or a
signed-in browser it can drive, act as the person (§8.8 (c)). Every "can't" of the specification about reading local
keys, tokens and sign-ins holds only in tiers (a) and (b).

**Separate-user isolation on macOS** is specified (§8.8 (b), launchd) but not yet verified on a live host. Its
platform row stays closed until a run with two OS users passes there.

In the reference deployment, in reduced isolation a cell's agent can read the cell's model-access credential (§21) and send
model requests with it, at the workspace's expense. The credential no longer reads the workspace's provider keys (KI-30).

### KI-2 — The reference implementation doesn't yet follow every rule of this version

The reference registry, proxy and client are not part of this repository. **The human cell (§34), and with it the chat
and signed decisions, is switched off in the public service, so nobody can use it there yet.** Where this list says that
a part of it is built, that means the code only. At the time of writing they don't follow these rules of the
specification:

- **`409 email_required` and the queued add-notice email** (§34.17.6, §34.14): built in the reference registry, and
  switched off with the human cell.
- **Removing one's own You cell** (`POST /me/mesh/human/remove`, §34.1): the reference registry has the route, switched
  off with the human cell; no page offers it yet.
- **Other paths that end a You cell** (§34.1): a link detach, a merge and the account's erasure now also delete the You
  cell's chain and send the removal email, and the first two retire its id (switched off with the human cell). A mesh's
  deletion (an owner's delete, or an erased owner without an heir) sends no removal email to the other members and
  doesn't delete their You cells' chains yet.
- **The `chain_full` refusal text** of the registry tells the person to make a new You cell without saying first to
  remove the full one, as the text of §34.14 does. The You tab shows the right text.
- **The person-scoped reach routes** (`POST /me/mesh/human/reach`, `DELETE /me/mesh/human/reach/{instance_id}`, §34.1)
  are not served.
- Not confirmed as implemented: the instance list's rule for human cells (§34.1). The person check of §34.3 with all
  eight words is built, on Linux only.

- **Presence registration checks** (§34.16.1, §34.17.1): the reference registry checks attestation certificates at
  its own clock rather than at the registering record's signed `at`, and still re-runs the creation and attestation
  checks for an `upgrade` that keeps its credential. For a `fido-u2f` registration whose `x5c` isn't exactly one
  certificate, the reference registry and proxy answer `attestation_chain` where §34.16.1 names
  `attestation_format`; for a U2F batch on both `allow_acki` and `compromised_acki` (PQ-N67) the reference proxy's
  first-sight check answers its own `aaguid_compromised` where §34.16.1 names `aaguid_not_allowed`.

- **The person's chat** (v0.12.6, §34.19) has a first version in the reference proxy, registry and tab, for a person and
  their own cells. It is switched off in the public service, and in the client it is experimental, off by default and
  for Linux only. Still missing: the chat with another person's cell, `forget-pin --person`, and the closed field sets
  of §34.6.5 for `msg` and `ack` (the proxy ignores a field it doesn't know instead of dropping the body).

- **The self-guard's default** (§8.8 (a), §23.8, §25, §26): the reference client up to and including 1.0.3 behaves in part
  as if the self-guard were on, and has no switch for it. In a session that it started, the Python client refuses every
  change of its settings and every `mesh` command except `mesh deliveries`, so also `mesh deny` and the removing of tags. In an
  attached conversation it refuses `mesh allow`, adding tags, changes of access rules and members, and the revoking of
  cells, but not changes of its settings. The Go client has no commands for its settings, for `mesh allow` or for tags;
  in a session that it started it refuses changes of access rules and the revoking of cells. Up to 1.0.3 the message
  also names changes of meshes, keys and settings. Version 1.0.6 has the self-guard as §8.8 (a) describes it, for the whole
  computer and per cell, off by default, and tells the person once per computer.
- **A removed cell's answer** (§30.4, v0.12.48): a registry that doesn't have it yet answers `401 auth_invalid`, as before. A key
  revoked before the registry had it keeps getting `401`.
- **Saved sign-ins** (§8.8 (b), (c)): the Python client (a4sx CLI) up to and including 1.0.3 still ends the mesh mode of a
  cell, or of a plain session, within about a minute when an a4sx sign-in, or a key for another cell or mesh, is saved on the
  computer while it runs. A cell that started with something of that kind already saved goes on. It doesn't start a plain
  `--mesh` session in reduced or separate-user isolation at all while something of that kind is saved, and still shows the
  older texts. A later version follows §8.8. The Go client doesn't look for them. The
  reference registry keeps the isolation value a cell was first registered with, until the cell is paired with another
  key.
- **Removing a You cell** (§34.1): the reference registry in operation still refuses it with `409 email_required` without a
  confirmed address or while no email can be queued; a later release follows this version.
- **`--cell` launches** (§8.8 (c)): the reference client up to and including 1.0.3 doesn't follow this version's rule yet.
  The Python client asks once for each cell on each computer, asks again when the saved sign-ins and keys change, shows a
  warning line at every later start, and without a terminal starts only with `--mesh-reduced-isolation`. The Go client
  needs that flag at every start on macOS and warns each time; on Windows it starts without a warning.
- **Grok cells** (experimental): up to 1.0.3 the reference client starts a Grok cell in Grok's ask mode, adds a rule
  that asks before each mesh message, and takes back a remembered «Always allow» at every start, unless the person
  allowed sending. The specification no longer asks for this. The client doesn't attach running Grok or Codex sessions
  yet.
- **Deployed cells**: up to and including 1.0.3 the reference client adds a rule that lets a deployed cell send messages without
  asking, and doesn't say so when it sets the cell up.
- **`waits_for`** (§8.2a) and the notice to a mesh's admins when somebody leaves a linked workspace (§3.2), both new in
  v0.12.46, aren't confirmed as built.

Also, in the reference registry an add notice still pending when its You cell is removed is dropped. The removal email
then names the devices that could approve and were added in the last 24 hours, at most five. The specification has no
rule for that case.

The reference implementation doesn't implement the §35.4a local pause hook or the §8.8 (b) split for cells yet.

The reference implementation implements none of §40 (the registry-optional mesh) yet.

The additions of v0.12.12 (the preamble's `mesh_id`, §29.2; the refused handshake, §8.6; the pause that survives a
restart, §35.4b; a cell's condition, §42) are not confirmed as implemented in the reference registry and client yet.

The registration challenge of v0.12.15 (§4.3a) is implemented in the reference registry and proxies. An older proxy
still registers in the timestamp form, which fails when its clock is too far off.

The additions and corrections of v0.12.39 are not confirmed as implemented in the reference registry, proxies and client
yet: connect offers (§20.18), the yes on the computer (§20.19), invites with access rules (§26.21), the rule that a grant
must name both sides of a pair with a personal cell (§33.5), the revocation rules of §4.7 for one shared
counter, a restore from a backup and a clock set back, and the expiry rule of
§4.8 (no message after a token's `exp` on a link let in within the 30 s). The entry in the same transaction and the check of the
list number at the store (§4.7) are implemented, the latter since a4sx CLI 1.0.1.

Account passkeys (§44, v0.12.40) are not implemented in the reference registry, console and clients yet. The reference registry has
no way yet for a person to change a verified address, with the notice to the old one and the 72 hours to stop it (§44.9).

Passwords, authenticator apps and creating an account with an address (§45, v0.12.41) are not implemented there either.

The conversation with a cell and its approvals (§34.21) and the signed key-origin session (§34.4), both v0.12.42, are not
implemented in any reference component yet. For connecting a computer by a link or a command (§34.22) the reference registry's
routes exist, behind a switch that is off, and no released client or page uses them yet. They are those of v0.12.42 and
don't have the field `re` and the separate 30 minutes yet. No registry sends `connect_version` (§34.21.13) yet, so a client that
follows this version shows no link of §34.22.1. The review gate of §34.11 holds for
§34.21: experimental and opt-in, never on by default before an independent review.

The additions and changes of v0.12.44 are not confirmed as implemented in the reference registry, proxies and client yet: replacing
a cell (§20.4a), `claim_accepts` (§39.3), the end of a message without `exp` or `ts` (§28.8), the end of a wait at the computer
(§34.21.3), and the ticket's time, the session epoch, the record's hash and the last 5 minutes of a key-origin session (§34.4).
The same holds for those of v0.12.45: the second link in a browser and the notice for a paused cell (§34.22.1), the scope of a
connection (§34.22.4), the limit of its own for sessions that are over (§34.4), and the code for a handshake that ran out (§6.3).

The reference client doesn't offer §43 (updating and restarting a cell on request, v0.12.16) yet: it neither announces
`update` nor answers `update_req`, and its local update hook is switched off. Since a4sx CLI 1.0.0 its releases come
with a signed manifest, and `a4sx update` refuses a release whose signature is missing or wrong.

### KI-3 — What the vectors don't cover

The vector files and their reference layouts follow v0.12.12: the 60 s delivery skew (HC-N36, HC-N37, PQ-N62), the
suite labels of §34.15.1, `fido-u2f` attestation with ACKIs (PQ-15, PQ-N63…PQ-N69), attestation validity at the
record's signed `at` (checked by a reference-layout test only), an `upgrade` that keeps its credential without a
second creation check, the person's chat with the shared padding steps (PQ-16…PQ-23, PQ-N70…PQ-N78, all pqk1), and
the frame layer's body rules of v0.12.8: canonical bytes, the kind's `v`, closed field sets, `presence` only on a
decision, closed `reason` codes and the field formats (PQ-N85…PQ-N98).
Where a file and the specification still differ, the specification wins. HC-3 and PQ-3 are decision-layer vectors
(the decision hash, the signatures, the assertion): their bodies carry no `pad`, so as frames they are dropped at the
frame layer (§34.6.5); PQ-23 is the frame-layer example of a decision as it travels, and PQ-N77 a padless decision
frame dropped there.

**pqk1, the suite every new human cell uses,** now has vectors of its own for frames both ways, two cells' keys
entries, a decision with its presence assertion and `presence.pad` (PQ-23), refused frames and two refused decisions
(PQ-N76, PQ-N77), but still **none for `F` or `D`, a PoP or a device auth**: every fingerprint in `human-cell-pq1.json` is
`a4sx-hc-pq1` (§34.15.1a). The chat vectors exist for pqk1 only, not for pq1. The vectors also have no case for
attestation validity at the signed `at` (PQ-15 is valid at both times), `record_time_ahead`, the person check's
hashed mark and `pin_id`, the cell-key word hash with its label and ids
(§34.5), or a `fido-u2f` registration whose `x5c` isn't exactly one certificate; `email_required` is registry-only and
has none by design. The cross-origin negative vectors the spec requires are not yet in this tree (§34.16.3).

**There are none yet for §34.21** (v0.12.42): the seven new bodies, the signed `msg` of `v: 2`, and the hashes of an
answer, a rule and a writing. For §34.22, `human-cell-connect.json` covers the two MACs of a link and the check value of a command;
the order of events between page, client and registry has no vector. §34.21.14 lists the cases. The word list of
§34.21.4 is to become part of the shared vectors.

**The vectors can't be regenerated clean-room.** HPKE sealing, ML-DSA signing and ECDSA attestation are randomized, so
a new run of the generators gives new ciphertexts and signatures that verify the same way, not the checked-in bytes,
and the generators need the published upstream test vectors as inputs. The tests check the checked-in files; they
don't show that an independent implementation derives them.

**Wire vectors outside the human cell are few.** Besides §34's, there are vectors for the proxy message envelope
(§8.2a, `vectors/peer-envelope.json`, with one `via` signature), for a peer's text as a harness shows it (§26.20,
`vectors/peer-text.json`), for the host adapter profile's typed peer part (§41.A.7) and for a cell's condition
(§42.1, `vectors/cell-condition.json`, v0.12.12). There are none yet for
canonical JSON, the proof of possession, member tokens, peer records, the §8.2 hello, the relay or the hybrid link key
exchange of §36; planned for a later draft. The envelope vectors are written from the specification, not captured
from a running proxy.

**No vector runner.** There is no command an implementer runs to check their implementation against the vector files.
The tests in `vectors/` check the reference layouts only. Planned for a later draft, with the vectors above.

**One layout inconsistency.** In `human-cell-pq1.json`, PQ-25 and PQ-26 are nested as entries of PQ-24's `cases`,
not top-level objects like every other vector. A reader that looks them up by id at the top level doesn't find them.
To be fixed in a later draft.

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
a residual risk until the account rule is written. For an account with passkeys it is written: a newly reported address never
replaces the verified one (§44.6, §44.17).

### KI-6 — The `person` peer-record field (§2.6)

The field tells which cells belong to the same person. §2.6 argues that this is already visible to everyone it is
served to; that argument has not been verified against every listing.

### KI-7 — Per-provider sign-in tests (§34.4)

Which identity providers really re-authenticate on a step-up, and what `auth_time` they report after a silent
redirect, is to be confirmed by one test per provider; a tab offers those steps only once all three pass.

### KI-8 — The conformance suite is a subset

`conformance/` checks the 92 requirements listed in `conformance/_lib/reqs.py`, written against v0.12 and updated
for v0.12.5 where listed there; most of the specification has no requirement there (the list is in
`conformance/README.md`), and a pass of the suite says nothing about those parts. Where it and the specification
differ, the specification wins. `MR-KEYS-2` accepts either the v0.12 keys in the peer record or v0.12.5's `keys_ref`,
and `MR-KEYS-3` checks the keys document route (`PUT …/cells/self/keys`) when the registry serves it; the device's
read of the document (`GET …/cells/{instance_id}/keys`) needs a human-cell device and is not checked. There is no
public registry to test against, and the online part of the suite needs credentials the authors don't publish.
`conformance/` doesn't check §4.3a (the registration challenge, v0.12.15) yet.

`conformance/` doesn't check the additions of v0.12.39 yet (§4.7, §20.18, §20.19, §26.21, §33.5). `MR-REV-3` still allows
a revocation entry up to 5 s after the change; since v0.12.39 it is written in the same transaction (§4.7).

`conformance/` doesn't check §44 (account passkeys, v0.12.40) yet, and `vectors/` has no vector for its statement and hash
(§44.4). §44.19 lists what a check has to cover. The same goes for §45 (password and authenticator app, v0.12.41; §45.17); for the
codes themselves RFC 6238 has test vectors. It doesn't check §34.21 and §34.22 (v0.12.42; §34.21.14) either; most of them is
behaviour of a proxy and a page.

`conformance/` doesn't check §43 (updating and restarting a cell on request, v0.12.16) yet; most of it is proxy
behaviour, which the suite can't drive (below).

**No proxy under test.** The suite can drive a registry but not a proxy: the specification defines no start and
control interface for a proxy binary, so a suite can't start one, give it a peer and observe what it does. Eight
proxy requirements are therefore untested: MR-WIRE-9, MR-REV-7, MR-RCPT-3 to MR-RCPT-6, MR-HOLD-1 and MR-HOLD-6.
Planned for a later draft: the interface first, then the harness.

### KI-9 — The CLI's WebAuthn relying-party id on each platform (§34.16.2)

The CLI's rp id is a host name under `.invalid`. That the platform APIs (Windows `webauthn.dll`, libfido2 on macOS
and Linux) accept it has not been confirmed on each platform.

### KI-10 — `via` sessions may be plaintext to the relaying member (§8.4)

A `via` session through another member is end-to-end TLS by default, and never falls back on its own. But a proxy
started directly with `--mesh-via` tries a separate plaintext session when the encrypted one is refused, and two
proxies that don't offer the encrypted kind use the plaintext one; there the relaying member reads the content. The
plaintext kind is still specified.

### KI-11 — A route switched off looks like a missing route (§15)

While a flag is off, its routes answer like an unknown path, before any authentication. A client can't tell "this
registry serves this version with the flag off" from "this server has no such route"; only the absence of the
matching claims and fields hints at it.

### KI-12 — The checks around starting a cell on another computer are not in one place (§1.5, §8.8, §30)

Starting one's own cell on another computer is the one action an account session alone takes that hands a computer a
key, and it is how an agent in reduced isolation can take over a cell that isn't running (§30.5). The checks that
apply to it (approval of new cells, the move event and notice, the old computer's refusal) are spread across §30 and
§8.8 (c); the specification doesn't list next to the route which of them are mandatory.

### KI-13 — The boundary between informative and normative text

The status note makes §1.3, §17.3 and the residual-risk lists informative and the rest normative; sections marked
*Informative* describe the authors' product (the console, the CLI, deployment limits), and some normative sections
contain informative paragraphs. A second registry can't always tell which console, router and email behaviour it must
match to interoperate and which is the authors' product choice.

### KI-14 — Timing can tell a chat line from an approval (§34.6.5, §34.19.9)

No header field says what a sealed frame carries, and every body between a device and a cell is padded to shared size
steps (2 048, 4 096 or 16 384 bytes, or the chat cap), so size alone doesn't tell the kinds apart. Timing can: a frame
to a device answered at once by a frame from it is likely chat, and a decision follows an approval request. The relay
also sees which devices and cells exchange frames, and when. The padding costs bytes: each acknowledgement and short
chat line is about 4.6 KB per device on the relay, counted against its daily byte caps (§24.6).

### KI-15 — Chat lines carry no presence, and user authority only from approving devices (§34.19.6, §34.17.6)

A chat line carries no presence assertion. At the person's own cells it carries the person's user authority when one
of their `decide` devices (level 1 or 2) sent it; in reduced isolation an agent of the person's OS user can read such
a device's key from a same-user keystore or drive the signed-in tab, and so write a line as the person. A `read`
device (a level-3 passkey of the computer, which a local program could have made, or the CLI's read key) may send
chat lines too; they carry no user authority and are labelled as from the person's read-only device.

At a proxy with `person_chat` (§34.21, v0.12.42, off by default) the level doesn't count for this: a line has the person's
authority only when it is signed with a writing key that one unlock opened, for 12 hours at most (KI-48).

### KI-16 — A just-removed device can still chat for up to 60 s (§34.19.5, §34.19.6)

A proxy opens chat lines on a chain fetched up to 60 s earlier, so a device removed in that window can still have a
line taken; a decision is always checked against a chain fetched again. A waiting line is checked again when it is
handed over. **A line delivered at once keeps the authority of that chain** (§34.19.6): a device removed, or moved
from `decide` to `read`, in the last 60 s can still hand over a line with the person's user authority. Planned for a
later draft: a line that would carry user authority is attributed only from a chain fetched at that moment; lines
without authority keep the 60 s window.

### KI-17 — Another person's You cell is pinned at first sight (§34.19.1)

For chat, a proxy pins another person's You cell at first sight; a confirmation is offered (the eight words, through
`a4sx mesh me cells` and the tab) but not required, so the server could substitute that person's root the first time
it is seen. A person who re-creates their You cell must run `a4sx mesh me forget-pin --person` at every other
person's cell that chatted with it, or ask that cell's person to: the old pin refuses the new root.

**The eight words are one of three ways.** The person's own You cell always needs a confirmed pin (§34.3). Since v0.12.42 a link
or a pasted command can confirm it too, with `person_chat` only (§34.22).

### KI-18 — The chat's limits in this version (§34.19.2, §34.19.4, §34.19.9)

- **The chat cap is below the frame caps.** A body at the body caps of §34.6.4 and §34.15.6 (46 987 bytes for pqk1 at
  `frame_max` 65 536) doesn't fit the `frame_max − 1280` a device may send, so the chat cap is computed at that value:
  46 027 bytes for pqk1. Decisions and approval requests are far below either cap.
- **Local to each device.** A line written on one device isn't shown on the person's other devices, except by a cell with the live
  copy of §34.21.3 (v0.12.42).
- **No wake from the tab.** A person can't wake a sleeping cell; the line waits in the tab until its time limit.

### KI-19 — The outer frame's encoding is not canonical (§34.6.4)

The outer frame has no canonical encoding, so its spelling can vary its size and carry data to the relay. Planned for
a later draft: the outer frame in JCS, rejected otherwise at check 1.

### KI-20 — A just-added device's frames are dropped for up to 60 s (§34.19.5)

A device added within the 60 s chain-cache window has its frames dropped until the cache expires (§34.19.5 step 2),
decisions included. Planned for a later draft: the proxy fetches the chain at once when `from_dev` isn't in its cached
chain.

### KI-21 — The peer message envelope's open points (§8.2a)

The envelope of a message between proxies is specified in §8.2a since v0.12.10. Its open points are listed there:
among them, a message on a direct or relay link carries no signature of its own (the link authenticates it; only a
`via` session signs each message), the shape of `msg_id` is not yet one fixed form, and whether the body's cap counts
characters or bytes is undecided.

### KI-22 — Resolved: a peer's text as a harness shows it (§26.20, §26.20a)

Specified since v0.12.10. The number is not reused.

### KI-23 — The host adapter profile's open points (§41)

The host adapter profile is part of the specification since v0.12.10 (§41). Its conformance tests (§41.F) are not yet
in `conformance/`, and several rows of its annex were read from the reference code, not measured on a running host.

### KI-24 — Parts of hub mode are not specified (§26.22)

§26.22 specifies the hub layer, the two `role:` identities and introductions, and the unattended-cell rule applies to a
hub mesh without an exception. Invite links for very many people, the feed that tells a hub about new cells, and the
sentences a client shows a member of a hub mesh are not specified. The reference registry has no flag of its own for the
extension yet: there it comes with the grants flag.

### KI-25 — The registry-optional mesh is not implemented (§40)

Every mesh depends on a registry for who is who (see "The registry is the trust root" below). A mesh that works
without one is specified as a normative direction in §40 since v0.12.10: the mesh's own keys sign membership
certificates that peers verify themselves, issuance and changes need a quorum that includes a person's admin device,
and revocation spreads from peer to peer. Implementations MAY follow it; none does yet, and its open points are listed
in §40.11. Anyone can already run their own registry, implemented from this open protocol.

### KI-26 — The reference registry's long-poll cap can delay a fresh revocation list (§4.7)

The reference registry caps concurrent long-polls per IP and per account (today about 32 cells per account). Beyond
that cap, a proxy that only long-polls doesn't meet the §4.7 bound (60 s plus the transfer time) for a fresh revocation list: a cell may go
several minutes without a fresh list (revoked tokens still expire within 10 minutes; the 15-minute fail-closed holds).

The reference client fixes this from a4sx CLI 0.59.113: while its long-poll is refused, it fetches the list with
`wait=0` once its last list is 20 s old. Measured with that client, a fresh list arrived within 38 s with no refusal
and within 58 s with four refusals in a row. On Windows, each silent stall of the long-poll adds up to about 8 s
until a further client fix. A lab measurement (one host, loopback, cells that echo, 40 cells of one account over the
cap, 941 refused long-polls) gave, with the fixed proxy, a freshness of 25.7 s at the median, 30.0 s at the 95th
percentile and 30.0 s at most; with the proxy before the fix, 124.6 s at the 95th percentile and 140.4 s at most.
With the fixed client the 60 s bound held under these refusals; older clients still see the delay.

### KI-27 — An unattended cell's key and model access are readable by its agent (§29.2)

A client of this version keeps the cell's key and its model access (a reasoning sign-in given on the machine, or its
launch profile's token) under the same OS user as the agent. The agent, and anything else that runs as that user, can
read them (§8.8).

### KI-28 — A provisioning token travels in a pasted command (§29)

The token travels in a pasted command, so it can end up in shell history and process logs. It is a password for one
join until it is used or expires. Since v0.12.14 a client takes it only from its standard input or a file only its OS
user can read, never from its command line (§29.2), so the client's own process doesn't show it; the pasted command
that hands it over can still keep it in the shell history.

### KI-29 — Who may instruct an unattended cell is not enforced by the registry (§29.2)

Who may instruct an unattended cell is told to the agent in its instructions and by a mark on each message. It is not
enforced by the registry: any cell the mesh's traffic policy lets through can send it text. Limit who reaches the cell
with the mesh's policy.

### KI-30 — Keys made by hand can read provider keys they were granted (reference deployment)

A cell's model-access credential, and a router key that a workspace owner or admin creates, no longer read the workspace's
routing table or its provider credentials (API keys and sign-ins). The server refuses such a read. Earlier they could read
them in plain text. If a key or sign-in may have been read then, replace it at the provider.

A key that an owner or admin makes by hand for an identity still reads, in plain text, every secret that identity was
granted, whoever stored it. All such keys of one identity can read the same secrets. So where automation (for example
continuous integration) shares one identity across many keys, each of those keys exposes them. Grant an identity only the
secrets it needs, bind as few keys as you can to it, and revoke the ones you no longer use. Reads are logged, but in rare
cases an entry can be missing.

### KI-31 — For an unattended cell, "delivered" means the turn was taken (§28.1, §42)

Delivered (`released`) means the receiving cell took the turn, not that the turn succeeded: a deployed cell whose
turns fail still confirms delivery, and the sender is not told of the failure. The cell's condition (`failing`,
`mesh_tools_down`, §42) is meant to show such a cell to its person and its definer, but not to the sender. The reference registry
and client don't have it yet (KI-2).

### KI-32 — With the self-guard off, a sandboxed cell can leave its sandbox (§8.8 (a))

A client's self-guard (§8.8 (a)), where it has one, is off by default. While it is off or missing, a cell can change
the client's own settings and launch profiles, in the sandbox tier too where the client leaves them writable: what the
client runs at the cell's next start, which files it reads as credentials and which servers or proxies it uses.
Through these a cell can leave its sandbox at its next start, make its next start send a file the sandbox keeps from
it to a server of its choosing, or route its sign-in to a server of its choosing. The credentials, the saved key,
stored messages and other cells' folders stay unreadable in tier (a) whatever the self-guard says. To keep a cell in
its sandbox, the self-guard has to be on, or the client has to keep its settings files and the harness's settings and
hooks closed.

The reference client doesn't offer tier (a) yet (KI-1), and up to version 1.0.5 it has no self-guard. **Up to version 1.0.2 it writes the
old deny rules by default** in the Claude Code cells it starts (not in attached conversations; in deployed cells only
those for shell commands): for shell commands that contain certain words, for editing the client's and the harness's
settings, and for the harness's file tools reading the state folder except the cell's own part. They can stop harmless work, such as a
search for such a word. Version 1.0.3 no longer writes the rules for shell commands, nor the one on reading the
client's program folder; the others are still there. In a sandbox its settings files stay closed. A running cell keeps
its old rules until it is started again.

Even with the self-guard on, its refusals are advisory outside tiers (a) and (b), where a cell running as the person
can edit the files directly.

### KI-33 — Updating a cell from another cell: who may ask is not settled (§43)

§43 lets another cell ask a cell to update its client and restart only when the access rules already let it message
that cell **and** the receiving cell's own person named it in the cell's update grant, which is empty by default. Whether
one of the two conditions should be enough, whether the grant should live at the registry, and whether it may name
another person's cell at all, is open (§43, open point 1). The grant is a client setting: while the self-guard is off
or missing (KI-32), a cell's agent can add an entry to its own grant (in tier (a) where the client leaves its
settings files writable, in tier (c) directly). The format of the client's basic release manifest is not specified (§43.3;
§43, open point 2); those of the binaries (§43.3a) and of the desktop program (§43.3b) are, as drafts.

### KI-34 — The yes on the computer is asked by the client (§20.19)

The registry makes no key before the client says that the person said yes, but it can't check that anybody was asked. An
agent that runs as the same user and controls the desktop, or can open a terminal of its own, can answer the question. An older client, and every client on a
registry without the flag, collects the key first; a client that follows §20.19 then asks before it uses the key and
revokes it on a No.

### KI-35 — Asking a person to open their personal cell is not specified (§33.5)

Only a person can open their You cell or browser cell to someone else's cells. A way to ask them for it is reserved, with
its limits (once, and again only 30 days after a no), but its route and storage are not specified yet.

### KI-36 — How a cell verifies an account passkey is open (§44.12)

An account passkey signs in and confirms actions at the registry. It can't approve a held message yet: a cell checks the
passkey behind an approval by itself, with a public key it pinned, and one public key for all meshes would let the holders of
two chains recognise the same person. §44.12 compares the options and names
the one the authors prefer, a hash per mesh whose values only the person's own cells get; it is not worked out or reviewed yet.
Until then the aim of one passkey for everything isn't met: a human cell keeps a passkey of its own per
device. There a passkey of the computer signs no decision; only at a proxy with `person_chat` may it answer (§34.21.7,
v0.12.42), where a no needs no unlock. A signed decline (§34.9) needs a passkey like an approval.

### KI-37 — Account passkeys are not tested in Safari or on an iPhone (§44.5, §34.15.8)

Signing in with a passkey and managing passkeys are meant to work there. Neither was run. The run in Safari on a Mac
(§34.15.8) covers the human cell's cryptography, not a passkey ceremony.

### KI-38 — Two passkeys on one computer count as two devices (§44.1, §44.8)

For a class C action the registry asks for a second passkey, but it can't tell whether that one is on another machine.

### KI-39 — Undoing a passkey has gaps, and an account can be kept waiting (§44.7, §44.18)

What was read, exported, paid, sent or run can't be taken back. A deletion or a removal made in a session that the passkey
opened isn't reversed either: undoing takes power away, it restores nothing. Whoever has a session can freeze a new passkey once
and cancel a recovery once. Whoever has the provider account can use up the codes by mail that a new device of the person would
need; a known browser and a passkey have codes of their own (§44.4). Whoever has the provider account and the mailbox can cancel
recoveries; after the second such cancel within 30 days no new one starts for 30 days, and support decides (§44.10).

### KI-40 — A saved command-line sign-in can still move a cell to another computer (§30, §44.9)

Whoever can read a saved `a4sx login` can start one of the person's cells that isn't running on another computer and get its key,
without a passkey, although §44 asks for one when a cell is added. Closing this gap is planned for a later version.

### KI-41 — An email accepted for sending isn't a read one (§44.6)

The 72 hours of a waiting change (24 for a reset without a second thing, §45.6), a recovery and a change of address begin when the registry's mail service has accepted the email
about it, and stop when the registry learns that it couldn't be delivered. Many mail services report that late or never, and
nobody reports that an email lies unread. Where an old address no longer exists, a change of address that waits stays on hold
until support decides.

### KI-42 — A stranger who knows an address can delay a password (§44.4, §45.5, §45.6)

Codes for someone who can show only an address have a budget per address, and anybody who knows the address can use it up. The person
then can't set a new password from a new device that day, and after many wrong tries can't sign in with the password there either. A
browser the account knows, a passkey and a sign-in provider keep working. Without any of them only waiting or support helps.

### KI-43 — A password and its code can be passed on (§45.16)

A false sign-in page can pass on a password and a code while the person types them. On an account without passkeys that gives a full
session. The undo of §45.8 brings the account back within 72 hours, not what was read or sent. An agent on the person's computer with
an open password manager and an open mailbox needs no trick at all. Only a passkey helps in both cases.

### KI-44 — The undo of a sign-in change works for the other side too (§45.8)

Whoever has the mailbox and one more thing from before (the earlier password, an earlier browser or a linked provider) can undo a change
that the person made to lock them out. Where the mailbox and the provider are one account elsewhere, that account is enough. The registry
can't tell the two sides apart. After the second undo within 30 days neither side can change how one signs in for 30 days, unless an
established passkey confirms it, and support decides. A change confirmed by an established passkey
isn't affected.

### KI-45 — Password managers fill in on neighbouring hosts (§45.16)

Many password managers go by the registrable domain, not by the exact host. A page of somebody else on a neighbouring host can then be
offered the password. The passkey origin can't prevent that. §45.16 names the steps for a deployment that runs other people's programs
under its domain. Whether they are enough with common browsers and password managers hasn't been tested; until it was, the password
flag should stay off there.

### KI-46 — What a password from a reset by email alone can still do (§45.6)

Whoever can only read the mailbox of an account without an app or a passkey is in after 24 hours. For 72 hours more, what can't be taken
back is refused (§45.6). They can still read, take things away (class A), and ask the person's cells to do something: a cell acts with
rights of its own from before the reset, and what it did stays. An undo takes back only what was made. An app closes this way in;
on an account with a passkey only class A is left.

### KI-47 — Permission prompts were measured with one version on one system (§34.21.8)

The two rules that the chat's answers rest on (the prompt at the computer stays answerable, and a no there beats a later yes) were
measured with Claude Code 2.1.355 on Linux only, in sessions that a4sx started, with waits of up to about 11 minutes. Not measured
are Windows and macOS, sessions that are attached while running, a No in a subagent's prompt, and the hook when the harness itself
is closed. A newer version can break them until a run of the test finds it and the switch reaches the client; a registry or a
network that holds the switch back delays that. The harness doesn't mark critical removals, and only one form of them was
measured. The proxy has to recognise them itself; one it misses is shown in full like any other command, and a yes to it counts.
The texts for the live copy come from events of the harness that may change, and the prompt event doesn't say who entered the
text. Session rules given through a harness's hook can't be taken back by a4sx before the session ends.

A question ends when its proxy restarts, and the copied lines the proxy kept in memory are gone then.

### KI-48 — An open writing is worth a yes to everything at a cell without prompts (§34.21.11, §34.21.12)

At a cell that runs without asking its person, that holds for up to 1 hour after the unlock. At one whose own settings allow
almost everything it holds for up to 12 hours, because such a cell looks like one with prompts, and a changed mode counts only
once the harness reports it. A program that gets hold of one unlock of a computer's passkey can open writing for a key of its own;
the rule `strong` prevents that at the price of a second device.

### KI-49 — A copied check value can carry an old rule (§34.22.2)

A value that was copied less than 24 hours before the person tightened the rule still carries the old one, until the page's own
`rule` arrives. A registry can hold that back.

### KI-50 — A stranger with the person's own name (§34.21.11, §34.22.4)

On a computer that isn't connected to anybody in a mesh yet, an approver who uses the person's own name isn't noticed when the
name is typed. The handle stands next to it, but few people know theirs. Where nobody can type a name on a computer, a deployed
cell for example, the person has no conversation with that cell until somebody can.

### KI-51 — The key origin's page in browsers (§34.22.1, §34.15.8)

The storage of the key origin must be the same in its top-level page and in the console's frame, because `/connect` keeps the
link's key there. Browsers that separate the two need the ceremony window for that step. This isn't tested. Neither the level-1
path with a real phone nor any page of the key origin on an iPhone has been run, and a phone can't be a device of its own yet
(§34.17.2). The 24 hours of the live copy are kept by the page: while a browser stays closed, or on a removed device that never
opens the page again, the data stays on its disk.

### KI-52 — One browser alone can't be signed out at the registry (§34.4)

Signing out of the console asks the key origin's page in that browser to delete its session. A closed page, a changed one or a
copied session isn't reached by that. Such a session works for 15 minutes at most; whoever also has the device's key can renew it
until 12 hours after the ticket it began with, and use an open connection as long. It ends at the registry at once (within 10 seconds at a
relay that runs as a process of its own), and an open connection within 10 seconds, when the device or the human cell is removed,
when the membership ends or is suspended, and with every step that ends all key-origin sessions of the person (§34.4), such as
suspending a passkey or signing out everywhere. A cell notices a removed device when it fetches the chain again: for a chat line
within 60 seconds (KI-16), for an answer at once.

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
  instance, and on links between agent cells nobody could detect the substitution (§24.3, §26.17). A registry-optional mesh is specified as a normative direction (§40, KI-25).
- **The key origin's code.** The registry serves the code that makes the device keys and signs. The signed decision is
  no boundary against a server that alters that code (§34.8, §34.10).
- **Account passkeys rest on the registry (§44.18).** The registry stores the public keys, checks the signatures and serves the
  passkey page. Account passkeys protect against a stolen session, a stolen provider account and script in the console,
  within §44.18; they don't protect against the registry.
- **An agent in the signed-in browser can use a real unlock (§44.18).** It can put its own action in front of the person's
  passkey prompt. One unlock serves one action, notices follow, and with one passkey the lasting ones wait 72 hours.
- **The only passkey in the wrong hands (§44.11, §44.18).** Whoever has a person's only passkey device and can unlock it can keep
  the account: that passkey wins against every recovery, and only support helps. With a second passkey the person can suspend
  the lost one; if that one objects, both are frozen, and the person settles it with a third passkey that has been established for 30 days, or gets the account back
  with a new sign-in, a code by mail and 72 hours. If the other side can give the same two proofs, support decides.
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
- **Chat at rest and as the person.** The tab keeps the chat, decrypted, in the same 30-day store as the inbox, and
  in reduced isolation an agent on the person's computer can write chat lines as the person to the person's own
  cells (KI-15).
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
