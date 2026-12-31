# Phase 139 v2 STEP A: NEET-plus tile check (NMC NEET-UG 2026 scope)

Preview only. NEET portal OFF (integrity118 `portal_neet: false`). Emergent key only, through `neet134b.ask`: direct Anthropic models on the Emergent proxy, so no OpenAI or Anthropic own-key spend.

## Syllabus (REQ-13902)
- Official source: NMC UGMEB "Syllabus for NEET (UG) - 2026", https://nmc.org.in/whats-new/download/431, re-fetched 31 Dec. Its sha256 equals the phase-2 archived PDF.
- `features/match/syllabus139.py` parses 50 units (Physics 20, Chemistry 20, Biology 10) and maps all 82/82 NEET chapters (0 unmapped) through `content_build/syllabus_spec`.
- Output: `data/match/nmc2026_neet_map.json`, with per chapter its units and official topic text.

## Checker (`features/match/tilecheck139.py`, replaces the retired `ncert139.py`)
- Each tile is classed as N (NCERT section), B (beyond NCERT: in syllabus, correct, standard source), D (wrong | out | obscure | example | vague) or U.
- The chapter's NMC topics go in the prompt. p-Block also gets the owner's IN/OUT rule.
- Model: Sonnet 5.5. Haiku 5.5 failed the bar: 48 % drops caught, 25 % good dropped, 44 % beyond tagged.

## Calibration (REQ-13903)
- Seed set, labelled by hand: 33 drops (23 real tiles from earlier reviews + 10 synthetic out-of-syllabus or worked-example), 16 beyond, 40 NCERT controls.
- Sonnet 5.5 result:
  - Drops caught as D: 29/33 = **87.9 %**. The bar is ≥ 90 %, so this is **one item short**. Counting D or U, it is 30/33.
  - Good tiles wrongly dropped: 6/56 = 10.7 % (bar ≤ 15 %).
  - Beyond tiles labelled B: 14/16 = 87.5 % (bar ≥ 80 %).
- Misses: "Gives p-nitroaniline mainly" (wrong, model said N); "Bacteria have two groups", "Body functions are optimal" and "Algae are simplest plants" (vague, model said N).
- Mitigation: every D/U was hand-checked, every restore was hand-checked, and the import guard adds a second check on new content.

## Spend (bucket `neet-match-ncert-check`, cap $5)
| Item | Amount |
|---|---|
| Retired NCERT-only calibration | $0.22 |
| v2 calibrations (Haiku $0.05; Sonnet $1.98 over 5 runs, 4 of them cut short by the reasoning budget) | $2.03 |
| Debug | $0.02 |
| Sweep, 1,682 tiles | $1.40 |
| Retry of the empty answers | $0.54 |
| **Total** | **$4.21 of $5** |

Sonnet 5.5 always reasons; `thinking: disabled` is ignored, as measured. Short replies were cut off until max_tokens = 1000 + 35/item.

## Sweep and hand pass (REQ-13901, REQ-13904)
- Scope: 587 live sets + 106 sets quarantined under the retired NCERT-only reasons. 1,682 tiles.
- Classes: N 1,037 · B 416 · D 182 · U 47.
- All 229 D/U were decided by hand ($0, `work/hand139.json`):
  - 64 overturned to N: e.g. "Handwritten names: underline = Latin origin", "Trachea till T5", "Redox couple slash = phase boundary", Calotropis, wine making.
  - 7 to B: Abrin/Ricin, lemon grass oil, GTP.
  - 158 confirmed D.

## Applied (REQ-13905/13906; nothing deleted)
- 77 live tiles left their pools. They are recorded in the side log `match_neet_p134b_log`, release `p139-neet-plus`.
- 33 live sets fell below 2 good tiles and were quarantined.
- 64 candidates passed the check plus the importer gate. **45 were restored** after my hand pass; 19 were refused (`work/veto139.json`: vague, obscure, off-chapter, or a p-Block industrial process).
- iteration_148:
  - `srifp-v3-046`: "Targets: rice, wheat, maize" dropped; 2 NCERT tiles stay.
  - `e-v3-109` (Omne vivum ex vivo) and `chem12-b-v3-125` (tocopherols): tagged Beyond NCERT, standard textbook.
- Beyond NCERT tag: **95 live sets** carry `beyond_ncert {source}`.
  - Tag rule: the set has any B tile, and either a beyond source card, a restore, or a specific source (pre-2023 NCERT, NEET year, Exemplar).
  - A bare "standard textbook" B on a set from NCERT-sectioned cards that passed the P136 NCERT review counts as extra detail, not a tag.
- **Live NEET: 587 → 599.** Quarantined: 1,984 → 1,972.
- Playable chapters (≥ 9 live sets): Botany 17/17, Chemistry 16/21, Physics 4/29, Zoology 14/15, total 51/82.

## p-Block (owner rule, 31 Dec)
- 13 sets checked: 5 restored (now live), 8 stay quarantined. 17 tiles IN, 12 OUT.
- IN examples:
  - Diamond: C–C 154 pm
  - Group 15: radius rises down the group, N→P adds a level
  - Al₂Cl₆: Cl→Al bridges
  - Cu + dilute HNO₃ → NO, conc. → NO₂
  - Solid PCl₅: [PCl₄]⁺[PCl₆]⁻
- OUT examples:
  - Ostwald process: 9 bar
  - Ostwald process: recycled NO raises the yield
  - Phosphine prep: boiling conc. NaOH
  - Phosphine prep: CO₂ atmosphere
  - Producer gas, limited O₂ (set refused)
  - Germanium ore argyrodite (obscure)

## Board UI (REQ-13905)
- The learned card shows a static "Beyond NCERT" pill, the Wit Cards flag style in theme colours, plus a "Source: …" caption.
- `beyond_ncert` reaches the client through the pack.
- `store.engine_view` adds the key only when present, so JEE packs and hashes are unchanged (tested).

## Import guard (REQ-13907)
- The card pool admits in-syllabus beyond-NCERT cards; `not_in_neet` cards are never used.
- At import, `tilecheck139.gate` keeps N/B tiles only. An anchor that is not N/B, or a set with fewer than 2 tiles, is quarantined with its reason. B sets are tagged.
- The P136 NCERT-only guard is retired; its test was replaced.

## Checks
- `tests/test_phase139.py`: 7 pass. Updated `test_phase136.py`: retired guard; P136 quarantines are held or restored by p139.
- integrity118: p134-neet-match 599/599 live, 1,972/1,972 quarantined, 82/82 chapter hashes, portal_neet false.
- bundlecheck118: ALL EQUAL. match-test ALL PASS. Worklet check passed. tsc clean.
