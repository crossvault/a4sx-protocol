<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Changelog

The version history of the a4sx mesh registry specification v0.12 (`spec/mesh-registry-v0.12.md`). The specification
itself describes the protocol as it is in the version named in its title; this file says what each version added or
changed. Every optional part sits behind a flag (§15 of the specification). Within v0.x every change is additive
unless it is listed under "Changed" or "Removed".

## v0.12.48: how an Antigravity conversation stays a cell

2026-12-25. Says how an Antigravity conversation becomes a cell, comes back after a restart and is handed over, as the
reference client does it from version 1.0.6 on. A sender now learns when nothing wakes the other cell's agent, and the key of a
removed cell gets an answer of its own. Two additions on the wire, both ignored by older proxies. No new flag and no new route.

Added
- §28.1, §8.2a: `pull_only`, as a detail of `inbox` and as a capability in the announcement: the message is delivered, but nothing
  wakes the agent.
- §30.4, §6.2: the key of a cell that was removed from its mesh gets `403 instance_revoked` instead of `401`. The answer says
  nothing more. A 401 alone never proves that a cell was removed.
- §41.J.1: a proxy whose Antigravity has ended stops pushing and never uses the old token again; when a proxy is replaced.
- §41.J.4: the hooks `SessionStart` and `PreInvocation` as flat lists; how the running Antigravity is found; handing a cell over
  with the attach command; coming back after a restart, in pull-only mode where nothing can wake the conversation; which
  conversation a tool call belongs to.
- §8.2a: `mesh_cell`, a field the reference client writes only between two cells of one computer (informative).

Changed
- §41.J.3: an unread message is never evicted (was: the oldest went first). One sender can have at most 16 unread messages and
  64 KiB of them in the store. A message that finds no room is refused, and its sender is told.
- §41.J.3, §41.K.3: `inbox` carries `pull_only` where the agent has to look for itself.
- §41.J.4: no `SessionEnd` hook: Antigravity 2.43.1 has no such event.
- §41.J, §41.H: measured with Antigravity 2.39.0 and 2.43.1 on Windows 11 (was: 2.39.0). Still no claim for macOS and Linux, where
  push stays off.
- §41.J.2: on Windows the install folder is compared without regard to upper and lower case.
- §8.8 (a): settings that can't be read count as "self-guard on" inside a session. A start without a terminal doesn't use up
  the notice that is shown once.

`KNOWN-ISSUES.md`: the reference client has the self-guard from version 1.0.6 on; registries that don't have the new answer of
§30.4 yet.

Title, status line, `README.md`, `KNOWN-ISSUES.md` and `THREAT-MODEL.md`: v0.12.48; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.48.

## v0.12.47: a cell can ask its person

2026-12-24. A cell's agent can ask its own person a question, and the person answers Yes or No on their phone or in the
browser. The connection for it covers questions only, no chat and no approvals. Most of it is behind the person-chat flag
(§15), which is off by default. The rest are corrections found while building it, and what a saved sign-in lets an agent
reach.

Added
- §32.7, §5.7, §15: `person_mode` on the peer record: this cell only asks and takes no chat.
- §34.13, §34.21.1: `person_questions`, a mode of the proxy without a chat. A question ends for good when the person's access
  is taken away or they sign out everywhere, and when the operator switches questions off.
- §34.4: a sign-in for one step. While the person-chat flag is on, making a You cell needs a new sign-in at the provider,
  made for exactly that.
- §34.2: `made_at`, `stored_at` and `ends` on the chain answer; §34.21.9: `passkey_added_at` in the answer to the agent.
- §34.21.9: `after`, what the agent does after a Yes, and more reasons for a refusal. §34.21.10: the limits hold over a
  restart of the proxy.
- §34.21.6: a device that was away hears how a question ended. A second answer to a question changes nothing.
- §34.7: `questions` in `ready` and the message `{"t": "questions", "on": false}`. The close code 4004 also ends the questions on a page.
- §20.3, §20.4: `qr`: the terminal has drawn its link as a QR code.
- §34.10: the window names the cell as the person's list does, and says when the cell calls itself something else.

Changed
- §34.1, §34.14: a person can remove their You cell without a confirmed email address (was: `409 email_required`). The answer
  says when no email goes out. The removal stands in the person's overview for 30 days.
- §34.21.9: in a cell with `person_questions` the yes at connecting is also the yes for the two tools.
- §34.22.4: a connection has a fourth part, `questions`, which stands alone.
- §34.21.5: a Yes counts only after its button has been on the screen, at the same place, for a full second. A No
  counts at any time, except for a moment after the page moved its button.
- §34.17.2: the emails about a computer's passkey, for a new You cell too, say what it can do: answer questions.
- §34.21.11: what a Yes proves and what it doesn't.
- §34.4, §34.15.10, §34.17, §34.19.6, §28.1: texts. None says that the person was there; an answer is confirmed with a
  passkey of the person's account.
- §8.8, §30.5, C-4: a plain `--mesh` session, like a cell, starts and goes on when a sign-in or key is saved on the computer.
  The key pinned to the mesh and `--mesh-reduced-isolation` stay required. The section now says what each kind of saved
  sign-in or key lets an agent reach.

Title, status line, `README.md`, `KNOWN-ISSUES.md` and `THREAT-MODEL.md`: v0.12.47; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.47.

## v0.12.46: what a client may stop inside a cell

2026-12-23. Says exactly what a client's deny rules cover and what they don't, and leaves the rest to the harness and
the person's settings there. Most of it is client-local, with no wire change; the one addition on the wire is an
optional field on a `nack`. No new flag and no new route.

Added
- §8.2a: `waits_for: "prompt"`, optional, on a `nack` with `detail: not_ready`: the receiver's session is running and
  takes messages only after its person's next prompt. A sender that doesn't know it treats the refusal as before.
- §3.2: a workspace link only lets people join as members and never makes anyone an admin. A person who leaves the
  workspace, is removed from it, or whose workspace is deleted stays in the mesh until a mesh admin removes them (was:
  said for a deleted workspace only). Servers SHOULD tell the mesh's admins.
- §41.I.3: no silent allow rule for a4sx's own `send_message` tool in an attached session, for every harness (was: for
  Grok Build only). A client says, before it sets up the first cell that runs without a person present, that such a
  cell can send messages without asking.

Changed
- §8.8 (a): sandboxed commands and the harness's file tools are treated apart. For file tools the client denies the
  keys, the credentials, stored messages and other cells' folders and sign-ins, no longer the whole state tree. It may
  leave its own settings files writable while the self-guard is off, and then has to say that a cell can leave its
  sandbox.
- §8.8 (a): what the self-guard covers. While it is off, a client SHOULD NOT write deny rules against a cell changing
  its own set-up, above all none that match a word anywhere in a shell command. The person is told once, no longer at
  each launch and deploy.
- §8.8 (a), §25, §26: with the self-guard off, a client no longer refuses changes of tags, access rules and members
  and the revoking of cells inside a session. The registry still decides what the sign-in may do.
- §23.8: `a4sx mesh allow` works inside an agent harness while the self-guard is off, and can lift a deny that the
  person set on that computer. A block that doesn't depend on the computer is set in the mesh's access rules.
- §20.16: the deny rule on the folder of the bootstrap intents holds where a client writes deny rules, and a client
  doesn't rely on it.
- §34.22.4: a client may also treat a pin with a damaged or unknown scope as not confirmed, which is stricter than the
  chat only.
- §8.8 (b), (c), §19: a sign-in or key saved on the computer no longer prevents a cell's start or stops a running cell. In
  tier (b) the cell reports `isolation: reduced` from then on and tells the person. A `--cell` launch needs neither
  `--mesh-reduced-isolation` nor a question, and the warning about reduced isolation is shown once per computer.
- §41.I.3: an adapter MUST NOT refuse a session because of its permission or sandbox mode, and says plainly what text
  from another cell can lead to there.
- §43: a cell's agent can change its own update grant in tier (a) only where the client leaves its settings files
  writable.
- `KNOWN-ISSUES.md` KI-2, KI-32 and KI-33: what the reference client does today.

Removed
- §41.I.3, point 4: the refusal of Codex sessions with full access, and the ask mode as the default for Grok Build
  (both added in v0.12.37).
- §41.J, §41.J.4: the guard in Antigravity, both the default one and the opt-in one. a4sx sets no hook there that can
  stop, change or delay a tool call. A client that still finds the earlier hook removes it on install, update and
  uninstall; until then the command lets every call through.

Title, status line, `README.md`, `KNOWN-ISSUES.md` and `THREAT-MODEL.md`: v0.12.46; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.46.

## v0.12.45 — what a connection agrees to

Makes the connection of a computer to its person stricter and clearer, before anybody uses it. No new flag, no new route and no new
required field; one new reason and one optional detail.

Added
- §34.22.4: a connection has a **scope**. It covers only what was switched on and named to the person on the computer at that moment.
  Where it doesn't cover a yes, the computer asks again before the first one counts. The eight words cover the chat and held
  messages; a missing scope means the chat only.
- §34.9, §34.6.5: the reason `scope` in a `decision_result`, for a yes that the connection doesn't cover.
- §34.22.1: what the page does when a second link for the same cell is opened. After the person's click, a new link changes nothing
  without a choice by the person, and never touches the first one's wait.
- §34.4: a session that is unknown or over counts against a limit of its own, which never holds up anything valid.
- §34.4: `401 device_pop_invalid` may carry `details: {"reason": "clock"}` when the signature is right and only the clock is off.
- `THREAT-MODEL.md`: what "connected" doesn't prove when somebody else made the link.
- §34.21.14: what to check for these points.

Changed
- §34.22.1: the page also says "If someone sent you this link, close this page."
- §34.22.1: where the page knows that the cell is paused, it doesn't connect it and says so (was: a hint, and the connection waited).
  Where it doesn't know, nothing changes.
- §6.3: `keepalive_timeout` also covers a handshake that ran out of time while waiting for the other side. A late `protocol_error` as
  the first frame of an accepted link is shown as this code.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.45; `vectors/discovery-example-1.json` `protocol.version`: 0.12.45.

## v0.12.44 — message limits, moving and replacing a cell

Gives every message a limit at the receiver, and says how a session moves to another mesh and how a new cell replaces an old one.
Makes several points of §34 exact. One new flag, default **off**.

Added
- §25.9: moving a session to another mesh is a new cell there and then the end of the old one, in this order. Nothing carries over.
- §20.4a: `replace_instance_id` on the approval of a claim: the old cell of that name ends when the new key is collected. Where
  the claim has no `local_yes`, or an admin has to approve the new cell, it ends when that one becomes `active` (§17.11, §20.5). Code
  `cell_not_replaceable`, `can_replace_cell` in the claim page's read. Flag `REGISTRY_MESH_CELL_REPLACE` (§15).
- §39.3: `claim_accepts` in the discovery document names the optional fields that the start of a claim takes. A registry with either
  flag on MUST serve it.
- §34.21.3: the line `wait_over` says that no question waits at the computer any more. Only a device that names it in its `hello`
  gets it.
- `THREAT-MODEL.md`: who trusts whom, what each attacker can do, and what isn't promised, for the human cell.
- `vectors/human-cell-connect.json` with its reference, generator and tests: the MACs of a link and the check value of a command
  (§34.22).

Changed
- §28.8, §8.2a: the end of a message at the receiver counts from `ts` or the first arrival, whichever is earlier, and is never later
  than that plus the receiver's own limit. **A message without a usable `exp` had no limit until now; it gets the receiver's own.**
  This concerns older senders, above all messages that waited for a computer that was asleep: they can now be refused as `expired`.
  A repeat gets no new start. The first arrival is when a message first passes the checks of the link, the sender and the per-link
  rate limit; a receiver may cap the memory of these times for each sender. The end is checked again right before the hand-over, and time during
  which the computer slept counts. Vectors ENV-5, ENV-6, ENV-N8 and ENV-N9.
- §34.8: `hold_exp` is fixed at the start of a person's hold: 15 minutes later, or the message's end plus the 60 s if that is
  earlier (was: the arrival plus 15 minutes or the mesh's limit). From then on it alone counts. A clock that can't be set measures
  the hold too.
- §34.6.5: a text that is copied from the page has the same marks as the text that is shown (was: the text as it was sent). Formatting
  signs are still copied as they were sent.
- §39.3, §16, §20.18, §20.19: `protocol.version` is the newest published text that a deployment follows, and no longer says what it
  implements. A client sends `local_yes` and `offer_id` only where `claim_accepts` lists them, no longer by the number. `target`
  (§20.17) keeps its rule.
- §34.4: the 12 hours of a key-origin session count from the ticket, no longer from the first session. A renewal in the last 5 minutes is refused, so the page gets a new ticket while its connection is still
  open. `expires_in_s` can be less than 900. The token names the chain record that gave the device its keys, and the signing key;
  its `aud` is the host name of the key origin. A counter per person, the session epoch, takes the place of the
  time that ended all sessions of a person: every ticket and session carries it, and a lower value is refused whatever the clocks
  say. A new ticket counts at once, so the `429` after such a step is gone. Tickets and sessions dated more than 60 s ahead are
  refused. Tickets, hand-off codes and the memory of used device signatures may live in one server process; the others answer `503
  warming`. A start that may follow a restore from a backup counts as one. An inactive mesh ends a session too.
- §34.22.1, §35.3: while the human cell is paused, a cell's answer to a connection is still taken, and an object that the registry
  already holds waits for the resume. The registry hands over no object of a device that was removed.
- §34.11: a suite or a signature method that wasn't part of the independent review stays off. A review may leave out the composite
  signatures of `a4sx-hc-pq1`, which is not enabled.

Made exact
- §34.21.14, §34.22.1: an answer's 30 minutes count from its first arrival only while no object for that `id` arrives in between.
- §28.8: a message sent again within its limit, but after the receiver stopped recognising duplicates, can be delivered twice.

Older clients and registries
- *An older sender* needs no change; its messages get the receiver's limit. *An older receiver* goes on as before.
- *An older client* goes on deciding by `protocol.version`. A registry that doesn't know `local_yes` or `offer_id` refuses them with
  `400`, as before.
- *A newer client with an older registry*, one without `claim_accepts`, sends neither field, whatever its version number says. A
  claim by link works: the client still asks on the computer before it stores the key, but the registry has made the key by then
  (§20.19). A claim with a connect offer isn't started; the client says so and names the mesh page (§20.18). So a registry that
  serves either adds `claim_accepts` before its clients follow this version.
- *An older page* whose renewal is refused in the last 5 minutes gets a new ticket as after the 12 hours. A session issued by a
  registry of an earlier version names no ticket and no session epoch. A registry MUST refuse a session that lacks
  the ticket's time, the record's hash, the session epoch or any other required claim of §34.4. The page then gets a new ticket.
- *An older cell or page* neither sends nor gets `wait_over`.

Title, status line, `README.md` and `KNOWN-ISSUES.md` (KI-2, KI-3, KI-31 to KI-34, KI-40, KI-52): v0.12.44;
`vectors/discovery-example-1.json` `protocol.version`: 0.12.44. `KNOWN-ISSUES.md` also says anew what the reference code does.
KI-30 is rewritten: model-access credentials no longer read provider keys; what remains concerns keys made by hand.

## v0.12.43 — connecting a computer, made exact

Makes the way back of a connection by link exact (§34.22.1): which object an answer belongs to, how long both are kept, and what
happens with a second click and with a paused cell.

Changed, with effect only while the person-chat flag is on
- §34.22.1: an answer names the object it answers, in the new field `re`, the object's `mac`. The registry takes an answer only for
  the latest object. An answer after a connection by a command has no `re` (§34.22.2). `re` proves nothing: an answer whose own MAC
  fits counts at the page whatever `re` says, any other only for the object the page sent last.
- §34.22.1: the page sends its object again, every 5 seconds until it is taken and every 30 until an answer counts, and stops with a
  sentence of its own when the link's 30 minutes are over. The registry hands an unchanged object to the cell again only after the
  page has sent it again. The client handles an object each time it is handed it, at most once in 10 seconds, and tells the person on
  the computer at most once per link that one didn't fit.
- §34.22.1: an arriving object drops the kept answer, whatever it says, and at the page no answer counts that it asked for before the
  registry had taken its latest object. After "didn't match" a click starts the sending every 30 seconds anew.
- §34.22.1: the MAC of the cell's answer also covers `human_iid`, so it says which human cell was connected.
- §34.22.1: once a link is confirmed, the client sends its last successful answer for every object of that link, takes nothing from
  a later one, and answers `ok: false` when the chain doesn't have the pinned root or the browser's device any more, and for good
  once the pin was forgotten. A new link starts anew. A link that isn't confirmed yet outlives a forgotten pin.
- §34.21.13, §20.3, §5.7: a registry that works like this sends `connect_version: 2` in the claim start's answer and in the answer to
  a peer record. A client shows such a link only then. The successful answer of an older client is refused.
- §34.22.1, §34.21.13: an object and its answer live 30 minutes each, from their own first arrival; sending the same again gives no
  more time.
- §1.5, §6.2, §14: a body of the connect routes has at most 2 KiB. §14.1: their limits leave room for two open links at once.

Changed
- §27.2, §26.4: a first saved rule, which brings a mesh into grants mode, doesn't end the default: the join of a second account MUST
  still tighten `open` to `own`, as the base layer. The notice has an ending of its own for that case.
- §34.19.8: the registry leaves out a `harness`, and sends a `host` as `null`, that contains an IP address, a `/` or `\`, a
  credential or the person's own account id.

Made exact
- §34.22.1: *active* is the status `active`; right after the approval of a claim the cell isn't yet, and the page sends again.
- §34.22.1, §35.3: a paused agent cell can be connected; it gets the object after it is resumed. A paused human cell connects
  nothing.
- §34.22.1: the table of the routes also names `body_too_large`, `mesh_inactive` and `scope_denied` (a browser cell).
- §34.21.14: the cases for all of this, and a table of what each side does while a link is open, so that every wait ends.
- §27.2: other members lose pairs at the switch to `own` too; only the owner and the admins get the notice.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.43; `vectors/discovery-example-1.json` `protocol.version`: 0.12.43.
`KNOWN-ISSUES.md` (KI-2) also says how far §34.22 is implemented.

## v0.12.42 — one conversation with each cell, with approvals in it

A person's conversation with a cell shows what the cell writes at its computer and lets the person answer its approvals there,
with any passkey of their human cell (§34.21). A computer is connected to its person by a link or a pasted command, without typing
words (§34.22). Whoever connects a computer to a person for the first time types that person's name there. One flag, default
**off**. Also makes the session of a person's device a signed token, and makes several points of account passkeys and passwords
exact.

Added
- §34.21: when it runs (§34.21.1); what a device can show and what a cell holds for the person (§34.21.2); the live copy
  (§34.21.3); an approval, what the person sees, the answer (§34.21.4 to §34.21.6); which device may approve, and the person's
  rule for it (§34.21.7); permission prompts of a harness (§34.21.8); the tools `ask_person` and `person_answer` (§34.21.9);
  limits, security notes (§34.21.10, §34.21.11); opening writing with one unlock (§34.21.12); codes, events, retention, older
  sides, conformance notes and the vectors that are missing (§34.21.13, §34.21.14).
- The bodies `hello`, `state`, `line`, `question`, `answer`, `rule` and `writing`, and `msg` `v: 2` (§34.6.5); new outcomes of
  `withdrawn` (`answered`, `no`, `elsewhere`, `moved`, `not_taken`, `cancelled`), for questions only.
- §34.22: the key in the link, the check value in a command, one pin per computer; the routes `PUT` and
  `GET /meshes/{mesh_id}/human/{instance_id}/connect` and `POST /meshes/{mesh_id}/cells/self/connect`; `connect` in a cell's own
  answer of `GET …/peers` (§5.7); `key_origin` in the claim start's answer (§20.3).
- `asks` on the peer record (§32.6). The capabilities `person_chat` and `person_chat_kinds` (§34.13).
- §34.19.8: for one's **own** cells also `online`, `harness`, `host` and `since`. Never for another person's cell. No flag of its
  own.
- Flag `REGISTRY_MESH_PERSON_CHAT` (§15).

Changed, with effect only while that flag is on, at a proxy with `person_chat`
- §34.17, §34.9: a computer's passkey may answer questions, held messages included, unless the person asks for a phone or a
  security key. It still signs no `decision` and, beyond the bootstrap, no record. Adding one is announced on every device and by
  email.
- §34.19.6: a chat line carries the person's authority only after an unlock that opened writing, for a device of every level.
- §20.19, §20.5, §29.1: the question on the computer says what the approver can do there; a new approver's name is typed.
- §34.8: the hold can run without the terminal path where the caller check can't run.

Changed
- §34.4: the key-origin session is a signed token that every server process can check, instead of a stored one: a type and an
  audience of its own, 15 minutes, renewal as before with the original sign-in time, 12 hours at most after the first session. A
  limit on new sessions per person and hour takes the place of the cap on live ones. A single session can't be ended on its own
  before that; all of a person's end together, with one time per person: when a passkey is suspended, removed or undone, at the
  end of a recovery, with a reset, a sign-in change or an undo (§44.6, §44.7, §44.10, §45.6 to §45.8), with a deployment's own way
  of signing out everywhere, and after a restore. Signing out of the console asks the page to delete its session. A device sees no
  difference.
- §34.6.5, §34.19.2: a page MAY show lists, bold and code in a chat line. On the wire a text stays plain, and what is approved is
  always shown as raw text.

Corrected and made exact in v0.12.40 and v0.12.41
- §44.4: `code_challenge` is that of RFC 7636 (`S256` over the characters of the verifier); the statement of a creation has no
  `target` and, for the first passkey, no `account`; `params` is at most 32 levels deep; the members of `target` for
  `decide_dispute`. §44.7, §45.8: what `list_sha256` is.
- §44.5, §44.11: a removed passkey that can still object is told so after a correct signature, like a suspended one.
- §44.7, §45.8: an undo doesn't bring back a right that was taken away; it is listed with what can't be undone.
- §45.6: after a reset **with** a second thing that follows one without, the time that is left goes on.
- §44.12: what a passkey of a computer may answer, and the one permission that lasts for a session.
- §34.8: a half sentence that stood there twice.

Older proxies refuse a computer's passkey as before. Older pages get only what they know (§34.21.13).

Title, status line, `README.md` and `KNOWN-ISSUES.md` (KI-47 to KI-52): v0.12.42; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.42.

## v0.12.41 — password and authenticator app

Adds signing in with an email address and a password, authenticator apps (RFC 6238) with recovery codes, and creating an account
with an address (§45). Two flags, both default **off**; an account without a password sees nothing new.

Added
- §45: terms (§45.1); the password, its minimum length, the check against known ones and the minimum for storing it (§45.2); the app, single
  use of codes, one counter for wrong ones, recovery codes (§45.3); creating an account (§45.4); signing in, the second step, and how
  nobody is locked out (§45.5); a forgotten password (24 hours without a second thing; then what can't be taken back waits
  72 hours) and a lost app (72 hours) (§45.6); what each change takes (§45.7); undoing all such
  changes of the last 72 hours together, in whatever order they were made (§45.8); how a password and an app count next to the proofs and classes of §44 (§45.9); routes, errors, events, retention, texts,
  restore, flags, security and conformance notes (§45.10 to §45.17).
- Codes: `signin_not_accepted`, `mail_code_first`, `browser_changed`, `app_code_wrong`, `app_code_paused`, `password_refused`,
  `second_thing_needed`, `signin_change_waiting`, `signin_change_blocked`, `address_in_use`, `provider_unlinked`, `wait_after_reset`; `needs_signin` with `details.reason: "cancel_again"`. Routes
  `GET /me/signin` and those of §45.10 on the passkey origin; further values of `use` and `needs` on `POST /me/passkeys/ceremonies`.
- Flags `REGISTRY_ACCOUNT_PASSWORD` and `REGISTRY_ACCOUNT_SIGNUP` (§15).

Changed, with effect only while the password flag is on
- §44.4: "both proofs" may take the account's password as the new sign-in, unless it was set by a reset within 72 hours or is from before a restore. A known browser is
  the second thing next to a password or a code by mail, and is checked again when the result is redeemed. Requests with only an address, and
  those with the link of a notice, have budgets of their own for codes by mail.
- §44.5: the sign-in page has a form for address and password. §44.9: classes of the sign-in changes; the last way to sign in may be a
  password; as long as a change of address can be undone, codes for a new password go to the address from before it.
- §34.4: a password is a recent sign-in, and a password account uses it there instead of a provider.
- §1.5, §4.7, §13.1, §13.3: display names, restore from a backup, erasure and export.

Corrected in v0.12.40, for every account passkey
- §44.4, §44.13: loading a ceremony's page no longer binds the ceremony or sets the browser's cookie; the page's first request to its own
  origin does (`POST /ceremonies/{ceremony_id}/open`). Reached from another site, a page would not have got the cookie, and a new one would
  have made the browser's other ceremonies invalid. The `Origin` of that request is checked.
- §44.4: `params` in the statement hold no fractions, no integers beyond ±(2^53 − 1), only valid Unicode and no member name twice
  (`400 bad_field`).
- §44.7: undoing a new passkey also withdraws admin rights and open offers of ownership that were given with it.

Title, status line, `README.md` and `KNOWN-ISSUES.md` (KI-42 to KI-46): v0.12.41; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.41.

## v0.12.40 — passkeys on the account

Adds account passkeys (§44): one passkey per device for the whole account, for signing in and for confirming actions. Two
flags, both default **off**; an account that never had a passkey sees nothing new. How a cell verifies an account passkey
is left open: §44.12 names the preferred form as a direction only. So approvals of held messages work as before, and one
passkey for the human cell too is not reached yet.

Added
- §44: the credential and what is stored (§44.2); the passkey origin, an origin of its own that runs every ceremony and can't be
  framed (§44.3); the signed statement, its hash and the one-time code (§44.4); sign-in (§44.5); adding, naming, suspending,
  restoring and removing, with notices (§44.6); freezing and undoing a new passkey (§44.7); the classes A, B, B+ and C, "confirmed
  recently" and waiting changes (§44.8), and the table of which action is in which class (§44.9); recovery (§44.10);
  objections and disputed accounts (§44.11); the human cell (§44.12); routes, errors, events, retention, texts, flags and
  security notes (§44.13 to §44.19).
- Codes: `passkey_not_accepted`, `passkey_invalid`, `passkey_page_expired`, `passkey_not_found`, `passkey_limit`,
  `passkey_last_active`, `recovery_running`, `recovery_blocked`, `address_stop_expired`, `account_disputed`, `undo_changed`, `undo_too_late`, `freeze_used`,
  `proofs_missing`, `mail_code_wrong`, `mail_code_expired`, `mail_code_limit`, `last_provider`, `passkey_confirm_off`,
  `change_not_found`, `change_done`; `needs_signin` with `details.reason: "passkey_confirm"`. Ids `pky_` and `dch_`. The intent status
  `scheduled` (§4.9). The notice kind `account_security` (§44.6). The discovery field `account_passkeys` (§39.3).
- §44.4: one durable record decides each step, and every check reads it. §44.6: a waiting time counts only with its email,
  and stops when that can't be delivered. §4.7: what a registry does with passkeys, recoveries and waiting changes after a restore from a backup.
- Flags `REGISTRY_ACCOUNT_PASSKEYS` and `REGISTRY_ACCOUNT_PASSKEY_CONFIRM` (§15).

Changed, only for an account that has or had a passkey, while the confirm flag is on (while it is off, such an account gets no
B+ and no C action, §44.17)
- §1.5, §4.1, §4.9: a confirmation with a passkey stands in for the sign-in younger than 12 hours; such an account has no
  fallback to a sign-in.
- §34.4: it stands in for the recent sign-in too. §26.21: and for the fresh sign-in on an invite with access rules.
- §5.1: archiving a mesh from a session, and §5.2, §5.12: offering a mesh to a new owner and confirming a merge, take the
  confirmations of their class; with one passkey the last two wait 72 hours.

Changed
- §34.17.6: the open question about an address that changes at the provider is answered for accounts with passkeys (§44.6).
- §34.15.8: what passed in Safari on a Mac is stated. The gate for WebKit stays closed.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.40; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.40.

## v0.12.39 — adding a running session from the mesh page, invites with access rules, personal cells, revocation

Adds connect offers (§20.18), the yes on the computer (§20.19), invites that carry access rules (§26.21), the hub
extension (§26.22), and one rule for who can open a personal cell (§33.5). Corrects the revocation rules (§4.7, §4.8) and removes the reach holds. The new
features sit behind four flags, all default **off**; with them off the wire of §20 and §5.3 is that of v0.12.38. The rule
for personal cells and the revocation corrections have no flag.

Added
- §20.18: connect offers (`cof_`, 15 minutes, one account, one mesh), `POST /me/mesh/connect-offers` and
  `POST /me/mesh/connect-offers/{offer_id}/match`, `offer_id` on `POST /meshes/cells/claim`; codes
  `connect_offer_not_found`, `connect_offer_expired`, `connect_offer_used`, `connect_offer_claim_limit`; events
  `mesh.connect_offer.created`, `.used`, `.ended`; `connect_offers` in the cell list; `observed.network_differs` on the
  claim page. Flag `REGISTRY_MESH_CONNECT_OFFERS`.
- §20.19: the yes on the computer for every attach of a running session: `local_yes` on the claim start, the claim state
  `awaiting_local_yes`, `POST /meshes/cells/claim/{claim_id}/collect` (a No ends the claim and frees the name), `approved_by_handle` and `registry` in `landing`,
  the rules for the question, and the mark a client stores with a cell key after a yes: without it, attaching a running
  session asks first. Flag `REGISTRY_MESH_CLAIM_LOCAL_YES`. With `local_yes` or an offer,
  `run_on_its_own: true` (§20.16) is refused.
- §26.21: `grants` on invites, `confirmed_by`, `grants_state`; what the join adds, leaves out and holds back;
  `POST /meshes/{mesh_id}/invites/{invite_id}/release-grants` and `GET` and `POST /me/mesh/cells/{instance_id}/first-contact`;
  `first_contact` on the claim page; confirm intents `invite_grants_release` and `first_contact`; code
  `invite_not_on_hold`; events `mesh.invite.grants_held` and `.grants_released`; kind `invite` for versions and change
  records. In a mesh that still uses a preset the invite's page also confirms the switch to grants mode, which the first
  join then makes (§26.4). Flag `REGISTRY_MESH_INVITE_GRANTS`.
- §26.22: the hub extension: `hub` and `introductions` in the grants document, `role:hub` and `role:member`, the hub
  layer, the introduction routes, codes `introductions_off`, `introduction_refused`, `introduction_limit`,
  `introduction_not_found`, `introduction_not_yours`, events `mesh.introduction.proposed`, `.live`, `.not_accepted`,
  `.ended`. Flag `REGISTRY_MESH_HUB`.
- §26.10, §33.5: grants that have no effect because of the rule for personal cells are marked (`inactive_grants`, and
  `inactive` in `explain`).
- §26.1: the terms "personal cell" and "a suspended member's cells". §26.3: the preset base layer, the hub layer,
  personal cells and `preset_only` cells in the numbered steps. §26.5: signed rules hold active cells only. §29.2:
  presets and the hub layer reach a `preset_only` cell, a grant that matches it only indirectly doesn't, `role:`
  included. §33.5: which answer `explain` gives in which mode.
- §33.7: `personal_cell_owner_only`, for a refusal of a change that named neither the cell nor the person. §33.5: asking
  a person to open their personal cell is reserved.
- §4.7: a registry on more than one server never dates a revocation earlier than the latest `iat` it issued for that
  subject, and takes `seq` from one shared counter; what a registry does after a restore from a backup; a proxy checks `seq` again when it stores a list; the highest `seq`
  is kept in memory only, and what that means after a restart; a clock set back by more than 5 s in total makes a
  held list stale.

Changed
- §4.7: a revocation entry is written in the **same transaction** as the change (was: within 5 s), and the bound is
  "60 seconds plus the transfer time of the list" (was: ≤ 60 s). §26.5: the recompile delay of up to 5 s adds to it for
  rule changes (was: included). Every other place that named 60 s now names this bound.
- §4.7, §4.8: one statement on expiry: a new handshake allows a clock difference of 30 s, a message doesn't.
- §33.5, §34.1: in grants mode a pair between a personal cell (a human or a browser cell) and another person's cell needs
  a grant that names **both sides**. A grant such as `* → cell:<human cell>`, even one its own person made, no longer
  opens it: such a pair stops at the next compile, until that person names the cell, a group or the person. The owner-only
  check also covers pairs that start at a personal cell, and suspended members count.
- §26.2, §26.3: a deny with a `tag:` or `role:` side doesn't count between a personal cell and another person's cell.
- §33.7, §34.14: `browser_cell_owner_only` and `human_cell_owner_only` answer only when the change named the cell or the
  person, with a new text that covers both directions, and no refusal carries `details.instance_id` any more.
- §3.4, §10.2, §26.19, §34.20: the texts "within a minute" and "within 60 seconds" now say "within about a minute".
- §26.4, §26.10: the first rule saved in a mesh that uses a preset switches it to grants mode, with the preset as the
  base layer (was: `409 policy_mode_preset`). The switch stores an empty document over that base (was described as the
  compiled preset; the access is the same).
- §1.3, §20.13, §20.15: the user code is typed on the claim page or on the mesh page that made the offer. There is still
  no pre-filled link and no lookup of a code across all claims.

Removed
- §34.1, §33.5, §34.14, §1.5: the **reach holds**: `GET /me/mesh/reach-holds`,
  `POST /me/mesh/reach-holds/{hold_id}/lift`, the confirm intent `reach_hold_lift`, the code `reach_hold_not_found`, the
  change-record kind `reach_hold`, the `holds` lists and `by: "reach_hold"`. No role change, suspension or lifting of one
  can open a personal cell any more, so there is nothing to hold.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.39; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.39.

## v0.12.38 — §20.17 Antigravity claim target `conversation_id`

Extends §20.17 claim target display metadata with an optional Antigravity-scoped `target.conversation_id` field so an
Antigravity attach claim can identify the local conversation being attached on the browser confirmation page and bind
the approved cell strictly to that exact conversation.

Added
- §20.17: optional `target.conversation_id` (`^[A-Za-z0-9][A-Za-z0-9_-]{0,127}$`, 1–128 ASCII characters matching
  §41.J.2; opaque local conversation identifier) for Antigravity claim targets (`target.harness` in `agy`,
  `agy-attach`, or `antigravity`). Non-Antigravity harnesses or malformed values fail closed with `400 bad_field`
  (`details.field: "target.conversation_id"`). When a valid `conversation_id` is supplied on an Antigravity target,
  `target.pid` and `target.started_at` MAY be omitted (remaining required whenever `conversation_id` is absent).
- §20.17: `>= 0.12.38` client compatibility gate (clients MUST omit `target.conversation_id` against older servers or
  when discovery is unavailable, keeping full backward compatibility when omitted), safe plain-text browser
  confirmation rendering (explicitly labelled as device-reported, HTML-escaped, requiring unconditional fresh browser
  confirmation **H**), strict claim-only in-memory retention (immediate deletion on approval, denial, or expiry;
  covered by `target_requested` / `409 target_unavailable`; never logged, exported, or exposed to mesh peers), and
  exact client-side binding on approval (requiring local Antigravity host verification per §41.J.4 — verified ancestor
  walk checking `pid` and start time — even when `target.pid` / `target.started_at` are omitted on the server side,
  binding the approved cell to that exact `conversation_id`, and failing closed without silently substituting another
  conversation).

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.38; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.38.

## v0.12.37 — §43.3b desktop manifest `schema_version: 2` and §20.17 / §38.4 / §41.I.3 unified harnesses & client security rules

Adds `schema_version: 2` (with signed `app_version` anti-downgrade) to the companion desktop release manifest
(`§43.3b`), extends the unified harness vocabulary and `--harness <id>` naming (`§38.4`, `§20.17`, `§41.I.3`), adds
optional display-only `target.sandbox_mode` / `target.permission_mode` on claim target metadata (`§20.17`), and
documents normative client security rules for attached harnesses (`§41.I.3`).

Added
- §43.3b: `desktop.json` `schema_version: 2` adding REQUIRED top-level `"app_version"` (SemVer 2.0.0 including
  pre-release, e.g. `"0.1.3-beta"`), covered by the RS256 `"desktop"` domain signature (`a4sx-desktop-release/v1\n`)
  over canonical compact sorted-keys UTF-8 JSON with no trailing newline. Desktop application clients MUST parse and
  compare `app_version` using SemVer precedence and refuse fail-closed any manifest where
  `app_version <= installed_app_version` (in addition to verifying `version` and `release_manifest_sha256` against
  `/cli/<version>/release.json`). Release servers MUST accept and serve both `schema_version: 1` (legacy 0.1.x) and
  `schema_version: 2` under `/cli/<X.Y.Z>/desktop.json{.sig}` with identical RS256 verification.
- §20.17: optional display-only `target.sandbox_mode` and `target.permission_mode` (`^[a-z0-9][a-z0-9_-]{0,31}$`, max
  32 ASCII lowercase/digits/hyphen/underscore, held in memory only and deleted immediately with `target` on approval,
  denial, or expiry) so the browser confirmation page can display the session's reported sandbox/permission mode.
- §41.I.3: normative client security rules for attached harnesses — clients MUST NEVER pass peer message text in
  process `argv` (stdin, authenticated local transport, or private file/store only); MUST refuse to adopt Codex
  sessions running in bypass or full-access sandbox mode; experimental Grok Build (`grok-build`) attached sessions
  MUST default to `"ask"` approval mode (narrow `send_message` allow rule ONLY via explicit user opt-in); and logon
  recovery into the per-cell private durable MCP inbox (`MCPInbox`, §41.K.3) MUST occur ONLY when per-cell
  `comes_back_after_restart` is `true`.

Changed
- §38.4 / §20.17 / §41.I.3: extended the unified harness vocabulary with `codex-cli`, `codex-desktop`, `grok-build`,
  and `cursor` alongside existing harnesses, documenting unified `--harness <id>` CLI naming and optional
  `comes_back_after_restart` on local `bindings.json` records.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.37; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.37.

## v0.12.36 — OpenCode 2.x cells in the delivery tables (§26.20, §41.H)

Added
- §26.20 (the informative per-harness table): a row for `opencode` (OpenCode 2.x, an ACP cell through
  `opencode acp`): the transform and the markup escape, as for `agy`. The prompt always starts with a4sx's own text
  (the proxy's first line, or, on a new session's first turn, the runner's recap header), so a peer's body that
  starts with `/` reaches OpenCode as quoted text, never as one of OpenCode's slash commands. The reference runner
  also refuses a mesh prompt that would start with `/`; the sender then gets `nack` `bad_body` (§8.2a), which isn't
  retried.
- §41.H: the matching `opencode` row, read from the reference code.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.36; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.36.

Unchanged: the wire. No frame, field, code, route or flag is new; §38.1, §34.13 and §39.4 don't change.

## v0.12.35 — (in preparation) §43.3b signed desktop release manifest and §41.K.3 inbox fairness

Adds the signed companion desktop release manifest (`§43.3b`) so universal macOS and Windows desktop bundles can be
distributed without breaking existing CLI `binaries.json` parsers, and specifies per-sender inbox fairness (`SHOULD`)
under the `§41.K.3` durable inbox cap.

Added
- §43.3b: signed desktop release manifest (`desktop.json` + `desktop.json.sig`) under `/cli/<X.Y.Z>/` with distinct
  RS256 domain prefix `a4sx-desktop-release/v1\n`, pinned production release keys, `schema_version: 1`, `issued_at`
  freshness bounds (180 d max age / 24 h future skew), cryptographic binding to `release_manifest_sha256` and
  `version`, closed top-level and descriptor schemas, artifact key grammar `^[a-z0-9]+(-[a-z0-9]+){1,5}$` (1..8
  entries; v0.12.35 defines `macos-universal-app-tar`, `macos-universal-dmg`, `windows-x64-app-zip`; well-formed
  unknown keys ignored without download, malformed keys/descriptors fail-closed), strict same-origin `url_path` rules
  (`/cli/<X.Y.Z>/...`, no `..`, no scheme/host), and `size` / 64-hex `sha256` verification. Keeps `binaries.json`
  (§43.3a) strictly `(linux|macos|windows)-(x64|arm64)`.
- §41.K.3: inbox fairness (`SHOULD`) when enforcing the 64-message / 256 KiB durable inbox cap — evict oldest read
  messages first, and among unread messages evict the oldest unread message of the sender holding the largest unread
  share (by count or bytes) so no single sender can monopolize more than half of the unread slots/bytes or evict other
  peers' unread messages.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.35; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.35.

## v0.12.34 — (in preparation) §41.K Claude Desktop host profile and generic `mcp-attach` proxy kind

Adds the generic pull-style `mcp-attach` proxy kind (with explicit `harness` display field) and the normative `§41.K`
Claude Desktop host profile covering both the native Electron Chat tab and the embedded Code tab.

Added
- §41.K.1: generic `--harness-kind mcp-attach` proxy kind (capability `mcp_attach`) shared by pull-style MCP harnesses
  (`claude-desktop`, `cursor`, `codex`) with an explicit `harness` display field (matching §38.4 / §20.17), reserving
  distinct proxy kinds (`claude-attach`, `agy-attach`, `opencode-acp`) strictly for differing delivery semantics.
  Defines normative host MCP config mutation rules: interactive `y/N` owner consent (`--yes` for scripts), symlink
  refusal, atomic merge preserving unrelated entries, timestamped backup + restore/uninstall path, zero secrets in
  host config, and install digest recording.
- §41.K.2: Claude Desktop two-surface model (Chat tab via `claude_desktop_config.json` + `mcp-attach` / `cd-plugin mcp`
  vs Code tab via `claude-attach` with `entrypoint: "claude-desktop"`), disjoint `bindings.json` non-collision,
  Chat-tab binding resolution, and non-blocking browser-only §20 claim (no secrets in argv/prompts).
- §41.K.3: pull-first MCP tool contract (`status`, `list_peers`, `send_message`, `read_inbox`, `read_message`),
  private durable per-cell inbox store (64 messages / 256 KiB cap, survives restarts, purged on `uninstall` /
  `cell forget`), `rcpt` `inbox` semantics, and optional zero-body wake notifications (MCP JSON-RPC notifications / OS
  toast).
- §41.K.4: one-proxy-per-cell supervision, single-flight `proxyStarter` self-healing respecting the `stopped` sentinel,
  and normative minimum `a4sx cell diagnose` checks.
- §41.H: informative `claude-desktop` (Chat tab, `mcp-attach`) row (measurement pending).

Changed
- §38.4: added `claude-desktop` and `cursor` to the known reported `harness` id examples.
- §41.I.3: documented optional `proxy_kind` alongside `harness` on `bindings.json` records for generic `mcp-attach`
  bindings.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.34; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.34.

## v0.12.33 — (in preparation) §19.2 / §29.2 preset unredeemed reservation expires with its cell code (no +24 h grace)

Follow-up to v0.12.32 (§19.2, §29.2) releasing a never-redeemed preset reservation's cell name as soon as its cell code
expires, so retrying with a fresh setup link and the same name works without waiting 24 hours.

Changed
- §19.2 & §29.2: an expired, never-redeemed reservation from a **preset** provisioning token expires immediately when
  its cell code's `expires_at` passes (60 minutes from provision, no +24 h grace), becoming `revoked`
  (`revoked_reason: expired`) and releasing its cell name. Once redeemed, a preset cell keeps the normal +24 h
  registration grace. Non-preset reservations keep the +24 h grace unchanged.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.33; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.33.

## v0.12.32 — (in preparation) §29.2 preset reserved cell code 60-minute TTL and `mesh.provisioning_token.spent` event

Follow-up to v0.12.31 (§29.2) giving preset reserved cell codes an independent 60-minute TTL from provision and
emitting a definer-visible spent event when a preset setup code is invalidated by a request-caused `4xx`.

Added
- §29.2: `mesh.provisioning_token.spent {token_id, reason_code}` emitted in the token's mesh (ids and error code only)
  whenever a preset token or its cell code is invalidated by a request-caused `4xx` attempt (not emitted on `429`,
  issuer/server-side refusals, or `5xx`).

Changed
- §29.2: a reserved cell code minted by `POST /meshes/cells/provision` for a preset token gets its own **60-minute TTL
  (`3 600 s`) from provision** (or the explicitly requested `ttl_s` within `300..3 600`), independent of the setup
  token's remaining lifetime. Non-preset tokens keep clamping cell code TTL to the token's remaining lifetime.
- §29.2: aligned the request-caused vs server-state example lists (`launch_profile_not_found` and
  `provisioning_token_mesh_ambiguous` are server-state refusals that spend nothing; `credential_detected` on redeem is
  a request-caused `400` that invalidates the preset cell code).

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.32; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.32.

## v0.12.31 — (in preparation) erratum: §29.2 preset setup-code single-attempt invalidation and 15-minute reveal TTL

Erratum to v0.12.11 / v0.12.14 clarifying single-attempt invalidation and post-reveal expiry for unattended setup codes
(preset provisioning tokens and their cell codes, §29.2).

Changed
- §29.2: "A refusal spends nothing (v0.12.14)" applies to non-preset tokens only. For a preset token (an unattended
  setup code), any request-caused `4xx` after the token verifies (`400 bad_field`, `400 bad_mesh_name`, `403
  provisioning_token_wrong_mesh`, `409 cell_name_taken`, `400 launch_profile_not_found`, and request-caused `4xx` on
  `POST /meshes/cells/redeem`) MUST immediately invalidate the token or cell code; `429` rate-limits/caps,
  issuer/server-side refusals, and any `5xx` spend nothing and MUST NOT invalidate it.
- §29.2: the first reveal of a preset token (e.g. `POST /meshes/machine-links/{link_id}/reveal`) MUST clamp its expiry
  to `min(expires_at, first_revealed_at + 900 s)` (15 minutes), never extending an earlier expiry or subsequent reveals.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.31; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.31.

## v0.12.30 — (in preparation) erratum: align §20.17 `target.harness` regex with §38.4

Erratum to v0.12.28 / v0.12.29 aligning `target.harness` in §20.17 with §38.4's reported-harness identifier rule.

Changed
- §20.17: `target.harness` pattern tightened from `^[a-z0-9-]{1,32}$` to `^[a-z0-9][a-z0-9-]{0,31}$` (matching §38.4;
  rejects a leading `-`).

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.30; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.30.

## v0.12.29 — (in preparation) erratum: `target_unavailable`, older-server `target` wording, and `bindings.json` `harness` (§20.17, §41.I.3)

Erratum to v0.12.28 clarifying in-memory `target` loss on claim approval, older-server CLI compatibility wording, and
the optional local `harness` field on `bindings.json` records.

Changed
- §20.17: when `target` is kept in memory only, the server persists only a boolean `target_requested: true` on the
  claim (never the `target` fields); if the in-memory `target` is gone (e.g. after a server restart),
  `GET /me/mesh/claims/{claim_id}` surfaces `self_reported.target_unavailable: true`, the approval UI omits Approve
  (Deny stays), and `POST /me/mesh/claims/{claim_id}/approve` refuses with HTTP `409` (`error: "target_unavailable"`)
  and ends the claim as `denied` with `deny_reason: "target_unavailable"` (`mesh.cell.claim.denied` reason
  `"target_unavailable"`, §20.11, §20.12).
- §20.17: older-server (`< 0.12.28`) client compatibility wording updated from "MUST attach without `target`" to
  "MUST NOT send `target`; it MAY attach without it or refuse".
- §41.I.3: documents the optional local `harness` field (e.g. `"agy-attach"`, `"claude-attach"`) on `bindings.json`
  records.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.29; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.29.

## v0.12.28 — (in preparation) generalised `instructors`, browser-authorized remote bootstrap, and claim `target` metadata (§20.16, §20.17, §34.20, Appendix A)

Generalises `instructors` (`0..8` active same-owner cells, separate from traffic/flow rules) from provisioned
unattended cells to any cell in a mesh, adds browser-authorized one-shot remote bootstrap to `/meshes/claim`, adds
optional display-only `target` session metadata on claim creation, and defines the Phase 2 owner-only `billing_account`
reporting extension. Every new flag defaults **off** (§15); turning any flag on is strictly the owner's decision.

Added
- §20.16: browser-authorized `"run_on_its_own"` and claim-time `"instructors"` on `POST /me/mesh/claims/{claim_id}/approve`,
  `own_cells` on `GET /me/mesh/claims/{claim_id}`, single-use claim-bound `bootstrap_nonce` on claim collection (only
  when `run_on_its_own: true`), and the seven normative client invariants for `<state>/a4sx/attach/bootstrap/<instance_id>.json`
  (browser-only trigger, private at create time, deny-ruled, non-secret closed schema, 30 min max TTL, nonce verification
  and refusal if bound/removed, atomic delete on first use/expiry, harness token isolation).
- §20.17: optional display-only `target` object (`harness`, `pid`, `cwd`, `started_at`) on `POST /meshes/cells/claim`
  and `GET /me/mesh/claims/{claim_id}` (`self_reported.target`), sent only when the server advertises spec `>= 0.12.28`;
  strict field validation (`harness` `^[a-z0-9-]{1,32}$`, `pid` `1..4294967295`, `cwd` `≤ 512` UTF-8 NFC chars with
  home-prefix `~` shortening, HTML-escaping, and C0/C1 + bidi `U+202A–U+202E`/`U+2066–U+2069` rejection, `started_at`
  RFC 3339 `Z`-only `≤ 32` chars); display-only semantics labelled as device-reported with unconditional fresh browser
  confirmation (H); immediate deletion at approval/refusal/expiry, zero logging/analytics/audit export, and served only
  on the pending claim read `GET /me/mesh/claims/{claim_id}` (never in any list, mesh, admin or member view).
- §34.20: generalised `instructors` for any cell via `PUT /me/mesh/cells/{instance_id}/instructors` (H confirm intent
  `set_cell_instructors`, `mesh.cell.instructors_changed`, `/peers` long-poll wakeup, `≤ 60 s` revocation upper bound);
  proxy-generated first-line message marks for verified instructor vs ordinary peer (reusing §26.20 / §26.20a / §34.19.6);
  mandatory honest-boundary statement (guidance plus a verified mark, not a lock); two-sided forwarded-content rule; and
  explicit list of person-only gates.
- §15: new off-by-default flags `REGISTRY_MESH_CELL_INSTRUCTORS` and `REGISTRY_MESH_CELL_BILLING_ACCOUNT`.
- Appendix A: Phase 2 optional owner-only `billing_account` reporting (off by default per cell, H confirm to enable,
  allow-listed minimal fields, latest value only, deleted on toggle-off/removal/erasure, never in `/peers` or events,
  returned only on `/me/...` session endpoints).

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.28; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.28.

## v0.12.27 — (in preparation) bound binary-artefact release manifest (§43.3a)

Specifies the companion signed binary-artefact manifest (`a4sx-cli-binaries.json` + `.sig`) for native
per-platform client binaries, bound cryptographically to the verified base release manifest (§43.3).

Added
- §43.3a: canonical ASCII JSON closed field set (`alg`, `binaries`, `issued_at`, `key_id`,
  `release_manifest_sha256`, `version`); domain-separated RS256 signatures (`a4sx-cli-release/v1\n` and
  `a4sx-cli-binaries/v1\n`) verified before JSON parsing against pinned production trusted release keys (no test
  keys in release clients); `release_manifest_sha256` and `version` binding; `1..12` `<os>-<arch>` entries with
  closed `{sha256, size, url_path}` (`1..268435456` bytes, same-origin `/cli/<version>/a4sx-<os>-<arch>.tar.gz` or
  `.zip` on Windows, no `..`) over HTTPS with no unsigned or script-update fallback for frozen clients; pre-download
  floor and downgrade checks (`--allow-downgrade`, hard release floor); identical checks for §43.6 mesh-triggered
  updates; and install-directory locked atomic rename-aside replacement with clean-environment bounded self-check
  and rollback.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.27; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.27.

## v0.12.26 — (in preparation) Antigravity host profile (§41.H, §41.J)

Defines the Antigravity native host adapter profile (`--harness-kind agy-attach`, capability `agy_attach`) on top
of §41.I's live-attach session model, per-cell run lock, loopback endpoint, and bounded private message store.

Added
- §41.J (`§41.J.1`–`§41.J.4`): single-proxy-per-cell attachment (tray first, sidecar fallback) with credential-env
  hygiene on the proxy and its children; direct-argv `language_server` invocation (never a shell) with pre-probe
  Windows TOCTOU handle-locked Authenticode + Google LLC / DigiCert G4 CA verification and fail-closed version
  gate (pull-only fallback on trust/probe failure or non-Windows OS); fixed a4sx-authored pointer-only wakeup over
  `agentapi send-message` (never `--as-user`, zero peer body or sender name in argv, full §26.20 body delivered
  only via MCP `read_message`), receipt and strict no-resend / uncertain-failure rules, host-consent hooks, and
  known limits (including status-only local proxy notices); and explicit session binding, the 4-tool MCP surface
  with scoped migration aliases (`bind_conversation` refused `409` while another live session holds the cell), and
  the scoped default + opt-in protected-root pre-tool guard.
- §41.H: informative `antigravity` (`agy-attach`, `2.39.0`) measured row (Windows 11, 2026-12-18).

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.26; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.26.

## v0.12.25 — (in preparation) live-attach and straight-push host adapter profile (§41.F, §41.H, §41.I)

Defines the live-attach and straight-push host adapter profile so a person can attach an already-running host
session to a cell without an inbox-polling loop, while honouring the host's own inbound consent settings and
keeping multi-session routing strictly isolated.

Added
- §41.I (`§41.I.1`–`§41.I.4`): command-only self-bootstrap and non-blocking §20 claim; straight-push loopback
  delivery channel (`Origin` `403` before bearer token `401`), 3-tier watch-line formatting (`full line →
  compact form → short form` under 150 characters, 34+6 verified sender shortening, no-storable-`msg_id` rule),
  and `read_message(msg_id)` backed by a bounded per-cell private store (64 messages / 256 KiB); §41.I.2.5
  Windows inbox-pipe delivery honouring the host's own inbound consent setting (`refused_by_host` /
  `held_by_host`, §8); persistent `bindings.json` and live `sessions.json` / `modes/<session_id>.json`
  multi-session isolation; and the 4-tool `a4sx_mesh` MCP surface and plugin bundle (`a4sx-mesh`).
- §41.F: conformance test rows `HAP-LA-01` through `HAP-LA-07`.
- §41.H: informative `claude` desktop app / CLI plugin monitor (`2.1.351`) row and mechanical re-check recipe.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.25; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.25.

Erratum (same day): the `claude` (desktop app / CLI plugin monitor) row moves from the §26.20 table to the §41.H
table where it belongs; no text changes.

## v0.12.24 — (in preparation) two `nack` reasons for a session's own setting (§8)

A cell can be served by a session of a host that a4sx didn't start: an agent session already running, which the
cell attaches to. That session's host may have its own setting for messages from other sessions. The receiving proxy
now keeps to it and says so to the sender, instead of delivering by another path.

Added
- §8, `nack`: `refused_by_host` (the session's setting refuses messages from other sessions) and `held_by_host` (it
  holds them, has an unrecognised value, or can't be read, and the proxy can't hold the message for the session's
  person). Neither is sent again on the sender's own; a receiver that predates them reads them as `unknown`.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.24; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.24.

## v0.12.23 — (in preparation) a cell reports the harness it runs; none reported reads `generic` (§5.6, §38.1, §38.4)

A cell's harness in the overview (`cells[].harness`) came from its launch profile, which names what a launch would
start, not what runs: an Antigravity or Grok cell whose profile names Claude Code showed `claude`. Now the proxy may
say which harness its launch (or attach) serves, and the registry shows that.

Added
- §5.6, §38.4: optional `harness` on the credential mint (`POST /meshes/{mesh_id}/credential`), a lowercase id
  (`^[a-z0-9][a-z0-9-]{0,31}$`; known: `claude`, `codex`, `grok`, `agy`, `opencode`, `browser`), stored with the
  cell's current `launch_id`; `400 bad_field` (`details.field: "harness"`) for a value that breaks the rule or for
  `generic`. Self-reported, never a trust signal. A proxy whose mint an older registry refuses for `harness` mints
  again at once without it and doesn't send it again in that launch.

Changed
- §38.1: `harness` is the value the current launch reported, `generic` when it reported none (an agent cell), `browser`
  for a browser cell, `null` for a human cell; the launch profile no longer sets it.

Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.23; `vectors/discovery-example-1.json`
`protocol.version`: 0.12.23.

## v0.12.22 — (in preparation) a cell that never registers expires (§19.2, §20.2, §19.9)

A cell whose code was redeemed, or whose claim key was collected, but whose session never registered no longer stays
`reserved` for as long as its key lives: it now expires like an unredeemed cell, 24 hours after its code or claim
window ended, becoming `revoked` (`revoked_reason: expired`) with `mesh.cell.expired` logged and its unused cell key
revoked (§19.2, §20.2). The rows of the `cells` list (§19.9) gain `key_last_used`, the last time the cell's key was
used for a mesh request (at most 5 minutes old; null when the cell has no key). Title, status line, `README.md` and
`KNOWN-ISSUES.md`: v0.12.22; `vectors/discovery-example-1.json` `protocol.version`: 0.12.22.

## v0.12.20 — (in preparation) agy ACP slash-command backstop (§8.2a, §26.20, §41.H)

Changed
- §8.2a step 9 (normative): added `bad_body` as a third hand-over refusal outcome alongside `offline` (`detail:
  not_ready`) and `rate_limited`, when the harness would take the text as a command (§26.20); final (not retried).

Added
- §26.20 (`agy` row): document `agy` slash-command handling (following `agy`'s documentation — inferred, not
  measured on a running `agy acp`) and the reference runner's slash backstop. The prompt always starts with the
  proxy's first line, so a peer's body that starts with `/` reaches `agy` as quoted text, never as a command. The
  reference runner also refuses a mesh prompt that would start with `/`; the sender then gets `nack` `bad_body`
  (§8.2a), which isn't retried.
- §41.H: update the `agy` row with the markup escape, doc-inferred `/` note, and slash-backstop details, read from
  the reference code.
- Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.20; `vectors/discovery-example-1.json`
  `protocol.version`: 0.12.20.

Unchanged: the wire grammar and reason set. No frame, field, code, route or flag is new; §38.1, §34.13 and §39.4
don't change.

## v0.12.19 — (in preparation) the relay upgrade the reference proxy already ships (§8.2, §24.5)

This version writes down behaviour the reference proxy has shipped since 2026-12-03 without text in this
specification.

Added
- §8.2 step 4: the optional hello field `relay_upgrade` (`1`), in the client's and the server's hello. It says the
  sender applies the relayed-link rule of step 7 and upgrades a relayed link (§24.5).
- §24.5 "A waiting message" (informative): while a message waits and the relay reaches the peer, the reference proxy
  tries `via` and the relay before a rendezvous punch, dials the relay beside a punch that already runs, and tries the
  punch once in the background after the relayed link is up.
- §24.5 "Upgrading a relayed link": whichever rule decided, when a link that isn't relayed comes up while a relayed
  link to the same peer is open, step 7 keeps the new link, and the peer's hello on the new link carried
  `relay_upgrade: 1`, the relayed link is retired; otherwise the link not kept closes at once. To retire it, the end that opened the relayed link closes it
  with `leaving` after the new link is up and nothing it sent on the relayed link waits for a receipt; both ends keep
  reading it until then; the other end closes it after 60 s at the latest; if the new link goes first, the relayed
  link carries the messages again.

Changed
- §8.2 step 7: the duplicate-link rule is three ordered rules. A link without a member in between, a relayed one
  included, is kept over an end-to-end `via` link (as the reference proxy has done since CLI 0.54.0); a link that
  isn't relayed is kept over a relayed one when both ends sent `relay_upgrade: 1` on both links; otherwise, as before,
  the link opened by the lower `instance_id`. Whichever rule decided, when a link that isn't relayed comes up
  while a relayed link to the same peer is open and step 7 keeps the new link, the relayed link is retired (§24.5) if
  the peer's hello on the new link carried `relay_upgrade: 1`; otherwise the link not kept closes at once.
- §24.5: "Upgrading later is out of scope" is replaced by "Upgrading a relayed link". §24.1, §24.5 "Dial order" and
  §8.3 say that a waiting message takes the relay before the punch.
- §28.8 "Reconnect races": a retired relayed link counts as a link the duplicate-link rule closed.
- Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.19; `vectors/discovery-example-1.json`
  `protocol.version`: 0.12.19.

Unchanged: no frame, code, route, flag or record field is new; `relay_upgrade` is the one new hello field. A proxy
that doesn't send it keeps the opener rule, so it interoperates as before.

## v0.12.18 — (in preparation) empty override document keeps grants mode (§26.4)

Changed
- §26.4, §26.15, §26.18 (normative): when a `grants`-mode mesh saves (or rolls back to) an empty override document
  (no grants, denies, groups or tests), `policy_mode` MUST stay `"grants"` and compile against the mesh's preset
  base (`closed`: no pair; `own`: same person only; `open`: all pairs; the preset base's own defaults are outside
  the unattended-cell rule of §26.7 as in plain preset mode, while explicit rules still apply it), so §24.4 rule 6
  (`4003 not_granted` splice close) and §26.6 (`404 peer_not_found` dial filter, filtered
  peer records and ignored local allows) continue to apply. Leaving `grants` mode happens ONLY through the confirmed
  `PUT /meshes/{mesh_id}/policy/mode` change (typed mesh name) or a merge (§11.5); removing the last override MUST
  NOT exit `grants` mode implicitly.
- §24.4, §24.9: documented that in plain `preset`-mode meshes (`closed` and `own` included), where enforcement stays
  in the proxies so local `a4sx mesh allow` flows work (§23, §26.12), `op=dial` still exposes the
  `409 relay_peer_offline` vs `409 relay_declined` presence signal (known limitation; `404 peer_not_found` hiding
  applies in `grants` mode only).
- Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.18 (with a `KI-2` note for the reference registry
  until its empty-document mode-drop fix ships).

## v0.12.17 — (in preparation) server-side relay splice close on grant tightening (§24.4 rule 6)

Changed
- §24.4 rule 6 (normative): promoted same-mesh grant re-checking on spliced relay links into active grants-mode
  meshes (independent of `REGISTRY_MESH_GRANTS_RELAY`, which now scopes `via` path constraints only; cross-mesh
  grants remain behind `REGISTRY_MESH_GRANTS_FEDERATION`). While D and T are spliced in a grants-mode mesh, the relay
  MUST close both ends with `4003 not_granted` within 10 s of a policy change taking effect at the registry when
  neither `D → T` nor `T → D` retains any capability, and SHOULD close them on the registry update itself.
- §24.4 rule 6 / §15 (`grants` kill switch): made explicit that while grants evaluation is off, a grants-mode mesh
  grants nothing (§26.5), so rule 6 closes its splices (`4003 not_granted`, fail-closed).
- §24.2 close code `4003`: added distinct close reason `not_granted` alongside `revoked` so cells can distinguish
  grant removal from membership/instance revocation.
- Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.17 (with `KI-2` noting server-side splice close
  rollout in the reference relay).

## v0.12.16 — (in preparation) updating and restarting a cell on request

Added
- §43: updating and restarting a cell on request. A cell's client updates itself to a signed release and restarts
  when its person asks through a new local update hook (§43.5, a second local socket built like the pause hook of
  §35.4a), or when another cell asks over a link with the new ops `update_req` and `update_res` (§43.6). One pipeline
  for both: check, acknowledge, fetch, verify and stage in a new location, wait for an idle boundary (at most 30
  minutes, handing no new message to the harness once it is reached), swap tentatively, restart through the cell's
  supervisor or by relaunching the session with its harness session resumed, check the new copy's start within
  120 s, then commit or roll back (§43.7, §43.8). Which copy a start runs, and the single try of a new copy, is
  decided by code that isn't part of the new copy, so a copy that can't start is never started twice; in a person's
  terminal the new copy runs as a child of that code, which starts the previous copy itself when the new copy ends
  before its commit. Fetch and staging are bounded to 10 minutes.
- §43.1: where several cells run from one install, the current and previous copies are per cell: one cell's update
  or rollback never changes the files another cell runs or starts from, and writes to the install (staging, the
  swap, the commit, a rollback) are serialised per install; a cell waits for another cell's write rather than
  refusing. Versions are ordered by Semantic Versioning 2.0.0 precedence.
- §43.3: signed releases only. The client verifies the release manifest's signature against the release keys it
  was shipped with (never a key marked for testing) before it reads the manifest, and every file's SHA-256 before it
  stages it; there is no unsigned fallback. A verified `latest` must be newer than the current version. The
  manifest's format stays the implementation's (open point 2).
- §43.4: a peer's request needs both: the access rules already let the requester send a new message to the cell
  (never gated as a reply), and the cell's own person named the requester in the cell's update grant, a client-local
  setting that is empty by default and names single cells only. A request carries only its target (`latest` or one
  version): no origin, URL, key, file or command. No downgrade, from a peer or locally; no restart without an update;
  one request at a time per cell; a version rolled back on the cell isn't tried again from a peer or the cell
  itself. An ordinary message never starts an update. Who may trigger is open (open point 1,
  `KNOWN-ISSUES.md` KI-33).
- §43.5: `update_cancel` (from the person's terminal any waiting request, from the cell itself a waiting request of
  the cell or a peer; `not_cancellable` when there is nothing to cancel), and the person's own request takes
  precedence over a waiting one.
- §43.6: duplicates by `req_id`, `nack` correlation, `update_res` taken as an answer (not gated as a message), and a
  70-minute window for the final answer after a restart on both sides. A requester ignores an answer whose reported
  versions don't have the form of a version.
- §43.8: the SHA-256 of every staged file is recorded (for a copy from a manual install, before the first swap) and
  checked before a rollback starts the previous copy.
- §43.9: an audit log of every request and outcome on the cell's computer, and limits kept across restarts: at most
  one accepted peer request per requester per 6 hours and four peer requests per 24 hours, and, counted apart, four
  local requests per 24 hours from any source but `cli` (the person's terminal, where the client can tell, in tiers
  (a) and (b) only). A request counts when it reaches the swap; requests that end before it count toward a separate
  limit of 12 per 24 hours per budget, at most 4 of them per requester. Waits for another cell's write to the install
  count within the existing bounds.
- §43.10: the answer codes (`updated`, `rolled_back`, `failed`, `up_to_date`, `downgrade_refused`,
  `version_unknown`, `manifest_unavailable`, `signature_invalid`, `file_mismatch`, `stage_failed`, `cannot_restart`,
  `not_idle`, `cancelled`, `busy`, `not_granted`, `rate_limited`, `bad_request`, and the local `not_cancellable`). Local answers and proxy-message
  codes only; §6.2 has no new entry.
- §43.11 (informative): the reference texts for the receiving cell's person and the requester's person. A peer's
  pre-release or build string never reaches the harness's notice.
- §8.2a: the ops `update_req` and `update_res`, and the announcement capability `update`. An older receiver ignores
  the unknown op, so the requester's deadline ends the request.

Changed
- §42.1: the `restarted` reason `asked` also covers a request of §43.
- Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.16. `KNOWN-ISSUES.md`: the reference client doesn't
  implement §43 yet and its releases aren't yet served with a signed manifest a client can require (KI-2); the
  conformance suite doesn't check §43 yet (KI-8); who may trigger from another cell is open (KI-33, new).

Vectors
- `vectors/discovery-example-1.json`: `protocol.version` 0.12.16. No other vector changed; §43 has no vectors yet.

Unchanged: the registry. §43 adds no route, field, flag, event or registry code, and a proxy that doesn't implement it
ignores `update_req` (§8.2a). §43 is client-side and has no flag: a client marks it with the `update` capability.

## v0.12.15 — (in preparation)

Added
- §4.3a: the registration challenge. `POST /meshes/{mesh_id}/registration-challenge` (the registration's credential and
  checks) answers `200 {challenge, expires_in}`, and the registration `proof` (§5.6) MAY take the challenge form
  `c1.new.<challenge>.<sig>`: Ed25519 by the new key over `"a4sx-mesh-reg/1\n" + METHOD + "\n" + PATH_AND_QUERY + "\n" +
  challenge + "\n" + hex(SHA-256(body))`, with no `ts` and no client nonce, so registration no longer depends on the
  proxy's clock within an hour. A challenge is opaque (43–128 base64url characters), unpredictable, bound to
  registration, the mesh and the fetching key, expires 120 s after issue on the registry's clock, is single-use across
  every registry instance, and may be issued statelessly (an informative HMAC construction is given).
- §6.2: `401 challenge_invalid` (`details.reason`: `malformed` · `scope` · `expired` · `used`) for a challenge-form
  proof whose signature verifies but whose challenge doesn't pass; the client fetches a new challenge and tries once
  more. A signature that doesn't verify stays `401 pop_invalid`.

Changed
- §2.5, §4.3a: with a challenge-form proof, the `pop_cert` rule allows `notBefore` ≤ registration time + 3600 s, so a
  proxy whose clock runs ahead isn't refused `400 bad_pop_key` instead; the registry picks the rule from the proof's
  form. The timestamp form keeps + 120 s (next entry).
- §2.5: `notBefore` up to 120 s ahead in the timestamp form, as the PoP window; the reference registry already
  accepts this.
- §4.2, §5.6, §19.5, §12.1, §16: the challenge route on the `mesh:join` and cell-pinned key allow-lists; both proof
  forms in the registration row; `challenge_invalid` in `mesh.refused`; the older-client rule.
- §4.3, §4.3a: the body hash is lowercase hex, as the reference already computes it. §6.2: `pop_invalid` also covers
  a registration `proof` that is malformed or whose signature doesn't verify.
- Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.15. `KNOWN-ISSUES.md`: the reference implementation
  doesn't serve or use the challenge yet (KI-2); the conformance suite doesn't check §4.3a yet (KI-8).

Vectors
- `vectors/discovery-example-1.json`: `protocol.version` 0.12.15. No other vector changed.

Unchanged: the timestamp form stays valid throughout v0.x, and a client that doesn't know the challenge form registers
as before; a client that does falls back to it when the challenge route answers the platform's unknown-path `404`, a
`405` or `403 scope_denied`. The credential mint and every member-token route keep the `A4sx-Mesh-PoP` header of §4.3
with `ts`, the ±120 s window and the nonce.

## v0.12.14 — §29.2 answers as served, client rules for provisioning

Changed
- §29.2: the preview answers `200 {mesh_id, preamble}`, as the rule that the preview, provision and redeem answers all
  carry `mesh_id` already said; the top-level `mesh_id` is the preamble's. Its one `404 provisioning_token_not_found`
  also covers a missing token, a body with any field, and a token the provision would refuse for its mesh or its
  issuer (an archived mesh, a pending merge, an erasure hold on the issuer).
- §29.2: the provision's `201` answer in full: `instance_id`, `name`, `mesh_id`, `mesh_name`, `code`, `expires_at`,
  `provisioned_by` (`token_id`, `label`), `cells_left` and `pending` (`true` when the cell will land `pending` at
  registration, §19.7), plus `preamble` for a token with a preset. The token is counted only in the step that answers
  `201`: every `4xx` of the provision route leaves it as it was and creates nothing; after no answer or a `5xx` a
  client treats the token as possibly spent.
- §29.2: a client MUST take a provisioning token only from its standard input or a file only its OS user can read,
  never from its command line or an environment variable's value, and MUST NOT show the cell code a provision answers
  with, put it on a command line or in the environment, or store it (`KNOWN-ISSUES.md`, KI-28 updated). A client MUST
  store with the key it redeems the registry origin it redeemed it at and send that key only there; a later flag or
  environment variable doesn't move the cell, and the client then doesn't start it.
- §29.2: a client that refuses to set the cell up after the provision SHOULD revoke the key it redeemed, which revokes
  the cell; with no key it SHOULD tell the person that the token is spent and the cell stays reserved until it expires
  or a person removes it.
- §29.2 (editorial): the preamble names the launch profile by its display name only; it carries no profile id.
- §29.2 (erratum): "v0.12.13 brings the pin to cells set up this way" is withdrawn; v0.12.13 brought no pin. The
  text now says that only a person at the cell's terminal confirms a pin (§34.3) and names no version.
- §28 (the "dropped" wording), no change to the text: the v0.9–v0.11 drafts described a `dropped` receipt in words
  that named one harness; since v0.12.4 §28.1 says "the receiving harness". A receipt carries no field that names the
  receiver's harness.
- Title, status line, `README.md` and `KNOWN-ISSUES.md`: v0.12.14 (v0.12.13 had left them at v0.12.12).

Vectors
- `vectors/discovery-example-1.json`: `protocol.version` 0.12.14. No other vector changed.

## v0.12.13 — a client's self-guard

Changed
- §8.8 (a): a client's self-guard. A client MAY offer a self-guard, off by default. With it off, a cell in the sandbox
  tier can write the client's own settings files and so can leave the sandbox at its next start (`KNOWN-ISSUES.md`,
  KI-32); the credentials, the saved key and the mesh state stay unreadable in tier (a). With it on, the client MUST refuse
  in-session changes to its settings and launch profiles and mesh-admin acts made with an admin token, MUST keep the
  write denials on its settings files, and MUST NOT let a session turn it off. Client-local; no wire change.

## v0.12.12 — a cell's condition, a pause that survives a restart, refused handshakes

Added
- §42: a cell's condition. The cell's proxy reports one code from a closed set (`running`, `waiting_signin`,
  `signin_expired`, `usage_limit`, `harness_bad`, `mesh_tools_down`, `failing`, `restarted`) with whole-minute times
  (`since`, at most 120 s ahead of the server's clock and not older than the cell; `reset_at` for `usage_limit`, at most 8 days ahead) and, for `restarted`, a reason from a closed set (`asked`,
  `process_ended`, `computer_restarted`), as an optional `condition` field of `PUT /meshes/{mesh_id}/peers/self`,
  advertised in `accepts` like `held` (§32); a later code or key gets its own `accepts` entry. No free text; an
  unknown code or key answers `400 bad_field`, and the client then repeats the publish at once without `condition`
  and sends none until its proxy restarts. The
  states a pending or paused cell is in come from the registry's own facts, not from a code; an offline or stopped
  cell shows its last condition with its time. The last report is kept at most 7 days, removed with the cell, and is
  never logged, put in an event or counted. A client that holds the cell for `waiting_signin`, `signin_expired`,
  `harness_bad` or `mesh_tools_down` reports it once, in a final publish, before it stops. Shown only to the cell's
  person and the person who defined it (for a cell of a provisioning token, the token's issuer), not to the mesh's
  owners or admins; never in a peer view. The registry enforces nothing with it. Flag `REGISTRY_MESH_CELL_CONDITION` (§15), off by default.
- §35.4b: a pause that survives a restart. A client that starts a cell without a person present keeps the last pause
  it read and the local stop on disk, and after a restart starts the harness only once a fresh read from the
  registry says the cell isn't paused; while the registry can't be reached the cell stays stopped (fail closed).
- §8.6: a refused handshake. A handshake refused for authentication (a `close` with `pin_mismatch`,
  `token_malformed`, `token_signature`, `token_expired`, `revoked` or `federation_invalid`, the dialler's own check
  failing with one of them, or a silent refusal after the hello) ends the dial sequence, a running punch included;
  the next attempt by any path waits for the backoff, at most 6 per minute and 30 per ten minutes per peer; the
  backoff resets when the peer's record changes or a link comes up. §8.1 states it as a conformance case.
- §29.2: the preamble carries `mesh_id`. A client compares it with the mesh of the key it redeemed and refuses on a
  difference or when it is absent; it never compares `mesh_name`, which it shows only as a name chosen by people.
- §41.H: a row for Claude Code driven through its stream-json mode by the a4sx client, marked "measurement (§41.F)
  pending".

Changed
- §35.4a: the local stop is kept in the proxy's persistent state directory, flushed to disk before it answers, never
  in its runtime directory; state that can't be read means stopped, never "not paused".
- §26.7, §6.2: marking a cell of a provisioning token with a preset attended answers `409 launch_unattended` with
  `details.reason: "preset"` and its own text (checked first).
- §5.7: `PUT …/peers/self` takes `condition` and lists it in `accepts` (§42). `GET /meshes/{mesh_id}/instances` and
  the provisioning-token list carry it on the rows §42.4 allows. Additive.
- KNOWN-ISSUES: KI-26 updated with the reference client's fix and a lab measurement; KI-30 (an agent in a cell can
  read its workspace's provider keys, and a shared identity widens that) and KI-31 ("delivered" means the turn was
  taken) added; KI-1 points to KI-30.

Vectors
- `vectors/cell-condition.json` (new, §42.1): CC-1…CC-16 valid, CC-N1…CC-N27 refused with their `details.field`,
  and the client rule CC-C1 as a conformance statement, with `test_cell_condition_vectors.py`.
- `vectors/discovery-example-1.json`: `protocol.version` 0.12.12. No other vector changed.

## v0.12.11 — provisioning tokens for unattended cells

Added
- §29.1: four named, optional fields of the issue body: `profile` (one of the issuer's launch profiles; a registry
  without launch profiles for cells answers `400 bad_field`; without it a preset cell gets its model access from a
  sign-in given on the machine, never the issuer's default profile), `preset` (`computer`, the one value in this
  version: the limit is the OS account the cell runs as), `consents` (`reduced-isolation` and `any-command`, both,
  the issuer's) and `instructors` (0 … 8 of the issuer's active cells in that mesh, who may instruct the cell besides
  its person; carried to the client, never enforced by the registry). With a preset, `ttl_s` is at most 3 600
  (default 900), `max_cells` is 1 and `also_meshes` is empty. Unknown fields still answer `400 bad_field`; a token
  without these fields is unchanged.
- §29.2: such a cell is unattended (§26.7); the mesh's traffic policy decides who reaches it, as for any cell. By
  default only its person instructs it, through their human cell; `PUT /me/mesh/cells/{instance_id}/instructors`
  changes the list (the issuer only, through a confirm intent; `mesh.unattended_cell.instructors_changed`); the
  cell's own `GET …/peers` answer carries the current `instructors`. The provision and redeem answers carry a
  `preamble` (with `instructors` and `model_access`, said in words before setup) whose people-chosen names the client
  presents as such; the non-spending preview `POST /meshes/cells/provision/preview` (uniform
  `404 provisioning_token_not_found`, rate-limited); the registry's preset, consents and instructors win over the
  client's command line, and a client whose command or preview disagrees MUST refuse; the client reads the cell's
  pause and local stop before every start; a second provision or redeem emits
  `mesh.provisioning_token.reuse_attempted`; the known limit of clients that keep the cell key and its model access
  (a sign-in given on the machine, or its launch profile's token) under the agent's OS user.

Changed
- §19.4: the redeem answer may carry `preamble` (§29.2). Additive: an older client ignores it.
- §26.6: the answer to an unattended cell about itself may carry `instructors` (§29.2). Additive.

Vectors
- `vectors/provisioning-unattended.json` (new): the four fields and their `400 bad_field` cases; the cases that need
  registry state name it.
- `vectors/discovery-example-1.json`: `protocol.version` 0.12.11. No other vector changed.

## v0.12.10 — a peer's text, the peer message envelope, the host adapter profile, the registry-optional mesh

Added
- §26.20, §26.20a: a peer's text as a harness shows it. Normalisation and `> ` on every line wherever peer text
  reaches the model in the user role or an authoritative frame (P0/P1); on a host whose own channel marks it as not
  from the user (P2), only the envelope-tag rule. The exact envelope tag in the raw body stays a refusal (`bad_body`);
  case variants and look-alikes, and a tag that appears only after normalisation, are neutralised with `‹ ›` and
  delivered. Hosts that parse markup also escape what their renderer would interpret. Linear time required.
- §8.2a: the proxy message envelope, specified from the wire and the existing text, with its open points listed first:
  the transport frame, `announce` / `withdraw` (the announcement's fields and the receiver's checks), `msg` (the
  fields a receiver verifies, routes and presents, with types, limits and who checks them), the receiver's checks in
  order with their `nack` reasons, and the `nack` frame. Unknown fields MUST be ignored; the rest of what the
  reference sender writes is listed as observed. §8.2 step 6 no longer says the envelope is the proxy's alone.
- §40: the registry-optional mesh, as a normative direction (not yet required; implementations MAY follow it):
  membership certificates signed by the mesh's own keys, k-of-n issuance with a human admin device for changes,
  1-of-n renewal, gossiped revocation, validation without a registry, coexistence with member tokens. Open points
  listed in §40.11.
- §41: the host adapter profile (HAP 0.3): provenance delivery (HAP-P0…P2), the typed peer part and its schema, the
  isolation declaration, send consent, pause and wake, leak rules, conformance tests and an informative annex of
  measured host behaviour. Its A.3 / A.3a point to §26.20 / §26.20a.
- §4.4: retries of the registry client SHOULD use full-jitter backoff (1 s doubling to 60 s, reset on any success,
  `Retry-After` honoured, also on repeated unreachable answers; one immediate probe on a network change).
- §28.10 (and §28.8): a receiver may refuse a reconnect burst with `rate_limited`; a sender requeues within its
  delivery limit and doesn't treat a pre-handover `rate_limited` as final.

Changed
- §39.6 (erratum): the example's `protocol.version` is the version of the spec text (it carried an earlier
  published version).

Vectors
- `vectors/peer-text.json` (§26.20): PT-1…PT-9 and ET-1…ET-5, each for a plain-text and a markup host, computed by the
  proxy's presentation function (`make_peer_text.py`).
- `vectors/discovery-example-1.json`: `protocol.version` 0.12.10.
- `vectors/peer-envelope.json` (§8.2a): ENV-1…ENV-4 (a direct-link message with its frame bytes, the same message
  signed on a `via` session, unknown fields that must be accepted, an announcement) and ENV-N1…ENV-N7.
- `vectors/hap-peer-part-v1.json` and its schema (§41.A.7): 10 valid, 27 negative. The typed peer part's `msg_id` follows
  §8.2a (1–96 characters of `A–Z a–z 0–9 . _ : -`), so an agent cell's own message id is valid (HAP-V-10).

## v0.12.9 — separate-user cells, the local pause hook, the discovery document

Added
- §8.8 (b): tier (b) for cells. A `--cell` launch (a split-privilege host adapter included) may run as a separate OS
  user: a privileged half under the proxy identity holds every key and runs the proxy, an unprivileged half under the
  person's user holds no secret. Supervisors per platform (Linux systemd, macOS launchd, Windows service; macOS not
  yet verified), both ends of the local control channel authenticated by the OS, a fast fail for a squatted Windows
  pipe, the checks C-elev (Windows), C-sudo (Linux, macOS) and C-ACL (two layers), the planted-file and
  control-channel proofs, and the remaining risks. A cell reports `isolation: uid` only from the verifier's result;
  any failure means tier (c).
- §35.4a: the local pause hook. A local socket of the cell's proxy, never on the network, with the hold socket's
  same-user check; exactly `{"v": 1, "op": "pause"}`, only for that proxy's own cell; pause only, a resume is refused
  (`resume_refused`). With the registry unreachable the proxy stops the cell locally (`paused_locally`), keeps the
  stop across restarts and retries until the registry records it; it never fails open.
- §39: the discovery document `/.well-known/a4sx.json` (schema `a4sx.discovery/1`): informational, never a trust
  signal; required and optional fields, harness entries with closed `status`, `surface` and `isolation` values and a
  `family` token, extension rules, and an RFC 9116 `security.txt` beside a published security contact.

Changed
- §8.8: the status line; a host set up for tier (b) no longer refuses every cell.
- §35.1, §35.2, §35.3, §35.4: the pause record is `paused: {at, by, via}` (`via`: `person` · `cell-local` · `cli`);
  the route takes `via` from the cell's own cell key only; the event `mesh.instance.paused` and the overview row carry
  it. A record without `via` reads from `by`. Additive: an older client ignores it.
- §35.2: `a4sx mesh cell pause` uses the local hook for a cell on the same computer, the person's session otherwise;
  the refusal inside a cell applies to the session path only.

Vectors
- `vectors/discovery-example-1.json` (§39.6): a conforming discovery document; its hosts are placeholders. No other
  vector changed.

## v0.12.8 — errata: the frame layer's bodies

Corrections to the frame layer of §34.6.5; no new refusal code.

Changed
- §34.6.5, §34.16.3, §34.19.2: **canonical bytes** are normative at the frame layer: a body between a device and a
  cell must be byte-equal to JCS(parse(body)) (no duplicate keys, no extra whitespace, keys in JCS order, numbers as
  JCS writes them), else `bad_frame`. A body that can't be encoded as UTF-8 (a lone surrogate) has no JCS form and
  is dropped the same way; it is never an error.
- §34.6.5, §34.9, §34.19.2: **`v` is the kind's version**: decision 2, every other kind 1; another `v` is `bad_frame`.
  A `v: 1` (c1) decision stays the decision-layer layout of HC-3 and never passes the frame layer.
- §34.6.5, §34.9, §34.16.3, §34.19.2: **closed field sets** for the six padded device↔cell bodies (`msg`, `ack`,
  `withdrawn`, `decision_result`, `approval_request`, `decision`), at every nesting level (`item` and its `sender`,
  `presence`): exactly the fields of the kind's table, required and optional; an unknown field (whatever `v` says) or
  a missing required field is `bad_frame`. Forward compatibility comes through `v`. This replaces "unknown fields are
  ignored" for these bodies only; other surfaces keep that rule. §34.6.5 now has the table of required and optional
  fields; `approval_request`'s row names its `pad`.
- §34.6.5, §34.16.3: **`presence` (and `presence.pad`) only on a decision**; on any other kind, `bad_frame`.
- Reason for these four: a duplicate `pad` key, an unknown field or a presence.pad on a non-decision body could carry
  chosen content inside signed bytes, up to the body size (1,903 bytes measured on a 2,048-byte msg; a 45,827-byte
  unknown field was accepted at the chat cap).
- §34.6.5 "Who checks what": the frame layer checks the pads' content (spaces only) of every body but a decision
  (`bad_frame`); a decision's pads stay with the decision layer (`shape`). The general sentence said the content was
  always the reading layer's, which contradicted the next one.
- §34.6.5, §34.19.2, §34.19.8: **below the chat cap.** "Exactly 2 048" for `withdrawn`, `decision_result` and the
  `ack`s stands; chat and decisions are offered only where the device's chat cap is at least 2 048 bytes, i.e. from
  a relay `frame_max` of 11 309 (pq1), 6 897 (pqk1) or 5 403 (c1) (informative). Below it the tab shows the "can't
  chat" state with its reason. The bound is checked whenever a `ready` announces a `frame_max` or the suite changes,
  and before each chat frame is sealed; frames already sent stand.
- §34.6.5, §34.19.2: `reply` and `in_reply_to` come together or not at all, and `reply` is always `true`; else
  `bad_frame` (a `reply` of another value was `bad_body`).
- §34.6.5: `reason` on `withdrawn` and `decision_result` is closed to its listed codes and comes only with
  `outcome: "refused"`; else `bad_frame`.
- §34.6.5: a "Field formats" table gives every value its format (enums, integers, the id shapes of §1.5); a broken
  value is refused by the layer that reads the body (`bad_body`, or `shape` for a decision), never ignored.
- §1.5, §34.9 step 1: the formats follow what the proxy writes: `hold_id` is `h_` + 22 base64url; `item.id` is the
  held message's id (a ULID, `.`, the sending proxy's 16-hex launch); `item.sender.name` an instance name;
  `item.sender.person` the per-mesh handle (`uid_h`) or the `member_id`; `item.where` the mesh name or, without
  one, the `mesh_id`. A proxy sends no approval request for an item that breaks one; that hold is decided in the
  terminal.
- §34.6.5, §34.11: with the above, the only free content **inside the sealed body** is text, item.text and the spaces-only pads; the outer frame's encoding is not yet canonical (KNOWN-ISSUES). The channel is closed inside the sealed body only;
  the outer frame is still open.

Vectors
- PQ-N85 … PQ-N98 (all pqk1, each 2 048 bytes, sealed again by its real sender, each passing the v0.12.7 frame layer
  and dropped by this one, `bad_frame`): two `pad` keys; an unknown field on a `msg`; `presence.pad` on an `ack`; keys
  out of JCS order; a decision with `v: 1`; a `msg` with `v: 2`; a `msg` without `conv`; an unknown field inside an
  `approval_request`'s `item`; `in_reply_to` without `reply`; `reply: false`; a `decision_result` with a free-string
  `reason` (all `bad_frame`); a `hold_id` one character short and an `item.sender.name` off its pattern (PQ-N96,
  PQ-N97: they pass the frame layer, the device refuses them, `bad_body`); a `msg` whose `text` holds a lone
  surrogate (PQ-N98: no UTF-8, so no JCS form, `bad_frame`, never an error).
- PQ-23 is regenerated: its `item.id` and `item.sender.person` now have the proxy's formats (they were `m_…` and
  `q`), so its hash, decision, presence assertion and frames are new; PQ-N76, PQ-N77, PQ-N89, PQ-N92 and PQ-N95,
  built from it, are rebuilt the same way. No other object changed.

## v0.12.7 — errata to the chat section

Final text fold-in
- §34.13 / §34.19.1 now use the settled S6 wording: explicit per-cell chat requests refuse when not offered and say why; ambient experimental opt-in may start without chat and says so. Empty or malformed `human_chat_kinds` offers no chat and refuses an explicit request.
- §34.19.10a now holds the raw→expected presentation fixtures and the allowlist.
- §34.6.4 now has complete replay read-back and durable-store rules. §34.19.1 defines `human_chat_kinds` and refuses unsupported chat starts.


SF12 / SF13 (fold-ins from the review)

Changed
- SF12 widens SF5 (§34.19.6) for presentation: exact line-break normalization and control removal, the three allowed RGI tag sequences, plain-text quoting with `> `, and raw HTML/Markdown shown as text.
- SF13 widens SF6 (§34.6.4): replay record durability and readback are required before action.


Corrections only; nothing new is added.

Changed
- §34.19.5: the own person's reserved replay share is at least 5 × 60 × (T + 120 s) / 60 s + 5 × 16 keys (T: the
  mesh's delivery time limit), 5 180 at the 15-minute default. A replay key lives until `exp` plus the skew and `exp`
  may be T plus the skew ahead, so up to T + 120 s, and each device may also have its intake burst of 16 waiting.
  v0.12.6 said 5 × 60 × (T + 60 s), 4 800, which a person's own devices within the rate could exceed, so a flood
  from a read device could make a decision `busy`.
- §34.19.2, §34.19.10: an unpadded or off-step chat body is dropped at the frame layer (`bad_frame`), as §34.6.5
  ("the wire wins") says; `bad_body` is left for a padded body whose fields are wrong. PQ-N75's expected step is
  `bad_frame` (it was `bad_body`); its frame's bytes are unchanged.
- §34.6.5, §34.19.2: "the smallest step that holds it" is normative at the frame layer for every body between a
  device and a cell: the smallest step at least as long as the body with an empty `pad` (a decision: with its
  512-byte hashed `pad` and an empty `presence.pad`); a body padded to a larger step is dropped (`bad_frame`,
  PQ-N78).
- §34.19.6: a chat line's authority comes from the device's level as **this proxy** verified it (its own attestation
  verdict; a c1 device counts as level 3), not from the level the chain states; the hand-over of a `waiting` line
  re-derives it from the fresh chain.
- §34.19.6: the person's text after the harness's first line: line breaks normalised to `\n`, bidirectional controls,
  tag characters and C0 / C1 controls (but `\t` and `\n`) removed, ZWJ / ZWNJ kept, and every line prefixed with
  `> `, so no line can pass for the proxy's first line.
- §34.6.4: the replay record MUST be durable (synced to disk, or the device's site-data transaction committed) before
  the frame is acted on.

- §34.19.1: a chat-capable proxy publishes its keys document as soon as it holds its first member token (the keys
  route needs the member token and its PoP), not "at start".
- §34.19.6: the refusal reasons for a chat line, in order (identity before policy): `out_of_reach` (the sender is
  missing from the fresh view at intake), `person_unknown` (new: another person with no usable handle),
  `not_an_agent`, then `rules_unavailable`, `local_deny`, `not_granted`, `unattended`, `reply_closed`.
  `unattended` toward another person is local-only (§26.18).
- §34.19.11: a table of the chat refusal reasons, `person_unknown` included; each is a local refusal (the device
  sees only `ack refused`).
- §26.8, §34.19.6: on a pair with `message` both ways a `reply: true` frame is an ordinary message, accepted and
  uncounted with no reply checks; the reply checks apply only on one-way pairs. One rule for agents and chat.
- §34.3, §34.19.1: `human_chat` is offered only where the pin socket's caller check can run and only for a harness
  with a defined marker (§34.8); otherwise it isn't advertised.

Vectors
- PQ-N78: PQ-17's `msg` body padded to 4 096 bytes instead of 2 048, sealed again: dropped at the frame layer. No
  other object changed.

## v0.12.6 — the person's chat

A person chats from the You tab with their own cells and, where a grant names their You cell, with other people's
cells; cells write back. Everything is in the new §34.19, behind the human-cell flag and an experimental client
opt-in. The relay is unchanged and learns nothing new.

Added
- §34.19: the chat. `msg` and `ack` both ways as sealed frames over `op=human` / `op=post`; who may chat with whom
  (own cells; another person's cell only where that pair exists and the receiving side's rules allow the direction;
  no browser cells; no person-to-person chat).
- §34.19.1, §34.13: the proxy capability `human_chat`: the chat runs without the hold, and such a proxy publishes its
  cell's keys document whenever chat is on. Another person's human cell is pinned at first sight (no confirmation in
  this version) and only its `msg` and `ack` are taken.
- §34.19.2: the exact bodies. `msg` `{v, t, text, conv, ts, reply?, in_reply_to?, pad}`, padded to 2 048, 4 096 or
  16 384 bytes or the chat cap; `ack` padded to 2 048 bytes, human → cell `{v, t, of, pad}` (a device stored it) and
  cell → human `{v, t, of, status, pad}` (the receiving proxy's receipt, to the sending device only: `inbox`,
  `waiting`, `held`, `released`, `denied`, `expired`, `refused`, `dropped`), bound to the `msg` it names and the frame's verified sender. The chat cap is the body cap at
  `frame_max − 1280`: 46 027 bytes for pqk1 at `frame_max` 65 536. No read state.
- §34.19.3: the device picks `conv` for a conversation the person starts; tables are keyed by both ends' verified
  ids; no reply budget between a person and their own cells, §26.8's budget with another person's cell. Order is
  each reader's own receipt order; `ts` is display only.
- §34.19.4: the tab's outbox (same `msg_id`, `exp` and body on every resend, until the cell's `ack` or `exp`),
  decisions sent before chat, at most 8 unacknowledged chat frames per cell, and what the person sees. A person can't
  wake a sleeping cell from the tab in this version, and the tab says so.
- §34.19.5: one intake for every device frame, in a fixed order: a per-device bound of 16 frames before opening, a
  chain at most 60 s old to open (a device removed less than 60 s ago can still have a chat line taken; never a
  decision), then dispatch by kind; a decision from any human cell but the own person's is dropped before the
  decision queue; a decision still fetches the chain again before it is accepted (§34.9) and has its own queue. The
  replay store gets per-sender quotas (a reserved share for the own person, sized for 5 devices at 60 frames a
  minute over the delivery limit; a quota per other person); no key is ever removed early. So a decision is never
  `busy` because of chat from anyone else. The frame header carries no body kind.
- §34.19.6: the receiving proxy applies §26.6's receiving checks (`in` / `in_named`, the unattended-cell rule, the
  reply rule and budget, local denies) to a sealed `msg` from a human cell exactly as to an agent's message; a
  person's own reach consent never opens another person's cell. At the person's own cells a `msg` carries the
  person's user authority and skips the person hold; at another person's cell it carries none, is labelled "not your
  user" and is held like any peer message. Neither carries a presence assertion, and under reduced isolation the
  agent on the person's computer can write as the person.
- §34.19.7: a cell writes to its person by the person's address (reference: `me.person`, `@me`; `person.«handle»`
  for another person), sealed to every live device, with the backlog of §28.10 when no device is online.
- §34.19.8: `GET /meshes/{mesh_id}/human/{instance_id}/peers` (device session and PoP): the agent cells the person
  can chat with, own cells first, with `keys_ref` and whether the person may start a conversation there. When the
  rules block one of the person's own cells, the tab says so ("Your mesh's rules don't let you message this cell.").
- §34.19.1: an optional eight-word check of another person's pinned You cell (`a4sx mesh me cells`) and of another
  person's cell in the tab.
- §34.19.9: chat is local to each device in this version (a line written on one device isn't shown on the others),
  kept in the same 30-day store as the inbox and cleared by Forget; the proxy keeps no chat text on disk.

Changed
- §34.6.5, §34.9, §34.16.3: **every body between a device and a cell is one of the shared steps: 2 048, 4 096 or
  16 384 bytes of JCS, or the chat cap.** `withdrawn`, `decision_result` and both `ack`s are exactly 2 048 bytes
  (`withdrawn` and `decision_result` were 512); `msg` and `approval_request` take the smallest step that holds them;
  a `decision` keeps its hashed `pad` (512 bytes without `presence`) and gains `presence.pad`, outside the decision
  hash and the assertion, so the whole decision is a step (2 048 for credential ids up to 684 bytes with ordinary
  client data; the worst case, a 1 023-byte credential id, lands in 4 096). Size alone no longer tells the kinds
  apart; timing still can, and the text says so. Implementations that pad to 512 must change. §24.6 and §34.7 give
  the byte cost: each `ack` and short line is about 4.6 KB per device on the relay.
- §34.6.5: `msg` gains `ts`, `in_reply_to` and `pad`, and `conv` is required; `ack` goes both ways and is padded.
- §34.6.5: the wire wins: every body between a device and a cell is exactly a step with its pads, and a body
  without them or off the steps is dropped at the frame layer (`bad_frame`) before any decision or chat logic; a
  reference decision check may keep the pads optional internally. The frame layer checks the length and that the pads are
  there; the pads' content is checked at the frame layer for `msg` and `ack`, and by the decision layer for a decision
  (`shape`, with its `decision_result`). HC-3 and PQ-3 are labelled decision-layer vectors
  (byte-unchanged); PQ-23 is the frame-layer example.
- §34.6.5, §34.16.3, §34.19.2: `pad` in every body and `presence.pad` MUST be spaces only; a receiver drops a
  body whose pad holds anything else, whatever its length (an ignored filler would be a side channel).
- §34.6.4 step 6: the pin is confirmed for the cell's own person; another person's human cell is pinned at first
  sight, and only `msg` and `ack` are taken from it.
- §34.3: `pin` reaches the proxy over its terminal socket: the hold's, or, for a cell running without the hold,
  the same socket offering only the pin operations, with the same caller check.
- §34.3: `a4sx mesh me forget-pin` takes `--person HANDLE` for another person's pin; a proxy running the chat without
  the hold serves the same local socket for `pin`, `forget-pin` and `cells`.
- §34.17.6: a chat line carries user authority only from a `decide` device; a `read` device's lines carry none.
- §34.6.4: a frame a device sends must also fit the `frame_max − 1280` its `ready` announces; the replay store is
  one store for every kind, with per-kind accounting allowed only after opening.
- §26.8: for a conversation a person starts in the You tab, the device picks `conv`.
- §34.10: Forget clears the chat too.
- §34.11: the agent on the person's computer can write chat lines as the person.

Vectors
- §34.19.10: `vectors/human-cell-pq1.json` gains PQ-16 … PQ-23 and PQ-N70 … PQ-N83, all pqk1: `msg` person → own
  cell, person → another person's cell and cell → person, `ack` both ways, the sizes, and a replayed, an expired, an
  oversize, two wrongly signed and an unpadded `msg`. PQ-23 (pqk1) is the approval path at the shared steps: a padded
  `approval_request`, a decision with its hashed `pad`, its presence assertion and `presence.pad`, a
  `decision_result` and a `withdrawn`, each 2 048 bytes. No object of an earlier version changed: the earlier
  decision vectors (HC-3, PQ-3) carry no `pad` (they predate it). PQ-N76: a decision whose `presence.pad`
  holds a non-space character (same length), refused. PQ-N77: a decision frame without `presence.pad`, dropped at
  the frame layer although the decision itself verifies.
  The reference layout gains the chat body checks. pqk1 now has frame and keys-entry vectors of its own, and still
  none for a decision, `F` / `D`, a PoP or a device auth.

## v0.12.5 — the reference code agrees with the text

The vector files, their reference layouts and the conformance suite now follow the specification where they
disagreed with it, and the text names the encodings, caps and versions a second implementation has to choose.

Changed
- §34.6.4, §34.11: the two clock windows are two constants. Sealed frames and decisions allow a delivery skew of 60 s
  past `exp`; only the PoP and device-auth `ts` window is ±120 s.
- §1.5, §6.2, §14: the request-body cap is per route: 16 KiB, except `PUT …/policy` and `POST …/policy/test`
  (288 KiB) and `PUT …/cells/self/keys` (32 KiB); `body_too_large` and the §14 table name all three. The caps are on
  request bodies only.
- §6.1, §27.3: one rule for unknown codes: on a 4xx a refusal, on a `503` wait and retry, on another 5xx a failure;
  a 2xx a route doesn't list is a success whose outcome the client re-reads.
- §8.2, §24.6, §34.6.4, §34.15.6: which "frame" each cap is: the peer link's JSON frame (256 KiB, direct or over the
  relay), the relay's WebSocket message (`frame_max`, carrying TLS bytes), and the human cell's sealed frame (itself a
  relay message). The pqk1 body cap is in its own profile row, not in the c1 / pq1 table.
- §34.8: the a4sx-owned hold is described for every harness the proxy lists in `person_hold_kinds`, with a
  per-harness table (an inbound prompt set to accept, or each message a turn) and the caller check's cell markers
  and its named residual (an orphan that clears every marker).
- §32.4: a cell held for approval by its proxy (§34.8) reports `held`, whatever its harness.
- §26.19: a person rule's source reads "same person ({person})" between that person's own cells and "via a rule for
  {person}'s cells" otherwise.
- §26.7: a preset never protects an unattended cell.
- §35.4: messages to a paused cell wait at the sending proxy, within §28.10's limits (20 per cell; a cell never seen
  online is dropped at once), up to the delivery time limit, then expire; held ones expire and approvals aimed at
  them are refused; a browser cell stops when paused.

Added
- §1.5: the canonical JSON encodings, JCS and ASCII JSON, defined once, and which one each hash, signature and size
  limit uses (the instance registration `proof` and the `via` message signature stay ASCII JSON, as on the wire).
- §1.5: the list of id prefixes (with `pch_`, `clm_`, `mky_`, `rl_`, `mpc_`, `mcr_`) and the other id shapes (relay
  links, hold ids, `conv` ULIDs, device ids, and the ids the registry takes from elsewhere: `tenant_id`, `launch_id`,
  `launch_profile_id`).
- §16: how the document version relates to the wire versions (`a4sx-mesh/0.1`, the sealed frame's `v`) and to the
  vector files' `spec` field.
- §34.13: the proxy's `person_hold_kinds` capability.
- §35.2: the person-facing pause and resume in the console and the CLI (`a4sx mesh cell pause|resume`).
- §34.17.2: for reference, the authenticated hand-off reply (a key only in the QR code's fragment, kept first-party by
  `/phone`, an HMAC labelled `a4sx-human-handoff-reply/1` over a JCS object), the cancel route
  (`POST /me/mesh/human/handoff/cancel`), the new field `redeemed` in the `202 {pending: true, redeemed}` answer of
  `POST /me/mesh/human/handoff/collect`, the reply's body cap in §14, and the separate switches that keep both
  hand-off adds off in this version.
- §27.3 (informative): the reference deployment limits only permits that name a group, a tag, a person, `user:self`
  or `*`; single pairs are not limited at any size.

Vectors and reference layouts
- §34.15.1: the reference layout in `vectors/` has the specification's suite table: `a4sx-hc-pqk1` is the default
  (and interim), `a4sx-hc-pq1` is specified, not enabled (a registry refuses its records, `suite_pq1_not_yet`).
- §34.6.4: the reference layouts in `vectors/` and the conformance suite's copy use the 60 s delivery skew for `exp`
  and ±120 s only for `ts`.
- §34.16.1, §34.17.1: the reference layout in `vectors/` accepts `fmt: "fido-u2f"` at level 2 as the text says,
  checks attestation certificates at the registration's signed `at` (with `record_time_ahead` for an `at` too far
  ahead), and no longer re-runs the creation and attestation checks for an `upgrade` that keeps its credential.
- §34.12, §34.15.9: vectors HC-N36 and HC-N37 (a frame 61 s and 120 s past `exp`), PQ-15 (a level-2 `fido-u2f`
  registration) and PQ-N62 to PQ-N69 (a pq1 frame 61 s past `exp`, and seven `fido-u2f` refusals); the vectors'
  snapshot gains `allow_acki`, `compromised_acki` and `roots_acki`.
- Conformance: `MR-KEYS-2` accepts the record's `keys_ref`; `MR-KEYS-3` checks the keys document route
  (`PUT …/cells/self/keys`).

## v0.12.4 — one text

The specification is one text with no version notes inside it; this file is its history. The detail sections
(§10.7, §11.8, §18) state current rules and agree with the route and error tables in the places listed below. §34 still
describes the legacy suite c1 in §34.2–§34.12 and the current suites in §34.15–§34.17.

Added
- §34.15.1a: the profile of `a4sx-hc-pqk1`, the suite of every new human cell: its signing inputs, `human_iid`,
  `F` and `D`, the frame signature and `pt` length, the body cap, PoP and device auth, the keys entry with `bind` and
  `ksig`, decisions, the presence registration, its record and size limits, and which vectors cover it (pqk1 has no
  decision, `F` / `D`, PoP, auth, keys-entry or refused-frame vector of its own).
- §34.1: the person's removal of their own human cell, `POST /me/mesh/human/remove`: always a browser confirmation
  with a recent sign-in, the removal email required for every account and sent from an outbox in the same write, the
  cell revoked, its chain deleted and its id retired, then its sessions and connections ended, then the event
  `mesh.human.removed`. Every path that deletes a human cell sends the email. The generic instance removal answers
  `409 human_cell_self_remove` to the person and `404` to everyone else. A credential mint carries `notices` for 30
  days after a removal. A new human cell has to be confirmed again in each cell's terminal.
- §34.10, §34.16.3: every WebAuthn ceremony runs in one top-level key-origin window opened from the person's click; the
  window takes nothing from its URL, gets its request only from its opener with a one-time ceremony id, shows only
  challenge-covered data and recomputes the challenge; the frame accepts a result only from that window and checks it
  against its own challenge; every verifier refuses client data with `crossOrigin: true`.
- §34.4: the ticket answer carries `account` (`github_only`, `verified_email`).
- §1.5: what a cell is (agent, browser, human; reserved and standalone) and what a machine is. §1.5, §4.1 and §30:
  starting one's own cell on another computer is the one action an account session takes that hands a computer a key.
- §14.1: rate limits and caps are the deployment's; a registry answers `429 rate_limited` with `Retry-After`, and the
  protocol rules among them are listed there.
- §27.3: a deployment may refuse widening access-rule changes for its own limits, never a tightening and never leaving
  grants mode; further codes are the deployment's, and a client treats an unknown code as a refusal.
- §15: the provisioning-tokens flag and an optional account allow-list.
- §21: the residual risk of a cell's model-access credential in reduced isolation: the provider credentials shared by
  the members of the workspace the cell runs for; the rule bars data of accounts outside that workspace.
- §5.10, §12.1, §1.5: the workspace read route, the `400 not_open` on a link `PATCH`, the transfer events and the `trf_`
  prefix are in the tables. §36 and the suite text say "hybrid post-quantum key exchange".

Changed
- §34.16.4, §34.11: in pqk1 every signature is classical; a quantum attacker can recover the signing keys from the
  public chain and forge decisions and chain records at any time, so pqk1 protects recorded ciphertext only.
- §34.8: the signed decision is designed as a boundary against cells on other computers and against a server that
  doesn't alter the key-origin code; against a server that does, it is none.
- §34.2: device keys are non-extractable on the native browser path only.
- §34.15.1, §34.15.10: a client makes visible that pqk1's key exchange is hybrid post-quantum and its signatures are
  classical, and that c1 is classical.
- §34.15.8: the shared vectors passed in Node, in Chromium 153 and in Firefox 155 on the bundled path; no person has
  used a human-cell device in any browser; the native path is intended, not shown to work end to end. No You cell
  device in WebKit browsers until their vectors pass; an iPhone or iPad may be the cross-device authenticator of a
  level-1 credential.
- §2.6, C-3, §9.5: the peer record limits a channel between cells and doesn't remove it; sealed frames are end to end
  against the relay, with the registry trusted for keys.
- §34: a held message is released on a signed decision, at the cell's terminal, or, in reduced isolation, by the agent.
- §25, §26.7: the unattended-cell rule is enforced in grants mode only.
- §25.4, §25.6, §25.12, §26.12: each proxy reports its own same-mesh local rules for display only.
- §20.2, §20.4, §20.9, §20.10: the claim page shows the address a claim was started from; the claim record holds
  `host`, `platform` and `observed_ip`, erased and dropped with the claim and never exported.
- §34.5: a cell's keys are a keys document on their own route, and the peer record carries `keys_ref`; the cell-key
  check words hash the raw 32-byte Ed25519 instance key.
- §34.6.2: "passed every check", which sets a device's reply AEAD, means the frame checks of §34.6.4, per device, even
  when the decision the frame carries is then refused. §34.9: a level-2 device with a roaming credential is asked
  whatever its keystore and kind. §34.17.1: a level-3 device's keystore is informative.
- §26.7, §28.3, §28.4, §28.9: a harness reports its launch mode and MAY report what became of a delivered message and
  take a4sx's notice into a send's result. §38: `harness` is an open string.
- §5.2, §5.3, §5.11, §6.2, §8.1, §14, §2.2, §3.2: four candidate kinds; a 140-character `reason` for archiving a mesh
  and denying a join request, 280 for declining or ending a federation; only the proposing side withdraws a federation
  proposal (the receiving side's `DELETE` is `403 proposer_side`); `not_open` is 403 for an open join without a link
  and 400 for a link that combines open join with not discoverable; a transfer starts and is accepted only on the
  confirm page; an admin invite from a browser sign-in opens a confirm intent; a removed member rejoins through an
  invite made after the removal or an approved request, and only a bound invite or an approved request lifts the
  removal marker.
- §33.4: a registry uses no cell's registry data, of any kind, for model training.
- §34.16.1: a registration whose challenge isn't the `reg/2` value is refused (`presence_challenge`).
- §34.16.5: a test snapshot is refused outside a test deployment and never gives `decide`.
- §34.17.2: one list of the human-cell flows of this version. Level 1 is a root or an add made through the
  computer's ceremony window with a cross-device authenticator, or a root made in a phone's own browser. Every hand-off
  flow is specified but a registry MUST NOT serve it and a tab MUST NOT offer it in this version.
- §34.1, §34.18: the removal email on every path that deletes a human cell, with its texts per path and a recently
  added device named; the chain is deleted in the same write, also in a merge.
- §2.2, §3.2, §6.2: an unbound invite readmits a removed person but keeps the marker, so a merge leaves them out; an
  invite older than the removal is `409 member_removed`.
- §17.1 and §18 are normative.
- §34.17.2: level 1 is registered through the computer's ceremony window with a cross-device authenticator (the
  phone through the browser's QR code); a passkey made on the computer stays level 3. Nothing is attested at level 1,
  and the text says what that allows and what shows it. The phone-device add and the read-only new-device add, which
  run an a4sx page on the phone, are specified but off until the hand-off reply is authenticated.
- Restart and storage behaviour is stated as observable rules (§2, §5.6, §17.5, §20.2, §26.12, §30.2, §32.3, §34.4,
  §34.16.5, §34.17.2, §37.4).

## v0.12.3

Security statements, contradictions between sections and several rules were reworked; the entries below list them.

Added
- `409 email_required` (reasons `no_verified_address`, `not_queued`, §34.14): on an account that signs in only with
  GitHub, a record that gives `decide` to or through a touch-only key is refused when the add-notice email can't be
  queued; the email is queued and the record written in one transaction (§34.17.6).
- The person check of a pinned root (§34.3): the person types all eight check words at the first pin and at every
  re-pin; the `pin` command goes through the cell's running proxy, the fetched root must equal the cell's pin, every
  pin carries a `pin_id`, and the confirmed mark stores the hash of what was confirmed. `forget-pin` is specified.
- Eight check words for every word display: roots, cell keys (the hash now includes a label, `mesh_id` and
  `instance_id`) and devices (§34.3, §34.5, §34.17.2, §34.17.5). Words that are shown but not typed identify; they
  don't authenticate.
- One review rule for signed decisions (§34.11): experimental and opt-in, never on by default, and no version is
  called stable before an independent review. They count only at a proxy started with `--hold-for-approval` and with
  a confirmed pin.
- A credentialed level-2 CLI device on a same-user keystore receives approval requests like every level-2 device
  (§34.9).
- The agent threat list names approval requests sealed to a same-user keystore, the inbox at rest and browser device
  keys at rest (§34.10, §34.11).
- §8.8 opens with a status line: cells run in the reduced-isolation tier (c) today, and no released client offers
  tier (a). The takeover of a cell that isn't running and driving a signed-in browser are stated under §8.8 (c); its
  "can't" list holds only for a plain `--mesh` launch with no saved sign-in. A third warning text covers a `--cell`
  launch that keeps sign-ins.

Changed
- The claim page (§20.15, §20.1, §20.3): the user code is always typed; there is no one-click pre-filled link and no
  same-computer hand-off. The claim answer no longer carries `verification_url_complete`, so an older CLI falls back
  to the bare link and the code; a current CLI prints the bare link and the code and opens the bare link.
- §9.5 names the relay as the one forwarding route and says what it reads (the cleartext routing header of a sealed
  frame). §24.3 states that, against the operator, confidentiality and integrity rest on the registry not
  substituting keys.
- The federated peer listing is served as §5.7 says (§2.6, §7.2, §8.3, §10.5, §10.7).
- `a4sx-hc-pqk1` is the suite of every new human cell; `a4sx-hc-pq1` is specified and not enabled (§34.15).
  `tpm` attestation is not accepted (§34.16.1); a synced passkey can't be level 2 but decides at level 1.
- `frame_max` in a device's `ready` (§34.6.4, §34.7); the offline backlog (§28.8, §28.10); `a4sx mesh peers` (§26).
- The wake sender's share is normative and `sender_cap` is in every answer list (§37.2–§37.4).
- The hard rule on unattended cells is "Limit who reaches unattended cells" (§25, §26.7).
- Client texts: the three reduced-isolation warnings (§8.8 (c)), the join confirm text (§3.4), the relay notice
  (§24.5), the policy-switch confirm texts (§26.19), the held-message texts (§34.8), the new-device notices and the
  device list with eight words (§34.17.2, §34.17.5), the presence refusal (§34.15.10), the You-tab no-address line
  (§34.17.2), the touch-only warning (§34.17.6) and the `pin` / `forget-pin` prompts (§34.3).
- Several "never" sentences are stated as MUST NOT (§5.6, §7.3, §8.5, §12.3, §19, §24.2, §24.9).

## v0.12.2

Added
- The handoff routes for a phone and for a new device (`POST /me/mesh/human/handoff`, `…/redeem`, `…/reply`,
  `…/collect`, `…/new-device`, `…/fetch`, `…/status`, §34.17.2).
- The sealed body `decision_result` (§34.6.5, §34.9); holds re-offered to a newly added decider.
- The person-scoped reach routes (`POST /me/mesh/human/reach`, `DELETE /me/mesh/human/reach/{instance_id}`, confirm
  action `human_reach`) and reach holds (`GET /me/mesh/reach-holds`, `POST /me/mesh/reach-holds/{hold_id}/lift`,
  confirm action `reach_hold_lift`, `404 reach_hold_not_found`, §34.1, §33.5).
- `details.reason: "record_time_ahead"` on `400 bad_chain` (§34.16.1); `details.reason: "signin_not_recent"` on
  `409 needs_signin` (§34.4); the optional `why` on removed peer entries (§35.3).
- U2F-only security keys at level 2 (`fido-u2f` attestation, identified by its ACKI); a touch-only level-2 key may
  be a root (§34.16.1, §34.17).
- Two browser paths behind one composition: native WebCrypto in Chromium, bundled, hash-pinned JavaScript
  primitives elsewhere, each stated where people see it; `pq1` stays off (§34.15.8).

Changed
- A credentialed `upgrade` is checked by equality with the stored presence; its creation and attestation are not
  checked again (§34.17.1).
- A stale FIDO snapshot never freezes existing level-2 authority and blocks only new level-2 registrations;
  attestation certificates are checked at the registration's signed `at`; every verdict but compromise is judged
  again when the snapshot or release changes (§34.16.5, §34.17.3, §34.17.4).
- A recent sign-in is decided by `auth_time`, fail-closed, per identity provider; the new-device email is mandatory
  when the account has a verified address (§34.4, §34.17.2).
- The `cell_paused` message (§35.6); the member list (§34.1); role changes against an owner-only cell (§34.1, §33.5).
- The default AEAD toward a browser device is AES-256-GCM (§34.6.2).

## v0.12.1

Added
- Approval levels (§34.17): level 1 a phone passkey (may decide, user verification on every decision), level 2
  verified hardware (direct attestation against the pinned FIDO snapshot and the AAGUID allow-list), level 3 any
  other passkey on the computer (read only). Records state `presence.level`; the registration challenge is `reg/2`.
- `presence.authenticator: "phone"`, the `bad_chain` reasons `presence_level` and `phone_ticket`, the route
  `POST /me/mesh/human/phone-ticket` and the header `A4sx-Mesh-Phone-Ticket` (§34.17.2).
- The `pad` body field (§34.6.5); the peer-record field `tool_answers` (§32.5).
- `kind` means the cell kind (§38): the overview's `harness` and `cell_kind` fields; `cell_kind` on every activity
  row that names a cell.
- The chain answer carries `key_origin`, pinned with the root (§34.3).
- Vectors PQ-12…PQ-14 and negatives up to PQ-N61 (§34.17.7).

Changed
- The registry's FIDO snapshot, re-gating at release and on forward, the registry's check order, suites of added
  devices, c1 chains, the ticket route and its headers, events and limits, no wake hooks on a human cell, close
  codes, and merges (human cells are revoked, never copied) were settled (§34.2–§34.18).
- The registry refuses every `pq1` record (`suite_pq1_not_yet`, §34.13).
- The skew for sealed frames and decisions is 60 s, for PoP and auth ±120 s (§34.6.4); level-2 attestation is
  checked at decision time (§34.17.3); `sender.person` is a person handle and a hold can end `refused` (§34.9);
  approval requests go only to level-1 and level-2 `decide` devices.

## v0.12

Added
- The human cell (§34): a person as a cell (`kind: "human"`, one per person per mesh, its id derived from its root
  key); a signed device chain the registry only stores and serves; per-person pins with check words; device
  authentication; a cell's keys signed by its instance key; sealed frames (HPKE, RFC 9180), the relay operations
  `op=human` and `op=post`; holds released in the terminal or by a signed decision; suites; presence for `decide`.
- The per-cell pause (§35), quantum-safe encryption on links (§36: `pq_tls`, `links.require_hybrid`, the close code
  `classical_link`) and wake hooks (§37).
- Test vectors `vectors/human-cell-v1.json` (c1) and `vectors/human-cell-pq1.json` (pq1, pqk1).

Changed
- Member-token routes answer `member_token_required`, never `auth_invalid`, to a session or key (§4, §6.2).
- The exact bytes of the registration `proof` (§5.6).

## v0.11
- Managed browser cells: the cell kind (`agent` · `browser`), the browser cell's reach and training field (§33).

## v0.10
- The mesh dashboard's held-message count: the optional `held` field of the peer record and the `accepts`
  advertisement (§32).

## v0.9
- Delivery receipts (§28), the delivery time limit (§28.8), sender notices (§28.9) and the backlog for offline
  cells (§28.10); cell provisioning tokens (§29); starting a cell on another computer (§30).

## v0.8
- Deployment limits and the default traffic policy for meshes of more than one person (§27, §31).

## v0.7
- Access control with grants, groups and the cell matrix (§26): the grants document, its compilation into signed
  per-cell rules enforced by both proxies, the unattended-cell rule, the reply rule, versions, the change log and
  rollback, the policy editors and the CLI; the relay's pairing check and grants across federations.

## v0.6
- Access control with tags and the effective policy (§25): `POST …/tags`, `GET …/policy/effective`,
  `GET …/policy/changes`, `policy_rev`, the read-only Policy tab and the editor's Cells view; the open-meshes switch.

## v0.5
- The a4sx relay (§24): a WebSocket route, the list claim `relay`, the endpoint kind `relay`, four error codes and the
  `path` field of the proxy's local peer view.

## v0.4
- Traffic policies (`open` · `own` · `closed`, §23): one mesh field, one route, one list claim, one peer-record field
  and an optional flows-file list.

## v0.3
- The mesh console (§17), workspace links, transfer, export and erasure (§18), cell-first pairing (§19), cell claims
  (§20) and cell model access (§21, deployment-specific).

## v0.2
- LAN direct dial (§8.1a).

## v0.1
- Meshes, members, invites, join requests, instances, peer records, member and link tokens, revocation lists,
  rendezvous, federation and merge (§1–§16).

SF12/SF13 fold-in: RGI-safe presentation fixtures PQ-24…PQ-26/PQ-N79…PQ-N84 and reference presentation checks; SF6 durable replay/readback wording retained.
