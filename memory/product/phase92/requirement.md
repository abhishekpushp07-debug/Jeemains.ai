# Phase 92 (Match W3): content factory v1 + all JEE Physics chapters

Phase version: phase-92 (Match W3 of 30). Map: `/app/memory/product/witdrop/PLAN.md` §3 and §9 W3. Builds on phase 90 (pilot metrics, gates, verifier) and phase 91 (schema v1, importer, packs, rules 1.0.1).

## Goal
Turn the pilot pipeline into a repeatable, cache-safe, supervised **content factory**. Use it to give **every JEE Physics chapter** (29 in the catalog) Match sets that are grounded in live Wit Cards and eligible Rapid Fire questions, playable across level bands, and correct.

## Decisions (orchestrator, under delegated authority)
- **Budget:**
  - Bucket `match-jee-phy`, cap **$12** inside the $100 Match cap.
  - Physics 11 batch A goes first as a canary of 3 chapters. Projected $/set from the canary must keep the full run under the cap, or the run stops and reports.
  - Every run declares its budget and is refused if that is below its estimate, the W1 spend guard.
  - Cache-only rebuilds declare $0.
- **Sources:** only live Wit Cards fields (title, gist, core, formula, insight, trap, shortcut, example, asked_in, beyond_ncert) and served, verified Rapid Fire. No invented facts, and every fact quotes its source.
- **Honest ceilings:** if a chapter lacks advanced source material, its `content_ceiling` stays lower. Levels are never stretched. Advanced-card authoring is a later content-lane job, not this phase.
- **Runtime:** a supervised lane under the existing holds rule, preview flag, disk guard and checkpoint resume.
- **Visibility:** nothing is student-visible.

## Decision log
- Canary: the bucket was raised to $21 (option C).
- q0 standard-physics correctness check added; failing cards are logged in card_review.
- Notation: glyph whitelist; plain subscripts used consistently within a tile and across the chapter canon; denominator brackets; a middle dot where a product could read as a word; ᶿ/⦵ → °.
- Coverage: 11A/11B came in at 30–70%. No top-up; the leftover budget repairs Gravitation, Work-Energy and Thermodynamics first. A median below 60% is a declared deviation, revisited in W8–W10.

## Functional requirements
- REQ-9201 [always] The factory shall cluster each chapter's live cards into concept clusters and build at most one anchor per cluster.
- REQ-9202 [always] The factory shall extract fact pools of up to 10 levelled facts per anchor, each with a verbatim source quote.
- REQ-9203 [always] The tile writer shall emit Unicode math and notation that passes the lint and the 4-line ≥12 px tile-fit gate.
- REQ-9204 [always] Each fact shall carry a level 1–100 and a non-empty level reason.
- REQ-9205 [always] Trap pairs shall be mined from card `trap` fields and Rapid Fire distractors, and kept only when a strong verifier confirms that no trap fact is true of both anchors.
- REQ-9206 [always] Each trap shall carry a correction line of 100 characters or fewer.
- REQ-9207 [always] Q↔A pairs shall come only from served, verified Rapid Fire questions whose answer passes tile fit.
- REQ-9208 [always] Each fact shall be stored only when the strong verifier answers yes to entailed, this-anchor and teaches (verified-only gate).
- REQ-9209 [unwanted] If a chapter-level ambiguity detector finds a fact that fits two anchors in the same chapter, then the factory shall drop it or link the sets with lookalike_key.
- REQ-9210 [always] All output shall enter through the phase 91 importer gates and countgate.
- REQ-9211 [always] The factory shall cache every model call by content key, so a rebuild never pays twice.
- REQ-9212 [unwanted] If spend reaches the bucket cap, then the factory shall stop at the next checkpoint without storing unverified sets.
- REQ-9213 [always] The factory shall run as supervised program `wc_matchfac`, with holds, the preview-only flag, the disk guard and checkpoint resume.
- REQ-9214 [always] Each chapter shall report coverage as the share of its eligible live cards used as a source by at least one stored set.
- REQ-9215 [always] Each chapter shall report its level-band spread: sets per band L1–30, L31–70 and L71–100, plus its content_ceiling.
- REQ-9216 [event] When a chapter's band cannot deal a full anchor cap, the factory shall run one level-band repair pass from unused source material.
- REQ-9217 [always] The factory shall produce a 20-set sample sheet per chapter with quotes, levels, verifier answers and lint status.
- REQ-9218 [always] Each Physics chapter shall have a published pack with a version hash served by `/api/match/v1/packs/{chapter}`.
- REQ-9219 [always] The catalog shall show every JEE Physics chapter with its real set count and content_ceiling.
- REQ-9220 [always] Pilot Laws of Motion sets shall be kept unless the factory produces a strictly verified replacement, and the countgate rule still applies.

## Quality requirements
```
Q-9201 Tag: Content.Correctness
       Scale: % of sampled facts judged correct, stated in source and fitting only their anchor
       Meter: independent strong-model audit of 10 random sets per chapter + orchestrator review of 3 sample sheets
       Must: ≥ 97%
       Plan: ≥ 99%
Q-9202 Tag: Content.Coverage
       Scale: median chapter coverage (REQ-9214)
       Meter: factory report
       Must: ≥ 60% (estimate)
       Plan: ≥ 80%
Q-9203 Tag: Content.Playability
       Scale: chapters able to deal a full cap in L1–30 and L31–70
       Meter: factory report + engine deal check
       Must: 29/29 for L1–30; ≥ 24/29 for L31–70 (estimate)
       Plan: 29/29 for both
Q-9204 Tag: Content.Readability
       Scale: lint / fit / schema failures on stored tiles
       Meter: gates over every stored tile
       Must: 0
       Plan: 0
Q-9205 Tag: Engine.Invariants
       Scale: violations in 200 Python sims per chapter per band
       Meter: sim harness, rules 1.0.1
       Must: 0
       Plan: 0
Q-9206 Tag: Cost
       Scale: $ spent in match-jee-phy
       Meter: wc_spend ledger
       Must: ≤ $12
       Plan: ≤ $8
Q-9207 Tag: Ops.Safety
       Scale: duplicate lane processes, disk-guard breaches, lost checkpoints
       Meter: ps + supervisor + watchdog logs
       Must: 0
       Plan: 0
Q-9208 Tag: Regression
       Scale: existing features or Match v1 routes broken
       Meter: tester regression checks + 31 Match tests
       Must: 0
       Plan: 0
```
