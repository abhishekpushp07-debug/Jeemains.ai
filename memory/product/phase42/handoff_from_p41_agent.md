# Phase 42 handoff (from the Phase 40/41 agent): read this before starting

**Why a handoff:** the Phase 40/41 agent finished the two Phase 41 carry-overs root asked for. Its context window is nearly used up, so it did **not** start Phase 42's 25 pockets.

## Done so far (Phase 41 carry-overs, Dec 14)
- **Fees headline:** "Tuition / yr" shows once, as the lakh headline. The rows no longer repeat it. If tuition is missing, a "Tuition / yr — Not available" row stays.
  - File: `src/colleges/viewer/fields.ts`, fees branch.
- **test-max money at the top of range:** tuition ₹50,00,000 ("₹50 lakh" headline), hostel and mess ₹10,00,000, one-time ₹30,00,000. These are the v2.py `money()` limits. Re-imported with `--import-max`.
- **No point card is dropped any more:** point cards in Rankings / Fees / Updates / Contact (other than scholarships) now get their own "points" tabs. The real 5 colleges still trim 0 tabs; test-max trims only above the 6-tab cap.
- **Checks:**
  - Adapter test passes.
  - fit41 + real-pixel contrast: 0 failing for test-max (72 tabs), test-engineering (27) and IIT Bombay (16) at 340×720, light and navy.
  - `tests/test_phase39b_testdata.py` + `test_phase39b_followup_mid.py`: 8 passed.
  - `/api/openapi.json`: 200.

## Where things are (for Phase 42)

**Frontend viewer** (`/app/frontend/src/colleges/viewer/`):
- `Viewer.tsx` is the Phase 40 engine. Don't touch it.
- `TabView.tsx` renders the Phase 41 kinds: photo, band, tiles, text, points, ranks, list, route, big, chips, seats, links, end.
- `tabs.ts` holds the templates and the fit guard:
  - `tabHeight()`, `FIT_PX = 480`, `BAND_PX = 340`;
  - per-kind caps: points 4, band 3, list rows 5, links 5, ranks 4, tiles 6, route 6;
  - `MAX_TABS = 6`.
  - **The v3 checker limits must equal these.**
- `fields.ts` (`readSection` → `Model`) is the ONE mapping layer, and the only frontend file Phase 42 should change.
- `format.ts` (`inr`, `inrShort`, `day`, `NA`) and `seen.ts` complete the module.

**Backend:**
- **College data and API:** `/app/backend/features/colleges/`:
  - `v2.py` (format + checker);
  - `check.py`;
  - `importer.py` (CLI);
  - `router.py` (API, v1→v2 mapping);
  - `pictures.py` + `story_pictures.py` (Commons licence pipeline: thumb / mid 720 / full 1080, immutable cache, preview blur);
  - `mid_backfill.py`.
- **Test fixtures:** `testdata.py`, with `--import`, `--import-max`, `--remove [id]`. Everything is "TEST · "-marked.

**Proof tools:**
- `/app/memory/product/phase41/fit41.py`: walks every tab and checks fit, header on top and contrast on real pixels. Run it in the screenshot tool with `FIT = {...}`.
- `phase41/shared_tap.py`: the shared tap harness (port of `/app/.emergent/scripts/checks/p40-tap-latency-header-visible.mjs`).
- `phase40/harness.py` / `profile.py` / `func.py`.
- Adapter test: `cd /app/frontend && node --experimental-strip-types --import ./scripts/ts-resolve.mjs src/colleges/viewer/tabs.test.ts`.

**Gotchas:**
- The full backend suite takes ~12 min: run it alone, in the background, and poll it.
- testdata imports fetch Commons photos and take ~1–2 min: run them in the background.
- The preview ingress sends `no-store` for pictures. Production sends `immutable`.
- `expo export -p web --output-dir /tmp/webNN` + `python3 /tmp/spa.py /tmp/webNN` (port 3999) gives a production web build that the screenshot tool can reach at http://localhost:3999.
- Never commit. Root reviews each phase independently.
