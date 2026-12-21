# Phase 92 · Match W3 factory design memo (pocket 1, from the pilot metrics)

## What the pilots measured
| Run | Cards in | Sets out | Yield | $ | $/set | Top rejects |
|---|---|---|---|---|---|---|
| pilot2, Physics (Laws of Motion) | 55 | 28 | 51% | 0.2954 | 0.0106 | tile_fit 17, under_2_after_lint 10, under_2_after_gates 8, number_not_in_source 6, anchor_fit 3, verifier_teaches 3 |
| pilot2, Chemistry (run 2) | 40 | 14 | 35% | (cached) | — | verifier_this_anchor 7, tile_fit 6, under_2_after_gates 4, quote_not_verbatim 4 |
| pilot3, Physics advanced | 49 | 3 | 6% | 0.4095 | 0.1365 | tile_fit 16, under_2_after_gates 11, **verifier_level_ok 7**, this_anchor 4, teaches 4 |
| pilot3, Chemistry advanced | 40 | 8 | 20% | 0.2499 | 0.0312 | tile_fit 15, anchor_fit 6, under_2_after_gates 6, level_ok 3 |

### Reading
1. **The biggest loss is mechanical, not judgement.** tile_fit is first in every run: the writer emits tiles that are too long. That's a $0 fix: a hard ≤ 30-character tile budget in the prompt, one automatic $0 shorten-or-drop pass (lint), then the fit gate. Rejecting after a paid draft wastes the draft.
2. **under_2 after gates.** One set per card often leaves one good fact. Clustering 2–4 related cards into one concept gives the writer more grounded facts per anchor, so fewer sets die at 1 fact.
3. **this_anchor:** a fact that fits another anchor better. Expected inside a chapter. The verifier sees every OTHER anchor, and a $0 ambiguity detector runs after it (REQ-9209).
4. **Why Physics advanced is thin:** the live Physics cards are written for core NCERT and JEE Main depth. The pilot3 verifier refused 7 of 14 drafted "advanced" sets because the card does not justify the level. The material isn't there, so the factory sets levels honestly and lets content_ceiling fall where it falls (REQ decision). Writing advanced cards is a content-lane job for later, not this phase.
5. **Cost:** draft (Flash) is cheap; the strong verifier (Pro) is about 80% of the cost and scales with facts × source length. pilot2's $0.0106/set × about 25–30 sets × 29 chapters ≈ $8–9 if every chapter made sets the way pilot2 did. Clustering means fewer, richer sets per card, and drafts that die cost only their Flash call.

## Factory v1 (features/match/factory.py), per chapter
1. **Clusters ($0, REQ-9201):** live cards (hidden ≠ true) → token sets (title + formula + first gist sentence). Greedy agglomeration at Jaccard ≥ 0.34 on title or formula tokens, at most 4 cards per cluster, in stable card-id order. One anchor at most per cluster.
2. **Writer (Flash, batches of about 10 cards; REQ-9202–9204, 9206):** one set per cluster.
   - Facts: 2–10, each ≤ 30 characters in Unicode maths, with a `source_card_id` and a verbatim 5–25-word quote.
   - Each fact gets a level and a level reason, banded: basics 5–30, conditions 35–65, subtle limits 70–95. No level is ever raised past what the card states.
   - A trap may be proposed only from the card's own `trap` field, with a correction of 100 characters or fewer.
3. **$0 gates:** the W1 lint (notation fix, label, worked-calc, ASCII, mixed subscript, level reasons), tile fit, and a quote that is verbatim in **its own cited card**, with every number present in that card.
4. **Traps (REQ-9205):** two sources, each resolved to another set's anchor by token overlap (as in W1), at L ≥ 31 only (rules 1.0.1):
   - card traps;
   - ($0 mining) served, verified Rapid Fire questions whose correct option equals a stored fact and whose distractor names another anchor; the correction comes from the question's explanation.
5. **Strong verifier (Pro, batches of 6; REQ-9208, 9205):**
   - Per fact, the W1 q1 entailed / q2 this_anchor / q3 teaches, plus per anchor, recognisable.
   - Per trap: both "false of the look-alike anchor" and "correction correct". A trap is kept only if both are yes.
   - Every answer is stored on the fact (`verify.q`). Only facts with all three yes are stored, and a set needs at least 2 such facts.
6. **Ambiguity detector ($0, REQ-9209):** the same fact meaning (fkey) under two anchors → the later copy is dropped. A verifier `better` naming another anchor → dropped.
7. **Q↔A ($0, REQ-9207):** the W1 rules path from served, verified Rapid Fire, where the question and its correct option fit tiles as written. Up to 8 per chapter; no paid rewrite.
8. **Importer (REQ-9210):** schema v1 through the phase 91 gates and countgate, with owner prefix **`mf`** (factory v1; registry and schema additive).
   - Laws of Motion keeps its pilot sets. The factory only adds sets from cards no pilot set used (REQ-9220).
9. **Band repair (REQ-9216):** if L1–30 can't deal 3 anchors, or L31–70 can't deal 4, there's one targeted writer pass over the unused clusters for that band. The verifier still rules.
10. **Cache and checkpoints (REQ-9211):**
    - Every call goes through `Run.ai`, cached by a hash of the request content. Clustering and batching are deterministic, so a rerun is all cache hits at $0.
    - After each chapter: write the result to `phase92/fac/<chapter>.json`, then call `held_exit()`.
11. **Spend (REQ-9212):**
    - Bucket `match-jee-phy`, cap $12, approval `match-jee-phy-*`.
    - Each run declares a budget, and is refused before any paid call if that is below its estimate (cards × the measured $/card; the canary measures it).
    - The cap stops at the next checkpoint. Unverified sets are never stored.
12. **Lane:** `wc_matchfac`, supervised, with:
    - the watchdog;
    - `WC_CONTENT_LANES_PREVIEW` only in the supervisor conf;
    - the disk guard (in `Run.guard`);
    - checkpoint resume;
    - a hold → exit 76.

## Batches
- **11A (7):** Units, Straight line, Plane, Laws of Motion (adds only), Work-Energy-Power, Rotation, Gravitation. The **canary** is the first 3 (180 live cards).
- **11B (7):** Solids, Fluids, Thermal properties, Thermodynamics, Kinetic theory, Oscillations, Waves.
- **12A (7):** Electric charges, Potential, Current, Moving charges, Magnetism & matter, EMI, AC.
- **12B (8):** EM waves, Ray optics, Wave optics, Dual nature, Atoms, Nuclei, Semiconductors, Experimental skills.

## Cost plan
- **Projection rule:** after the canary, project = canary $/card × all remaining live Physics cards (2,280 − 180 − Laws of Motion's pilot-used cards). If that is above $12 − canary spend, stop and report.
- **Target:** ≤ $8 (the Q-9206 plan).

## Reporting (REQ-9214, 9215, 9217)
- **Per chapter:**
  - coverage = eligible live cards cited by at least one stored set;
  - sets per band;
  - content_ceiling, traps and Q↔A;
  - rejects by reason, and $.
- **Sample sheet:** 20 sets per chapter, with quotes, levels, verifier answers and lint status.
