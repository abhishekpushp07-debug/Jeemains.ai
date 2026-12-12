# Phase 91 / 92: CLOSED 12 Dec 2026 (iteration_17 PASS, 10 / 10, 0 bugs); see G11_GATE.md and WEIGHT_P92.md

# Phase 91 / 92 resume note (12 Dec 2026)

## State
- **Phase 91 (capacity model + bottleneck ledger): builder-complete.**
  - `CAPACITY_10M.md` (measured / estimate labels; 10M is a design target, not achieved), `CAPACITY_91.json`.
  - Tools: `tests/capacity_iso91.py` (4 workers, `--compare`) and `scripts/neetlive/capacity_10m.py`.
  - Waiting for root's independent check.
- **Phase 92 (page weight): pockets B, D, F, H, I, N, R, S, T done; the weight work is not.**
  - Measurement: `scripts/neetlive/p92_weight.py`. Budget guard: `scripts/neetlive/p92_budget.py` + `WEIGHT_BUDGET.json`.
  - Before / final table in `WEIGHT_P92.md`.
  - The only frontend change is `scripts/early-reads.js` (+ the `/series/all-india-neet` early read).
  - The Results charts-on-demand experiment was reverted (`features/Results.js` is unchanged from git).
  - The player / test path is untouched.
- **Preview:**
  - Every switch Off; the Phase 87 fixtures as seeded; the TEST scope Off.
  - The p92 tool made one TEST student (9300009292 / PIN 8291) and started + submitted 3–4 TEST attempts on `TEST_NEET_FIXTURE_MOCK_1`.
  - Spend 0.

## Next, Phase 92 remaining pockets (in order)
1. **C / pocket list:** add `/series/all-india-neet`, `/series/all-india-neet?tab=...` and the Rank / Rapid Fire shells to `p92_weight.py` ROUTES.
2. **CSS split (the biggest win: 98–126 kB gz of global CSS on every route):** move each feature stylesheet import from App.js / index.js into its lazy route module, one feature at a time.
   - After each move: screenshot diffs at 390 / 1440 × light / dark on the routes that use it, and `p92_weight` + budget.
   - Start with Super Admin / Studio CSS (never needed on student routes), then results / analysis, then guides / SEO pages.
   - **Never touch the player CSS without the full student journey + answer-save / submit suites.**
3. **E (result):** paint the score first, then fetch the analysis charts (pair with Phase 95's slim result, ADR-4). The last attempt showed lazy-at-mount gives no gain.
4. **G (images):** a `loading="lazy"` / `decoding` / sizes audit on the home, series and guide cards.
5. **J (prefetch):** it exists (`lib/prefetch.js` + the route-preload map). Under the platform's no-store, a `rel=prefetch` is not reusable. Measure an in-app navigation home → player.
6. **K / L / M / O / P / U / V / W / X:**
   - the after table and a re-set budget;
   - walks 340 / 390 / 1440 × light / dark;
   - the `data-testid` count unchanged (a count script over `src/`);
   - Hinglish diff 0;
   - the speed record in memory.

## Commands
- `cd /app/backend && python ../scripts/neetlive/p92_weight.py --build --tag <tag> && python ../scripts/neetlive/p92_budget.py <tag>`
- `cd /app/backend && bash /root/p2/solo.sh python -u tests/capacity_iso91.py --compare`
- Guards `p62_guards.sh`, `ab66.sh`, `m75j.sh`, `hinglish_diff_p31.py`. Routes ≥ 524 / 569.
