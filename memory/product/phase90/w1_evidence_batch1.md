# Phase 90 · Match W1 — evidence batch 1 (20 Dec 2026, ~22:12 UTC)

## Spend
- match-pilot: $1.508 of $1.50. The guard stopped the Chemistry build at $1.508; the $0.008 overshoot is the estimate margin on the last call. No new spend since then.
- match (parent, whole programme): $1.508 of $100. The cap is now enforced in `core.Run` for every `match`/`match-*` bucket (`match_spent() + est > MATCH_PARENT_CAP` → CapReached).
- Everything after the cap stop cost $0: the cache-only rebuild, the rules-only Q↔A, the re-gate, the report and the sample sheet.

## Content (match_sets)
| chapter | card sets | Q↔A (rules, $0) |
|---|---|---|
| jee-phy-11-laws-of-motion | 22 | 3 |
| jee-chem-11-chemical-bonding-and-molecular-structure | 26 | 10 |
- Q↔A pairs use served, verified Rapid Fire questions whose prompt and correct option fit a tile unchanged, with no model call. Physics has only 3 eligible.
- Gate: 0 failures across every anchor, fact and trap at 340 and 430 wide.
- Reports: `pilot_report.json`, `sample_sheet.md`, `regate_border.json`.

## Fixes in this batch
1. The build now catches CapReached per batch, so unverified sets are never stored and a cap stop no longer crashes the run.
2. `finish()` maps any kind outside the schema to "concept" (one "condition" set had failed the schema).
3. Tile-fit width bug. The gate ignored the tile border, so native text re-wrapped "a = (m₁−m₂)g / (m₁+m₂)" to 5 lines.
   - Both gates (TS and PY) now include the border, with horizontal padding cut to 1.5 px.
   - Tile renders one `numberOfLines={1}` Text per gated line.
   - All sets were rebuilt from cache and re-gated at $0.
4. Lab Auto ×40 could fall into a 2-move cycle from a fixed seed. It now uses UI-only randomness; the engine stays seeded.

## Tests
- Engine: goldens 20/20 (15 on 5×5, 5 on 4×4, 2 with rescues); fixture sim 1,000 games ALL PASS.
- Real content: 1,000-game sim per chapter, ALL PASS. 0 replay mismatches, orphans, cap violations, ambiguity or below-floor; Physics 677 and Chemistry 660 games cleared.
- Backend: `tests/test_match_phase90.py` 8 passed (includes the parent-cap test).

## Performance and bundle
- Frame trace in the dev web bundle, 390×844, 30 swipes on Chemistry L30: 829 frames, 1 over 25 ms (worst 33 ms), 0 over 50 ms, average 16.69 ms.
  - **Gap:** in real play the board held at most 9 tiles, so the 25-tile stress case is not proven. It needs a stress seed or fixture.
- Bundle: Match code adds 28.2 KB minified / 12.1 KB gzip, under the 120 KB budget. No new dependencies.

## Zero impact
- Student entry (`/`) is unchanged and shows no Match text. The only new API path is `/api/match/v1/pilot/sets` (169 paths total).
- Match touched only: `server.py` (router include), `core.py` (buckets and parent cap), `approvals.py` (match-pilot entry), and new files under `features/match`, `src/match`, `app/match-lab.tsx`, `scripts/match-test.mjs`, `tests/test_match_phase90.py`.
- Other student-facing files (rapid/accounts/duels routers, BootSplash, HomeHeader, CardFace and others) have been uncommitted since 08:06. They are not Match work and were left untouched.

## Shots (`shots/`)
- Physics: L10 start and mid, L10 start after the fix, L60, results.
- Chemistry: L10, L60, L30 after the trace.
- Long-press peek, learned toast.

## Ops
- Disk on /app: 675 MB free, between the 400 MB pause and 800 MB resume lines.
- Lanes running: wc_jeefill, wc_jeefillm, wc_postgate, wc_vrepass.

## Open
- 25-tile stress trace.
- Physics yield is 22 sets, below 25. Q↔A total is 13, below 10 per chapter.
- Independent testing-agent pass.
