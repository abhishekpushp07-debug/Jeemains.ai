# Phase 134b: NEET Match writer on the owner's Anthropic key ("world best")

Version: phase-134b (29 Dec 2026). Owner (29 Dec): "Anthropic api tum prompt likho mai krwata hu … Pura bnana hai world best." Root reading: the owner funds the NEET Match writer through his own ANTHROPIC_API_KEY (the provider module from the LLM task). Root writes the prompts ([writer_prompt.md](writer_prompt.md)). The Emergent $100 launch budget is not used for this. It builds on P134: the $0 guards, the chapter-wide two-fit check and the portal gate stay, and the 111 live sets stay unless the new pass beats them.

**Change 2 (30 Dec, owner): "Start neet match with open AI."** Round 2 of the writer runs on the owner's **OPENAI_API_KEY** (Anthropic has no credit, and the $40 Emergent bucket is spent). It calls OpenAI directly, never falling back to a paid provider: it pauses on any OpenAI failure. A new ledger bucket `neet-match-openai` uses tokens × OpenAI list prices, with a hard cap of **$40 (interpreted)**. Order: **Botany first** (0 playable), then Zoology, then chapters at 6–8 live sets, then the rest by play counts. The writer prompt adds the round-1 lessons:
- no non-NCERT trivia;
- no generic or worked-exercise anchors;
- write knowing the chapter's sibling anchors.

The checker is re-calibrated on the OpenAI models before judging (same bars as approved for P134b). The builder does a full manual review ($0) after writing, then root's 40-set review. The portal stays OFF until a root review passes and coverage reaches **≥ 35 playable chapters, with Botany ≥ 6 and Zoology ≥ 6 (interpreted)**. Then Phase 135 turns it ON.

**Change (29 Dec, owner): "Tum banao 40 dollar ke emergent api se neet ka match. Best banana."** The Anthropic account has no credit, so the writer and checkers now run on the **Emergent LLM key** (Claude models through emergentintegrations), with a new owner-approved **$40 Emergent bucket `neet-match-emergent`** on top of the $100 launch budget. This supersedes REQ-13451, REQ-13452 and Q-13454/Q-13455 below: the writer calls Emergent directly (no Anthropic attempt first), and the hard cap is $40 on the Emergent ledger. The prompts, calibration bars, checks, quarantine rules and portal-OFF release are unchanged.

## Functional requirements
- REQ-13451 [always] The system shall run the NEET Match writer and checkers only through Anthropic directly (provider.anthropic_text), never falling back to Emergent, and pause with a clear status when the key is missing or out of credit (interpreted: owner-funded).
- REQ-13452 [always] The system shall keep an Anthropic spend ledger bucket `neet-match-anthropic` using token counts × the published Anthropic prices, with a hard cap of $40 (interpreted) and a live status line (spent / cap / chapters done).
- REQ-13453 [always] The system shall write sets per NEET chapter from verified, non-hidden NEET Wit Cards only, with the writer prompt in writer_prompt.md §1, in chunks of ≤ 40 cards, giving the writer the chapter's full anchor list.
- REQ-13454 [always] The system shall map the writer output exactly to set_schema_v1 (NEET ids `mf-neet-…` on `neet-…` chapters; never relabel JEE sets as NEET).
- REQ-13455 [always] The system shall apply the P134 $0 guards (guard2, generic anchors, invisible characters, the verbatim source_quote check) before any model check.
- REQ-13456 [always] The system shall calibrate the checker (writer_prompt.md §2–3: ≥ 90 % caught overall, ≥ 9/10 two-fit, ≤ 5 % good flagged) before judging any real set, and log the result.
- REQ-13457 [always] The system shall run the checker on every fact: Haiku first, then Sonnet on every Haiku flag/unsure, plus a random 15 % Sonnet probe of passes. If the probe miss rate is > 5 %, Sonnet checks every remaining pass.
- REQ-13458 [always] The system shall pack the passing facts with the existing packer and RULES_v2 (goldens 86/86), and run the chapter-wide two-fit check of P134 (every tile against all live anchors in its chapter).
- REQ-13459 [always] The system shall quarantine every failing fact or set (kept, with a reason) and never delete.
- REQ-13460 [always] The system shall write `phase134b/coverage.md` with live sets per level per chapter and "Coming soon" below the round minimum.
- REQ-13461 [always] The system shall ship one revertible release with the NEET portal OFF. Turning NEET Match ON is Phase 135's decision, after root's 40-set review.
- REQ-13462 [always] The system shall keep the writer resumable per chapter (checkpointed), so a key or credit stop never loses work.
- REQ-13463 [always] The system shall leave JEE Match, RF, Rank and everything else unchanged (integrity118 + bundlecheck118 ALL EQUAL after a proper re-export).

## Quality requirements
```
Q-13451  Tag: Content.Correctness (breaks: trust)
         Scale: sampled live NEET sets with a wrong pair, two-fit, fragment or vague anchor
         Meter: root's independent 40-set review
         Must: ≤ 1 / 40
         Plan: 0 / 40
Q-13452  Tag: Content.Coverage
         Scale: NEET chapters with ≥ the round minimum of live sets
         Meter: coverage.md
         Must: ≥ 70 %
         Plan: ≥ 90 % ("world best")
Q-13453  Tag: Content.Grounding
         Scale: live tiles whose source_quote is not verbatim in a verified NEET card
         Meter: script
         Must: 0
         Plan: 0
Q-13454  Tag: Budget.Anthropic
         Scale: USD on the owner's Anthropic key
         Meter: ledger (tokens × price)
         Must: ≤ $40
         Plan: ≤ $30
Q-13455  Tag: Budget.Emergent
         Scale: USD of the Emergent launch budget used by this phase
         Meter: ledger
         Must: $0
         Plan: $0
Q-13456  Tag: Engine.Goldens
         Scale: golden vectors passing
         Meter: test_match_v2_rounds
         Must: 86 / 86
         Plan: 86 / 86
```
