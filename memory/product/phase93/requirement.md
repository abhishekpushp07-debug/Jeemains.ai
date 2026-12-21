# Phase 93 (Match W4): factory v2 (cheaper) + JEE Chemistry + JEE Maths

Version: phase-93. This builds on phase 92: factory v1, the gates, the q0 correctness check, the notation canon, soft hyphens and multi-chapter play. See also phase 91 (schema v1, importer, countgate).

## Goal
- Give every JEE Chemistry chapter and every JEE Maths chapter Match sets that are grounded, correct and playable.
- Spend far less per card than Physics did: $0.0081 per card overall, with most of the spend going on cards that produced nothing.

## Budget (owner, 21 Dec 2026)
- `match-jee-chem` has a cap of $44.03: $40 plus $4.03 carried over from Physics.
- `match-jee-math` has a cap of $25.
- Whatever a subject leaves unspent carries forward to the next subject.
- Each subject starts with a canary. Spend stays under the declared plan budget, and the spend guard applies.
- The source base is about 2,853 live Chemistry cards and about 3,032 live Maths cards.

## Factory v2: how cost comes down without losing quality
1. **$0 tileability screen.** Before any paid call, each card is scored: does it have a formula, chip or gist field, a short key-fact line, a trap, or an asked_in? Worked examples, long derivations and procedure-only cards are skipped. Near-duplicate concepts are clustered, and only the best card in each cluster is drafted. Cards that are skipped are logged with a reason.
2. **$0 candidates from structured fields.** Existing verified chip, gist, formula and trap text becomes tile drafts directly whenever it passes lint and fit. The writer model is used only for cards that lack usable short fields.
3. **Tiered verifier.** A cheap model (Flash) answers q0–q3 for every fact first. A fact is escalated to the strong model (Pro) when:
   - Flash answers "no" or is unsure on any question;
   - the fact is a number, ratio, sign or order;
   - it is a trap pair or a correction line;
   - it is a reaction, reagent→product or named reaction (Chemistry);
   - it is an identity, condition or domain (Maths).

   **Calibration on the canary:** Pro re-checks a random 25% of Flash accepts. If Flash agrees on fewer than 97% of those accepts, all facts in that subject go to Pro. Escalation and agreement rates are reported.
4. **Larger batches** per verifier call. Every call is cached by content key, so nothing is paid for twice.
5. **Target:** at most $0.004 per *eligible* card (Must), aiming for $0.003 (Plan). Cost per set is reported.

## Subject notation
- **Chemistry:**
  - Unicode subscripts and charges: H₂SO₄, Fe³⁺, SO₄²⁻.
  - Arrows → and ⇌; state symbols (aq), (s), (g); the standard-state ° symbol.
  - Δ, oxidation states in Roman numerals, and IUPAC names.
  - No structural drawings: condensed formulas or names only.
  - A chapter canon covers symbols such as Kc, Kp, E°cell and ΔrH°.
- **Maths:**
  - ∫, ∑, lim, √, π, sin⁻¹; denominators in brackets; |x|; ⇒ and ⇔.
  - Domain and condition facts such as "x ≠ 0" and "|r| < 1".
  - No matrices or multi-line layouts in tiles; determinants only as named facts.
  - Maths facts must not be pure algebraic rearrangements of their anchor (q3).

## Functional requirements
- REQ-9301 [always] The factory shall run the $0 tileability screen and the cluster de-duplication before any paid call, and shall log every skipped card with a reason.
- REQ-9302 [always] The factory shall turn verified structured card fields into tile drafts at $0, calling the writer model only for cards without usable short fields.
- REQ-9303 [always] The factory shall verify every stored fact with q0 (correct as standard NCERT/JEE), q1 (stated in its source), q2 (fits only this anchor) and q3 (teaches), using the tiered verifier and the escalation rules above.
- REQ-9304 [unwanted] If Flash agrees with Pro on fewer than 97% of sampled accepts for a subject, then the factory shall send all of that subject's facts to Pro.
- REQ-9305 [always] Trap pairs and correction lines shall always be verified by Pro, and shall pass "false of the look-alike".
- REQ-9306 [always] The factory shall apply subject notation canons, the glyph whitelist, the no-"_" rule, question blanks, denominator brackets, the plain-word rule and the soft-hyphen rule, and shall store 0 tiles below 12 px at widths 340 and 430.
- REQ-9307 [always] Every set shall enter through the importer and the countgate. Every fact shall carry a verbatim quote and a live source id. Cards that q0 rejects shall be logged in card_review.
- REQ-9308 [always] The factory shall run as the supervised `wc_matchfac` lane: holds, preview flag, disk guard, checkpoint resume, cumulative plan budget, and a $0 declaration for rebuilds.
- REQ-9309 [always] Each subject shall run in this order: canary of 3 chapters (calibration) → evidence batch to the orchestrator → batches → coverage repair with leftover budget → final report.
- REQ-9310 [always] The per-chapter report shall show eligible cards, coverage of eligible cards, coverage of all cards, sets per band, ceiling, traps, Q↔A, spend, $/eligible card, escalation % and Flash/Pro agreement.
- REQ-9311 [always] The catalog shall list every JEE Chemistry and Maths chapter that has sets. Chapters still at 0 sets show "Coming soon" in the UI.
- REQ-9312 [always] The cross-chapter ambiguity detector shall cover the new chapters, including Physics↔Chemistry overlaps (for example thermodynamics), so that mixed sessions exclude colliding sets.
- REQ-9313 [always] Existing pilot Chemical Bonding sets shall be kept unless they are strictly replaced, and the countgate shall apply.

## Quality
```
Q-9301 Tag: Content.Correctness   Meter: independent audit of 3 random sets × 8 random chapters per subject + orchestrator review of 1 sheet per batch   Must: ≥97%   Plan: ≥99%
Q-9302 Tag: Cost.PerEligibleCard  Meter: wc_spend ledger ÷ eligible cards                                                                       Must: within subject cap (chem $44.03, math $25), reported per card   Plan: Maths ≤$0.004 if Flash calibration ≥97%
# Decision (21 Dec): the Chemistry canary showed Flash at 90% agreement and one real sign error missed, so Chemistry is all-Pro (about $0.009 per eligible card, about $23–25 projected). Quality comes before the self-set $0.004 target.
Q-9303 Tag: Content.Coverage      Meter: median coverage of ELIGIBLE cards per chapter                                                          Must: ≥60%   Plan: ≥75%
Q-9304 Tag: Content.Playability   Meter: engine deal check                                                                                       Must: L20 full cap in every chapter with sets; L50 full cap in ≥80% of chapters
Q-9305 Tag: Readability           Meter: gates over every stored tile                                                                            Must: 0 failures
Q-9306 Tag: Cost.Caps             Meter: ledger                                                                                                  Must: chem ≤$44.03, math ≤$25
Q-9307 Tag: Ops.Safety            Meter: ps, supervisor, watchdog                                                                                Must: 0 duplicate lanes, 0 disk-guard breaches
Q-9308 Tag: Regression            Meter: Match suites + tester regression                                                                        Must: 0 broken
```
