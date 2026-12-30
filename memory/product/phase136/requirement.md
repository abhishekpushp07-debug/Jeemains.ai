# Phase 136: NEET Match round 3 on the Emergent key ($40), "world best"

Version: phase-136 (30 Dec 2026). Owner: "Neet ka match banao 40 dollar me. World best." The owner has moved the app back to the Emergent gateway (OpenAI removed, Anthropic has no credit). So this round's writer and checkers run on the **Emergent LLM key** with a new owner-approved **$40 bucket `neet-match-emergent-r3`**. Builds on P134b ([requirement](../phase134b/requirement.md), [evidence](../phase134b/evidence.md), [coverage](../phase134b/coverage.md), [writer_prompt](../phase134b/writer_prompt.md)). The P134 / P134b guards, the 81 reviewed sibling pairs, the quarantine rules and RULES_v2 all stay.

Starting point (30 Dec): **255 live NEET sets** (222 round 1 + 33 round 2), **13 playable chapters** (≥ 9 live sets: Chemistry 7, Physics 5, Zoology 1, Botany 0), portal NEET OFF. Round 1 yield: $39.29 → 966 written → 222 live after the manual review (about 5.7 live sets per $).

## Functional requirements
- REQ-13601 [always] The system shall run the writer and every checker through the Emergent LLM key directly. It shall make no OpenAI or Anthropic call, and never fall back to another paid provider.
- REQ-13602 [always] The system shall book every call in the ledger bucket `neet-match-emergent-r3` (tokens × list price), with a hard stop at $40 and a live status line (spent / cap / chapters done / live sets / playable chapters).
- REQ-13603 [unwanted] If the Emergent key returns a budget or balance error, then the system shall pause with the status "Universal Key balance low", keep every checkpoint, and book $0 for the failed call.
- REQ-13604 [always] The system shall first run a pilot of ≤ $4 on 2 chapters (1 Botany, 1 Zoology) comparing writer models Claude Sonnet 5.5 and Claude Opus 5.5, with the same checkers. Then it shall pick the writer with more live sets per $ after all guards and the strict check, and log the comparison (interpreted).
- REQ-13605 [always] The system shall re-run the checker calibration on the checker models before judging real sets: ≥ 95 % of seeded faults caught, ≥ 9/10 two-fit, ≤ 40 % of good tiles flagged (root bar from P134b).
- REQ-13606 [always] The system shall use the round-2 writer prompt lessons: NCERT-only (no outside trivia), no generic or worked-exercise anchors, the chapter's full sibling anchor list given to the writer, anchor ≤ 24 and tile ≤ 28 visible characters, own verbatim source quotes, and 3+ tiles preferred where the card supports them.
- REQ-13607 [always] The system shall spend in this order, to make the most chapters playable per $ (interpreted):
  1. chapters with 5–8 live sets, up to ≥ 10 sets;
  2. Botany and Zoology chapters with 0–4 sets, until each subject has ≥ 6 playable chapters;
  3. the remaining chapters, nearest to playable first.
- REQ-13608 [always] The system shall write only from verified, non-hidden NEET Wit Cards of the chapter, and map output exactly to set_schema_v1 (`mf-neet-…` ids on `neet-…` chapters).
- REQ-13609 [always] The system shall apply the $0 guards (guard2, generic anchors, invisible characters, verbatim source_quote, the 24/28 limits) before any model check. Then it shall run Haiku 5.5 first pass + Sonnet 5.5 strict check on every flag, unsure and probe. If the probe miss rate is > 5 %, Sonnet checks every pass.
- REQ-13610 [always] The system shall run the chapter-wide two-fit check (every tile against all live anchors of its chapter) and block every reviewed sibling pair from sharing a board.
- REQ-13611 [always] The system shall do a full $0 manual review of every new live set, including the 33 round-2 sets: quarantine weak, trivia, fragment, two-fit or vague-anchor sets or tiles, and add newly found sibling pairs.
- REQ-13612 [always] The system shall quarantine (keep, with a reason) and never delete.
- REQ-13613 [always] The system shall checkpoint per chapter, so any stop loses no work, and stay resumable.
- REQ-13614 [always] The system shall regenerate `phase136/coverage.md` (live sets per level per chapter, playable or "Coming soon") and write `phase136/evidence.md` (pilot, calibration, spend, written / live / quarantined, playable chapters by subject).
- REQ-13615 [always] The system shall ship one revertible release.
- REQ-13616 [event] When ≥ 35 chapters are playable, with Botany ≥ 6 and Zoology ≥ 6, and the independent 40-set review passes, the system shall turn NEET Match ON in preview, showing only playable chapters and "Coming soon" for the rest (interpreted).
- REQ-13617 [unwanted] If the gate in REQ-13616 is not met, then the system shall keep the portal OFF ("Match · Soon") and report the gap and the estimated $ to close it.
- REQ-13618 [always] The system shall leave JEE Match, Rapid Fire, Rank, Stories and everything else unchanged (goldens 86/86, integrity118 + bundlecheck118 ALL EQUAL after a quality.export re-export).

## Quality requirements
```
Q-13601  Tag: Content.Correctness (breaks: trust)
         Scale: sampled live NEET sets with a wrong pair, two-fit, fragment, trivia or vague anchor
         Meter: independent 40-set review (testing agent)
         Must: ≤ 1 / 40
         Plan: 0 / 40
Q-13602  Tag: Content.Coverage
         Scale: NEET chapters with ≥ 9 live sets
         Meter: coverage.md
         Must: ≥ 35 / 82, Botany ≥ 6, Zoology ≥ 6 (estimate)
         Plan: ≥ 45 / 82
Q-13603  Tag: Budget.Emergent
         Scale: USD booked in neet-match-emergent-r3
         Meter: ledger
         Must: ≤ $40
         Plan: ≤ $38
Q-13604  Tag: Yield
         Scale: live sets after manual review per $ spent
         Meter: evidence.md
         Must: ≥ 5.7 (round 1)
         Plan: ≥ 8 (estimate)
Q-13605  Tag: Content.Grounding
         Scale: live tiles whose source_quote is not verbatim in a verified NEET card of the chapter
         Meter: script
         Must: 0
         Plan: 0
Q-13606  Tag: Engine.Goldens
         Scale: golden vectors passing
         Meter: test_match_v2_rounds
         Must: 86 / 86
         Plan: 86 / 86
Q-13607  Tag: Budget.OtherProviders
         Scale: USD on OpenAI or Anthropic in this phase
         Meter: ledger + provider logs
         Must: $0
         Plan: $0
```
