<!-- SPDX-License-Identifier: CC-BY-4.0 -->
# Threat model: a person who writes to AI cells and approves for them

For reviewers and for customers' security people. "§" means `spec/mesh-registry-v0.12.md`, version 0.12.48. **Nobody outside has reviewed this design yet** (§34.11). Until then, read every "holds" below as our claim.

## What it is about
An AI cell is an AI program on somebody's computer, connected to a mesh. It can ask its person: "May I do this?" The person answers in the browser and confirms with a passkey. We protect two things:
1. Nobody but the person makes a cell act on a yes.
2. Nobody but the person and the cell reads what they write to each other.

## The parts and the boundaries
```
 PERSON'S BROWSER                          OPERATOR'S SERVERS
+--------------------------------+        +------------------------------+
| main website                   |<------>| website, sign-in             |
|  +-- boundary 1 -------------+ |        | registry: who is who         |
|  | key origin (own address): | |  code  | relay: passes on sealed      |
|  | keys, texts, buttons      |<---------|        messages              |
|  +-----------+---------------+ |        +--------------+---------------+
+--------------|-----------------+                       |
     PASSKEY (boundary 2)                          boundary 3
     computer, phone or key                              |
                                          +--------------+---------------+
 OTHER CELLS, OTHER PEOPLE                | PERSON'S OR CELL'S COMPUTER  |
     |                                    | cell's proxy: checks a yes   |
     +---- boundary 4: access rules ----->| ..... boundary 5 .....       |
                                          | the cell's AI                |
                                          +------------------------------+
```
The **key origin** is a separate web address that holds the person's keys, shows what is to be approved and signs it (§34.10).

Boundary 5 is dotted because **it doesn't hold today**: the AI runs with the same rights as the proxy (§8.8 (c)). One operator runs all servers, also the one that delivers the key origin's code (§34.10).

## Who trusts whom, and for what

| Who | Trusts | For what | Section |
|---|---|---|---|
| Person | key origin's code, and so the operator | shows the true text, signs only that | §34.10 |
| Person | passkey device | signs only after a touch or an unlock | §34.16.4 |
| Key origin | not the main website | gives it no text and no key | §34.10 |
| Proxy | its stored copy of the person's identity, once confirmed | which devices may approve | §34.3, §34.9 |
| Proxy | registry | who is who at first sight; current lists | §4.7, §26.17, §34.11 |
| Everybody | relay | only that it delivers | §34.7, §34.11 |
| Cell | another cell | nothing beyond what both proxies' access rules allow | §26.6 |
| Cell | its own AI | today: everything on that computer | §8.8 (c) |

## What each attacker can do

| Attacker | Can | Still holds | Doesn't hold |
|---|---|---|---|
| **Another cell or person** in the mesh | send what the rules allow; try to talk an AI into a misleading question | its message is never the person's yes (§34.9) | the page can't see that a question misleads (§34.21.11) |
| **Relay or registry**, key origin's code untouched | see who writes to whom, when and how much; delay or drop; hold back news of a removed device | after a confirmed connection: can't read, can't make a yes, can't bring back an older device list (§34.3, §34.11) | it can swap keys the first time they are seen, unless the person compares the words (§34.3, §34.5). A cell that never heard of a removal still accepts that device (§34.11). Between AI cells the registry stays the root of trust (§26.17) |
| **Operator, or whoever controls its servers** | deliver changed code for the key origin | the passkey's private key stays in the passkey | **texts and approvals: no protection** (§34.10) |
| **Script on the main website** | lay something over the frame | can't read the text, press the buttons or get a signature from the key origin (§34.10) | overlays aren't excluded (§34.10) |
| **Program on the person's computer** | read stored texts and often the device's keys; ask the passkey for an unlock when the person expects one | without a touch or an unlock there is no signed yes (§34.16.4) | each stolen touch or unlock can become one yes of its choice; the screen can show something else (§34.17.6) |
| **The cell's own AI** | change its proxy, its rules and stored identities | cells on other computers still check what they receive (§8.8 (c)) | **it needs no yes at all on its own computer** (§34.8) |
| **Thief** of a session, a mailbox or a removed device | what that session allows; read what the removed device had stored | a new approving device also needs an unlock by a device that may add it (§34.17.4) | where a touch-only key may approve, any touch is a yes, whoever gives it (§34.17.6) |
| **Later: a large quantum computer** | forge the signatures, which are classical (§34.16.4) | recorded messages are meant to stay closed (§34.11) | approvals made with today's signatures (§34.16.4) |

## Rules that hold as long as the proxy is intact
- **Doubt means no.** No answer, an error, an old device list or an old revocation list allows nothing (§4.7, §34.9).
- **One yes, one thing.** A yes covers exactly one item for one cell and counts once (§34.6.4, §34.9).
- **Pausing or removing works against the person's own devices too.** A cell takes no yes from a device it knows to be removed, or from a paused person's cell (§34.9, §35.3).
- **A chat line is not an answer** to a question (§34.21.5).
- **A held message has a fixed end.** It is set when the hold begins, at most 15 minutes later. A yes after that counts for nothing (§34.8).

## What we don't promise
- **Protection against a hostile AI on the same computer.** Approvals protect against mistakes, other cells and other people (§34.8).
- **Protection against our own server delivering false code (§34.10).**
- That a yes proves what the screen showed. It proves a touch or an unlock (§34.16.4).
- That "another device" was a phone. Nobody can check that (§34.17.6).
- That stored texts are safe from programs on the same computer. The browser keeps them up to 30 days (§34.10).
- Secrecy about who writes to whom, and when (§34.11).
- That "connected" always means the person's own computer. Whoever makes the link holds its key. If a dishonest registry or a stranger gets the person to open and confirm a link of theirs, the page shows "connected" for a computer that isn't the person's (§34.22).

## What exists and what is planned (December 2026)

| Part | State |
|---|---|
| Device list, key origin, sealed messages, connecting with eight words | Code exists. Switched off in our public service. The computer's side needs Linux |
| A signed yes or no about a **held message** (§34.9) | The same; also experimental and off by default in the client |
| Chat with one's own cells (§34.19) | First version. Switched off in our public service |
| Connecting by a link or a command (§34.22) | Part of the server's side only. Can't be used |
| Approving what an AI wants to **run**, answering its questions, the rule "phone or security key only", unlocking to write (§34.21) | **Planned.** In no program yet |
| Separating the AI from its proxy for cells (§8.8 (a), (b)) | Specified. No released client offers it for cells |
| Quantum-safe signatures (§34.15.8) | Specified, not enabled. They stay off until an independent review has covered them (§34.11) |
| Outside review | **Not done.** Signed approvals stay experimental and off by default until then (§34.11). A suite or signature method that the review leaves out stays off. |

When the planned parts arrive, two things change. A computer's own passkey may approve by default, also for the person's cells on other computers. And one unlock opens writing in the person's name for up to 12 hours, or 1 hour at a cell that works without asking. A program on the computer that steals one unlock gets one of the two. The rule "phone or security key only" (`strong`) is the way to avoid that (§34.21.7, §34.21.11, §34.21.12).

Open items: `KNOWN-ISSUES.md`. To report a weakness: `SECURITY.md`.
