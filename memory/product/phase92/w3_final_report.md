# W3 / Phase 92 - final report (21 Dec)
Content factory v1 + all 29 JEE Physics chapters. Bucket match-jee-phy: $20.97 of $21 (cap reached in the coverage pocket).
match-q0-pilot: $0.40 of $0.60.

## Totals
- 996 published Match sets across the 29 Physics chapters (pilot LoM included); average coverage 44.2%.
- Coverage >= 60%: 1 chapter (Motion in a Plane 69.8%). DECLARED DEVIATION (root 21 Dec): the remaining gap is revisited in W8-W10.
- Every set passes schema, tile fit (12px at 340 and 430, soft hyphens at syllable points), lint (glyph whitelist, no "_",
  no abbreviations, mixed subscripts, plain_word, question blanks), q0-q3 verifier, cross-anchor ambiguity, countgate.
- Published sets citing a hidden card: 0. Pilot after the pockets: 71/76 (5 retired with reasons: 4 q0 failures, 1 unfit stem).
- Rates: 11A $0.0073/card, 11B $0.0078, 12A $0.0076, 12B $0.0069.

## Coverage pocket (add-only, uncovered cards, root order then lowest)
| chapter | before | after | sets |
|---|---|---|---|
| Gravitation | 30.4% | 51.8% | 18 -> 30 |
| Work, Energy and Power | 33.3% | 56.9% | 24 -> 41 |
| Thermodynamics | 35.3% | 54.4% | 23 -> 35 |
| Electrostatic Potential & Capacitance | 20.4% | 52.6% | 30 -> 72 |
| EM Waves | 19.7% | 19.7% (cap hit at the start of the chapter: nothing stored) | 13 |
Small decreases elsewhere (e.g. LoM 57 -> 53 sets) come from the stricter soft-hyphen fit gate (tiles that could not fit at 12px).

## Fit queue (24 tiles dropped by the soft-hyphen gate)
19 with a source card: 8 of those cards are cited again by verified rewrites (repaired chapters); 11 remain queued (chapters the
pocket did not reach). 5 without a card (RF answers/prompts, 1 pilot set-level card) are not rewritable - listed in fit_queue.json.

## Evidence
w3_batch_phy11a/phy11b/phy12a/phy12b/repair.json, sample_<chapter>.md, card_review in each batch file, regate_*.json,
pre_q0_pilot*.json, hidden_reason_backfill.json, fit_queue.json.
