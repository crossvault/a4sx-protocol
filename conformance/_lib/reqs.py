# SPDX-License-Identifier: Apache-2.0
"""The requirements this suite checks, each with the spec section it comes from (a4sx mesh registry spec, written against
v0.12 and updated for v0.12.5: a subset, see conformance/README.md).

Every test carries `@pytest.mark.req("<id>")` with ids from this table; collection fails on a test without one or
with an unknown id, and on a covered requirement no test names. A requirement this skeleton does not check yet has a
`gap` (the reason), and `test_99_gaps.py` reports it as an explicit skip, so the results never hide a hole.

`kind`: `server` (a registry answers it), `offline` (a pure function of the published vectors), `client` (proxies
and clients; this suite can't observe it against a registry), `suite` (the suite's own hygiene). `provisional`: the
requirement's spec section is newer than its test; the results say so.
"""
from __future__ import annotations

from dataclasses import dataclass

SPEC = "a4sx mesh registry v0.12.5"


@dataclass(frozen=True)
class Req:
    id: str
    section: str
    text: str
    kind: str = "server"
    gap: str | None = None
    provisional: bool = False


_R = Req
REQUIREMENTS: tuple[Req, ...] = (
    # ---- wire format and the error envelope ----------------------------------------------------------------------
    _R("MR-WIRE-1", "§6.1", "Every non-2xx answer is the error envelope {error: {code, message, details, request_id}} "
                            "with a stable snake_case code."),
    _R("MR-WIRE-2", "§4.6", "The JWKS is public at /.well-known/a4sx-mesh-jwks.json with Cache-Control public, "
                            "max-age=300; each key has kid, kty RSA, alg RS256, use sig and at least 2048 bits."),
    _R("MR-WIRE-3", "§5.0, §7.3", "A mesh the caller can't see answers 404 mesh_not_found, the same as a missing one."),
    _R("MR-WIRE-4", "§1.5", "Ids are a type prefix plus 32 lowercase hex characters."),
    _R("MR-WIRE-5", "§1.5", "Timestamps are RFC 3339 UTC strings with a Z suffix."),
    _R("MR-WIRE-6", "§1.5, §5.0, §14", "A body over its route's cap (16 KiB, except the routes §14 lists) answers "
                                       "400 body_too_large."),
    _R("MR-WIRE-7", "§6.1, §14", "A 429 carries details.retry_after_s and a Retry-After header.",
       gap="can't be triggered safely against a shared target without flooding it"),
    _R("MR-WIRE-8", "§6.1, §6.2", "503 warming carries Retry-After and the cell runtime routes answer first.",
       gap="needs a registry that is restarting"),
    _R("MR-WIRE-9", "§16", "Clients and proxies ignore unknown JSON fields and token claims.", kind="client",
       gap="a client requirement; this suite targets registries"),
    # ---- instances, member tokens, proof of possession -----------------------------------------------------------
    _R("MR-INST-1", "§5.6, §2.5", "Registering an instance answers 201 {instance} with an ins_ id and the aid sent."),
    _R("MR-INST-2", "§5.6", "Registering the same active key again answers 200 with the same instance (idempotent)."),
    _R("MR-INST-3", "§2.5, §6.2", "An aid that isn't derived from pop_spki answers 400 bad_aid."),
    _R("MR-INST-4", "§2.5, §6.2", "A pop_spki that isn't an Ed25519 SPKI answers 400 bad_pop_key."),
    _R("MR-INST-5", "§5.6, §4.3", "A registration whose proof doesn't verify answers 401 pop_invalid."),
    _R("MR-TOK-1", "§4.4, §4.6", "The member token is a compact JWS, alg RS256, typ a4sx-mesh-member+jwt, a kid "
                                 "published in the JWKS, at most 2 KiB, and its signature verifies."),
    _R("MR-TOK-2", "§4.4", "Member token claims: aud = mesh_id (a string), sub = instance_id, aid derived from the key, "
                           "cnf.spki_s256 of the key, mbr, role enum, jti, exp = iat + 600."),
    _R("MR-TOK-3", "§5.6", "The mint answers {member_token, exp, link_tokens_url, revocations_url, jwks_url}."),
    _R("MR-POP-1", "§4.3", "A PoP whose ts is outside ±120 s answers 401 pop_invalid."),
    _R("MR-POP-2", "§4.3", "A PoP nonce seen in the last 5 minutes for that instance answers 401 pop_invalid."),
    _R("MR-POP-3", "§4.3", "A PoP signed over another body or path answers 401 pop_invalid."),
    _R("MR-POP-4", "§4.3", "A PoP whose instance_id isn't the token's sub answers 401 pop_invalid."),
    _R("MR-POP-5", "§4.3", "A member-token request without a PoP header answers 401 pop_invalid."),
    # ---- peer records -----------------------------------------------------------------------------------------------
    _R("MR-PEER-1", "§5.7, §2.6", "PUT peers/self answers 200 {record, expires_at, unverified, claimed}; the record "
                                  "carries the registry-copied mesh_id, instance_id, aid, name, pop_spki_s256."),
    _R("MR-PEER-2", "§5.7, §2.6", "ttl_s defaults to 600 and must be 60–3600 (else 400 bad_field)."),
    _R("MR-PEER-3", "§2.6, §6.2", "A publish whose seq isn't above the stored one answers 409 stale_seq."),
    _R("MR-PEER-4", "§5.7", "An unknown field in a publish answers 400 bad_field."),
    _R("MR-PEER-5", "§5.7, §2.6", "Another cell of the mesh sees the record in GET peers; records carry no free-form "
                                  "field."),
    _R("MR-PEER-6", "§5.7, §8.3", "DELETE peers/self answers 204 and a diff from an earlier cursor lists it removed."),
    _R("MR-PEER-7", "§5.7, §6.2", "A bad peers query (wait outside 0–25) answers 400 bad_query."),
    _R("MR-PEER-8", "§5.7", "A peers long-poll with no change returns after about `wait` seconds."),
    _R("MR-PEER-9", "§8.1, §6.2", "An unknown candidate kind answers 400 bad_endpoint; more than 16 candidates answer "
                                  "400 too_many_candidates."),
    _R("MR-HELD-1", "§32.2, §15", "The publish answer carries accepts: [\"held\"] exactly while the server takes "
                                  "`held`; while it doesn't, `held` is an unknown field (400 bad_field)."),
    _R("MR-HELD-2", "§32.1", "A valid held {n, oldest_ts} is accepted; n: 0 and absence both mean nothing held."),
    _R("MR-HELD-3", "§32.1", "A malformed held answers 400 bad_field with details.field held, held.n or "
                             "held.oldest_ts, and the rejected value is never echoed."),
    _R("MR-HELD-4", "§32.3", "The count is never served in any peer view, the publisher's own echo included."),
    _R("MR-HELD-5", "§32.3", "The count is kept in memory only, never stored, logged or put in an event.",
       gap="not observable from outside the registry"),
    _R("MR-KEYS-1", "§34.5, §32.2", "`keys` is sent only after `accepts` lists it; before that it is an unknown "
                                    "field (400 bad_field)."),
    _R("MR-KEYS-2", "§34.5", "Published `keys` are checked (pop_spki hash, key rules, ksig: else 400 bad_field "
                             "keys) and served unchanged to every viewer, or referenced by `keys_ref` (§34.15.5)."),
    _R("MR-KEYS-3", "§34.15.5, §15", "The keys document route: `PUT …/cells/self/keys` (member token + PoP) checks "
                                     "every entry (else 400 bad_field keys), answers {keys_ref: {hash, kseq}} with "
                                     "hash = b64u SHA-256 of JCS(keys), and the cell's record then carries that "
                                     "`keys_ref` and no `keys`; with the human cell off the route is an unknown "
                                     "path."),
    # ---- revocations ------------------------------------------------------------------------------------------------
    _R("MR-REV-1", "§4.7, §4.6", "GET revocations answers {lists: [jws]}; each list is RS256, typ "
                                 "a4sx-mesh-revocations+jwt, a published kid, and verifies."),
    _R("MR-REV-2", "§4.7", "List claims: aud = mesh_id, integer seq, mesh_status active, entries [{kind, id, at "
                           "(integer)}], feds, kids_revoked, exp = iat + 900."),
    _R("MR-REV-3", "§4.7", "Deleting an instance writes an `instance` entry within 5 s, with `at` not before the "
                           "change, and the list's seq grows."),
    _R("MR-REV-4", "§4.7, §6.2", "A revoked instance's token answers 403 member_revoked on member-token routes, and a "
                                 "mint for it 403 instance_revoked."),
    _R("MR-REV-5", "§4.7", "A revocations long-poll (since, wait) returns by `wait`."),
    _R("MR-REV-6", "§5.8", "GET link-tokens answers {link_tokens: [...]}, empty while federation is off."),
    _R("MR-REV-7", "§4.8", "Verifiers fail closed on a stale list, a lower seq or an unparsable entry.",
       kind="client", gap="a proxy requirement; needs a proxy-under-test harness"),
    # ---- receipts (§28) ---------------------------------------------------------------------------------------------
    _R("MR-RCPT-1", "§28.8", "The own mesh's list carries delivery {v: 1, ttl_s 30–86400, offline} and mesh_name "
                             "when the registry has the delivery setting; partner lists never do."),
    _R("MR-RCPT-2", "§28.8", "PUT delivery refuses a ttl_s outside 30–86400 with 400 bad_delivery_ttl {field, min, "
                             "max}; an unchanged limit answers {delivery, rev}."),
    _R("MR-RCPT-3", "§28.1", "The rcpt op: fixed status enum, at most four per message, none after a final one, "
                             "inbox never after held.", kind="client",
       gap="proxy to proxy; needs a proxy-under-test harness"),
    _R("MR-RCPT-4", "§28.2", "rcpt is negotiated by caps; an older peer is told 'not confirmed', never 'delivered'.",
       kind="client", gap="proxy to proxy; needs a proxy-under-test harness"),
    _R("MR-RCPT-5", "§28.5", "A link that closes with unconfirmed messages reports each one lost at once; no receipt "
                             "in 120 s reports 'not confirmed'.", kind="client",
       gap="proxy to proxy; needs a proxy-under-test harness"),
    _R("MR-RCPT-6", "§28.8", "Messages carry exp; a receiver refuses a late one with rcpt expired/ttl.",
       kind="client", gap="proxy to proxy; needs a proxy-under-test harness"),
    # ---- holds and the human cell (§34) -----------------------------------------------------------------------------
    _R("MR-HOLD-1", "§34.8", "A person hold lasts at most 900 s (or the delivery limit) and ends expired.",
       kind="client", gap="a proxy requirement; needs a proxy-under-test harness"),
    _R("MR-HOLD-2", "§34.9, §34.12", "A decision counts only when bound to the hold, the item hash, the cell, a live "
                                     "decide device, a fresh confirmed chain and capped exp (vectors HC-3, "
                                     "HC-N20…N33).", kind="offline"),
    _R("MR-HOLD-3", "§34.1, §34.2, §15", "While the human cell is off its routes are unknown paths; while on, a chain "
                                         "read for a cell the caller can't message answers 404 peer_not_found."),
    _R("MR-HOLD-4", "§34.7", "op=post checks reach (404 peer_not_found) before presence (409 human_offline).",
       gap="needs a WebSocket client; not in this skeleton"),
    _R("MR-HOLD-5", "§34.4", "Device PoP and the post-upgrade challenge (4006 auth_failed after 10 s).",
       gap="needs a human cell and a WebSocket client; not in this skeleton"),
    _R("MR-HOLD-6", "§28.4", "A receiver predicts holds from its launch and answers held at once.", kind="client",
       gap="a proxy requirement; needs a proxy-under-test harness"),
    # ---- wake hooks (§37; still marked provisional) -------------------------------------------------------------
    _R("MR-WAKE-1", "§15 (flag rule), §37.2", "While wake hooks are off, every wake route answers like an "
                                                   "unknown path.", provisional=True),
    _R("MR-WAKE-2", "§35.3, §37.3", "A wake aimed at an instance the caller can't message (unknown, or itself) "
                                         "answers 404 peer_not_found.", provisional=True),
    _R("MR-WAKE-3", "§37.3", "A wake for a cell without a hook answers 409 wake_unavailable.", provisional=True),
    _R("MR-WAKE-4", "§37.3", "A wake request with a body other than {} answers 400 bad_field.",
       provisional=True),
    # ---- refusals (§6.2 exact codes) ---------------------------------------------------------------------------------
    _R("MR-ERR-1", "§6.2", "No Authorization header on a member-token route answers 401 auth_missing."),
    _R("MR-ERR-2", "§4, §6.2", "An Authorization header that isn't Bearer answers 401 auth_invalid, and on a "
                               "member-token route 401 member_token_required."),
    _R("MR-ERR-3", "§6.2", "An account key on a member-token route answers 401 member_token_required."),
    _R("MR-ERR-4", "§6.2, §4.8", "A member token whose signature fails answers 401 member_token_invalid."),
    _R("MR-ERR-5", "§6.2", "A member token on a route that isn't a member-token route answers 401 auth_invalid."),
    _R("MR-ERR-6", "§6.1", "A client that sees an unknown code treats it by its HTTP status.", kind="client",
       gap="a client requirement; this suite targets registries"),
    # ---- pause (§35) ---------------------------------------------------------------------------------------------------
    _R("MR-PAUSE-1", "§35.5, §15", "While the pause is off, the route answers like an unknown path."),
    _R("MR-PAUSE-2", "§35.2", "The body is exactly {\"paused\": true|false}; anything else is 400 bad_field."),
    _R("MR-PAUSE-3", "§35.2", "An instance the caller can't see answers 404 instance_not_found."),
    _R("MR-PAUSE-4", "§35.1, §35.2", "The own person pauses at once: 200 {instance_id, paused: {at, by: person}}; "
                                     "pausing again keeps the first pause."),
    _R("MR-PAUSE-5", "§35.2", "A key other than the cell's own cell key answers 403 scope_denied."),
    _R("MR-PAUSE-6", "§35.3", "While paused, a mint answers 403 cell_paused and the cell's held token gets 403 "
                              "cell_paused on member-token routes."),
    _R("MR-PAUSE-7", "§35.3", "While paused, other cells' peer views omit it and the list carries an instance "
                              "entry for it."),
    _R("MR-PAUSE-8", "§35.2", "Resume: a fresh browser sign-in answers 200 paused: null; any other session 409 "
                              "needs_signin with a confirm_url; resuming a cell that isn't paused changes nothing."),
    _R("MR-PAUSE-9", "§35.2", "Another member, an admin or the owner answers 403 not_cell_owner."),
    _R("MR-PAUSE-10", "§35.3", "A wake request aimed at a paused cell answers 404 peer_not_found."),
    _R("MR-PAUSE-11", "§35.2", "The cell's own cell key pauses (by: cell) but never resumes (403 scope_denied).",
       gap="needs a cell-first cell key (§19.5) in the test credentials"),
    _R("MR-PAUSE-12", "§35.2", "A resume intent opened for an earlier pause answers 409 pause_changed.",
       gap="needs a browser confirmation of an intent"),
    # ---- the human-cell vectors (§34.12), offline -------------------------------------------------------------------
    _R("MR-HC-0", "§34.12", "The vector file is the published one (format v 1, clock, BIP-39 list hash).",
       kind="offline"),
    _R("MR-HC-RFC", "§34.12, RFC 9180 A.1.1/A.2.1", "HPKE base mode opens the RFC 9180 X25519/HKDF-SHA256 cases "
                                                     "(AES-128-GCM and ChaCha20-Poly1305).", kind="offline"),
    _R("MR-HC-1", "§34.6.3, §34.6.4", "HC-1: a cell to human frame per live device (ChaCha20-Poly1305) recomputes "
                                      "and opens.", kind="offline"),
    _R("MR-HC-2", "§34.6.2", "HC-2: the same with AES-128-GCM.", kind="offline"),
    _R("MR-HC-3", "§34.9", "HC-3: a decision opens and passes the decision checks against HC-4.", kind="offline"),
    _R("MR-HC-4", "§34.2", "HC-4: the device chain, its signing inputs, prev hashes, head, live set and human_iid.",
       kind="offline"),
    _R("MR-HC-5", "§34.3, §34.2", "HC-5: the root fingerprint, its word indices and the device check.",
       kind="offline"),
    _R("MR-HC-6", "§34.4, §34.5", "HC-6: device PoP, device auth and a cell's signed keys.", kind="offline"),
    _R("MR-HC-N", "§34.12", "Each negative vector HC-N1…N37 is refused at the step the spec names.", kind="offline"),
    _R("MR-HC-JS", "§34.12", "A JavaScript run of the vectors passes too.", kind="offline",
       gap="the authors ran human-cell-v1.json in JavaScript in Node, Chromium and Firefox; the runner is not "
           "published (KNOWN-ISSUES.md); Safari was not run"),
    # ---- the suite itself --------------------------------------------------------------------------------------------
    _R("MR-SUITE-1", "suite", "The conformance tree carries no internal host names, addresses, emails, account or "
                              "tenant ids, or local paths.", kind="suite"),
    _R("MR-SUITE-2", "suite", "Every test names a requirement; every requirement is tested or listed as a gap.",
       kind="suite"),
)

BY_ID = {r.id: r for r in REQUIREMENTS}
assert len(BY_ID) == len(REQUIREMENTS), "duplicate requirement id"
GAPS = tuple(r for r in REQUIREMENTS if r.gap)
