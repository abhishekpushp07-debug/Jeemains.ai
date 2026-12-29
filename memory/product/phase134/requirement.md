# Phase 134: N1 NEET Match content (portal stays OFF)

Version: phase-134 (29 Dec 2026). Plan: [plan_v2_rank_first.md](../plan_v2_rank_first.md) P134 (25 pockets). P133 (phone speed) waits for the owner's working Android build (it needs real APK readings), so P134 goes first (root re-order). The Match engine, rules (RULES_v2), golden vectors and the JEE portal are unchanged: this phase only makes NEET content and keeps the NEET portal OFF.

## Goal
NEET gets Match sets for Physics, Chemistry, Botany and Zoology, built only from verified NEET Wit Cards with the same engine and checks that made JEE Match trustworthy, so P135 can turn NEET Match on.

## Functional requirements
- REQ-13401 [always] The system shall map NEET Physics, Chemistry, Botany and Zoology chapters to Match chapter ids. Shared Physics/Chemistry chapters keep their own NEET ids (never reuse a JEE set as NEET without its own pass).
- REQ-13402 [always] The system shall build each chapter's fact pool only from verified, non-quarantined NEET Wit Cards. Every tile stores its `source_card_id` and the exact source text it was cut from.
- REQ-13403 [always] The system shall cut tiles by code rules (no LLM): term ↔ definition, formula ↔ quantity, organism/structure ↔ function, cause ↔ effect, as the existing JEE factory does.
- REQ-13404 [always] The system shall pack sets by level with the existing packer and RULES_v2. Golden vectors 86/86 must stay green, and NEET sets use the same validator.
- REQ-13405 [always] The system shall run the $0 code validators (tile length, duplicates, near-duplicates within a set, two tiles that could both match, LaTeX/garbage, cross-chapter leaks) and drop or repair every failure.
- REQ-13406 [always] The system shall calibrate a cheap checker on seeded faults (≥ 90 % caught; "two tiles both fit" ≥ 8/10), then run it on every candidate set. A Pro pass applies where Flash flags or on a random 10 % probe.
- REQ-13407 [always] The system shall quarantine failed sets (kept, unserved, with a reason) and never delete them.
- REQ-13408 [always] The system shall write a coverage report per NEET chapter (live sets per level). A chapter with fewer than the minimum sets for a round is "Coming soon".
- REQ-13409 [always] The system shall ship the content as one revertible release behind a flag with the NEET Match portal OFF. Nothing NEET-Match is visible to students in this phase.
- REQ-13410 [always] The system shall record every AI cost in the ledger through features/llm/provider.complete() (with_usage). Cap: $12, from the unused P124 bucket leftovers. The $5.68 reserve stays untouched.
- REQ-13411 [always] The system shall leave JEE Match (sets, boards, rewards, portal, goldens), RF, Rank and everything else unchanged, with integrity118 + bundlecheck118 ALL EQUAL after a proper re-export.

## Quality requirements
```
Q-13401  Tag: Content.Coverage
         Scale: NEET Match chapters (4 subjects) with enough live sets for a full round
         Meter: coverage report
         Must: ≥ 60 % (the P135 gate)
         Plan: ≥ 80 %
Q-13402  Tag: Content.Correctness (breaks: trust)
         Scale: sampled live NEET sets with a wrong pair or two tiles that both fit
         Meter: independent human-style review of 40 random sets (tester)
         Must: ≤ 1 / 40
         Plan: 0 / 40
Q-13403  Tag: Content.Grounding
         Scale: live tiles without source_card_id + source text found in that card
         Meter: script
         Must: 0
         Plan: 0
Q-13404  Tag: Engine.Goldens
         Scale: golden vectors passing
         Meter: test_match_v2_rounds
         Must: 86 / 86
         Plan: 86 / 86
Q-13405  Tag: Budget
         Scale: USD spent
         Meter: ledger
         Must: ≤ $12
         Plan: ≤ $8
```
