# Phase 113: L7 Match launch quality (W12 audit + must-haves)

Version: phase-113 (27 Dec 2026). Plan: launch_plan.md P113. Budget bucket: **$13** (Match W12 audit + 43 rewrites).

## Goal
JEE Match content is fully audited and the remaining flags are resolved. The owner's earlier Match polish asks (from Phase 11/100) are done:
- the "New" badge never covers names;
- the game is smooth on cheap phones;
- light haptics and optional sound;
- a short first-time guide.

## Facts (27 Dec)
- **Content:** the W12 audit of ~2,426 JEE sets is pending; there are 43 tile rewrites; 3 sets have malformed fact ids (P110).
- **Rules:** Match rules v2 with goldens 86/86 must never change.
- **Earlier ask:** the owner earlier asked: "New badge covering physics/chem rings, cheap phone smoothness, sound/haptics, Move Soon badges".

## Functional requirements
- REQ-11301 [always] The system shall run the W12 audit over every JEE Match set within the $13 bucket (spend guard on), recording each verdict: ok, fixed or quarantined.
- REQ-11302 [always] The system shall apply the 43 tile rewrites and fix the 3 malformed fact ids, without changing the rules or the goldens.
- REQ-11303 [event] When a set fails the audit and can't be fixed from verified source cards, the system shall quarantine it (hidden, kept), and no chapter shall drop below its playable minimum; any chapter that would becomes "Coming soon".
- REQ-11304 [always] The system shall never let a "New", level or Soon badge cover a subject name, pill or tab label anywhere in Match (Home ∞ bubble, setup tabs, rings, history).
- REQ-11305 [state] While a round is played on a low-end device (tier from Phase 105/106), the system shall keep board animations on the UI thread and drop decorative effects only.
- REQ-11306 [event] When a pair matches or mismatches, the system shall give a light haptic on native (respecting the device and app setting); the web has none.
- REQ-11307 [always] The system shall offer optional Match sounds (match, mismatch, round end), **off by default**, with a toggle in Match settings; the sounds are tiny local files (≤ 30 KB total) (interpreted).
- REQ-11308 [event] When a student opens Match for the first time, the system shall show a 3-card skippable guide once (how to match, levels, duels).
- REQ-11309 [always] The system shall open the results screen in ≤ 400 ms at 4× CPU, and keep resume, duels, group, rewards (idempotent), daily limits and offline practice unchanged.
- REQ-11310 [always] The system shall validate round results on the server (score within the possible range for the set and time; duplicate submits ignored).

## Quality requirements
```
Q-11301  Tag: Match.Audit
         Scale: JEE sets with an audit verdict
         Meter: audit report
         Must: 100 %
         Plan: 100 %
Q-11302  Tag: Budget.Match
         Scale: $ spent on the bucket
         Meter: ledger
         Must: ≤ 13
         Plan: ≤ 13
Q-11303  Tag: Smooth.MatchBoard
         Scale: board FPS during a round at 4× CPU (web) / low-end tier
         Meter: frame harness
         Must: ≥ 55
         Plan: ≥ 58
```
