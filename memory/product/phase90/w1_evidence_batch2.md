# Phase 90 · Match W1 — evidence batch 2 (content v2 + production perf) · 20 Dec 2026

## Spend (measured from the ledger)
- **match-pilot2: $1.4976 of $1.50.**
  - Canaries: 3 × ≈$0.07 to $0.13, $0.269 in total.
  - Full run: $0.675 (Physics $0.437, Chemistry $0.238).
  - Chemistry top-up: $0.258.
  - Rebuild: **$0.295, unplanned.** I expected it to hit the cache. My lint changes altered which sets reached the verifier, so the verify batches missed the cache. The cap held.
- **match parent: $3.0056 of $100** (match-pilot $1.508 + match-pilot2 $1.4976).
- `pilot2_report.json` shows Chemistry `spent` as 0, because the cached rebuild overwrote the run file. Real Chemistry spend is $0.238 + $0.258 = $0.496, about $0.016 per set.

## Content v2 (match_sets, generation "pilot2", schema version 0)
| chapter | card sets | Q↔A (rules, $0) | facts/set | empty level reasons | lint flags on stored tiles |
|---|---|---|---|---|---|
| Laws of Motion | **25** | 3 | 2.68 | 0 | 0 |
| Chemical Bonding | **31** | 10 | 2.58 | 0 | 0 |
- Gates: schema 0 bad, tile fit 0 bad (340/430), anchor lint 0 bad.
- v1 card sets are archived in `match_sets_v1`.

## Pipeline
1. **Writer:** root's rules for facts, conditions and anchors, plus Unicode notation.
2. **$0 lint** (`lint.py`):
   - auto-fixes ASCII minus → −, chemical digit subscripts, sp³/sp³d²;
   - rejects label tiles, worked-calculation anchors, rA+rB subscripts, broken subscripts ("ₚₛₑᵤ₀") and empty level reasons.
3. **Code gates:** verbatim quote, tile fit, numbers in source, text gate.
4. **Strong verifier:** per fact q1 entailed by its quote, q2 this anchor and not better elsewhere, q3 teaches beside its anchor; per set, anchor recognisable.
5. **$0 consolidation** (`consolidate_v2.json`):
   - merged duplicate anchors: Lami’s/Lami's, and F⃗ext/F⃗ₑₓₜ;
   - linked cross-set look-alikes under one lookalike_key, so the engine never seats them together: "B.O. = 3" vs "B.O. = 3: Triple bond", and "He₂: B.O. = 0" vs "B.O. = 0".
6. **Any-reject-wins** (`verifier_rejects_run1.json`, `any_reject_applied.json`): the verifier varies between runs. Three Physics tiles rejected in run 1 were accepted on re-verify, so they were dropped: "Σ F = 0" under Lami, "Formula: ∫F⃗ dt", and "Bounce: Δp = 2mv". The last drop removed one set.

## Known residue for your review
- **Redundant tiles:** the Lami set has two equivalent formula tiles (F₁/sinα… and P/sinα…), left in from the merge.
- **Notation:** mixed subscripts in "R − fcart = (mₕ + mc)a".
- **Possibly weak anchors:** "Orbital Conservation", "Hybridisation Conditions".
- **Prompt examples:** the verifier rejects the exact condition examples quoted in its prompt. Generalisation looks real (it also rejected Σ F = 0 placement, "tanθ = P/mg" repeating its anchor, and C=O lengths outside CO₂), but your sheet review is the real test.

## Sample sheet
`sample_sheet_v2.md`: 30 sets (15 per chapter). Columns: tile · L · type · verbatim quote · trap · verifier q1/q2/q3 · lint.

## Tests
- backend `test_match_phase90.py` + `test_match_lint.py`: 13 passed.
- Engine goldens 20/20; fixture sim ALL PASS.
- Real-content 1,000-game sims, both chapters ALL PASS: 0 replay mismatches, orphans, cap violations, ambiguity or below-floor.

## (b) Production web perf (390×844, 30 swipes, Stress 25 board with 20–24 tiles)
- Frames over 34 ms (dropped ≥1): **2, 0, 0** (plus an earlier cold run at 2). Every run is ≤2; average 16.7 ms.
- The idle page showed 0 dropped in one sample and 83/50/33 ms in another while host load was ~20 on 16 cores. The worst outlier (283 ms) showed no JS cost in a CPU profile, so it is host noise.
- Build: `EXPO_PUBLIC_MATCH_PERF_EXPORT=1 npx expo export -p web` to /tmp, served locally with an SPA fallback. The flag is build-time-only and read only by `app/match-lab.tsx`.
- Shots: `shots/prod_stress25_end.jpg`, `shots/stress25_start.jpg`.

## Lab
- "Stress 25 (perf only)" chip, debug-only, clearly not a valid game.
- Tiles render one Text per gated line.
- Horizontal padding is 1.5 px; the gate includes the 2.5 px border.

## Ops
- Disk on /app: about 660 MB free.
- Lanes: wc_jeefill, wc_jeefillm, wc_postgate, wc_vrepass running.
- Not touched: app/match/*, src/match/ui/setup/*, src/match/state/levels.ts.
