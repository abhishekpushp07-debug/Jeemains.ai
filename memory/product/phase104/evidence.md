# Phase 104 evidence: Formula, Dream target, the ∞ Match bubble, glass subject tabs, JEE portal ON (preview)

Built 24 Dec 2026 (builder session). Preview only: nothing is deployed; production gets this only after the owner's Deploy.

## 0. Environment note (deviation)
- This container's preview is **https://jee-match-preview--6m5g9ita.preview.emergentagent.com** (the app's `EXPO_PUBLIC_BACKEND_URL`).
  The brief's `witcards-jee--7dwx0gi8` host answers 404/503 from here. Every test, shot and number below uses the jee-match-preview host.
- `/api/openapi.json` on preview: **200** (checked after every backend restart).

## 1. What was built (code map)
| Item | Where |
|---|---|
| Formula row on subject screens (heading + Class 11 / Class 12 rings above Important; NEET Biology follows Botany/Zoology; none for the chooser; collapses if rings fail; rings mount only after the chapters are in + a frame + idle) | `src/stories/FormulaRings.tsx` (`FormulaRow`), `src/witcards/SubjectScreen.tsx` (one line above `ImportantTab`) |
| Ring ids exactly as `/api/stories/rings` returns them (exam / subject / class kept from the reply; `ringsOf()`, `ringsFailed()`, `reloadRings()`, `useFormulaRings()`); the viewer turns through the server's rings when a ring isn't in Home's row | `src/stories/api.ts` |
| ⭐ Formula bubble FIRST on Home (JEE + NEET), id `formula`, icon-kit star gold→pink as placeholder/offline face; tap → `/formula` | `src/home/StoriesRow.tsx` (`FormulaBubble`), `src/witcards/subjectArt.ts` (one-line art swap) |
| Formula screen: all rings grouped by subject with "x of 2 seen", glass error card + Retry | `app/formula.tsx`, `FormulaList` in `FormulaRings.tsx`; route added to the slide list in `app/_layout.tsx` |
| 🎯 Dream College empty bubble → new id `dream` (target art); alternate kept as a commented one-line swap; chosen college photo unchanged; `college` bubble and Colleges tile untouched | `subjectArt.ts`, `StoriesRow.tsx` (`DreamRing`) |
| ∞ Match bubble (JEE, portal on/resting) right after Dream, replacing the three portal rings on Home (`MatchPortals` kept, not rendered on Home); `ResumePrompt where="home"`, `schedulePrefetch`, resting look + `RESTING_NOTE` kept | `src/match/ui/portal/MatchBubble.tsx` |
| Shine order fixed: Formula `i=0`, Dream `i=1`, Match / first story ring `i=lead=2`, English/LR after; `n` = all items | `StoriesRow.tsx` |
| Match setup glass subject tabs (own colours, active tab's chapters only, per-tab counts, Select all / Clear on the active tab, count line over all tabs, deep links open the right tab, other tabs pre-mounted hidden after idle) | `src/match/ui/setup/SubjectChips.tsx` (`SubjectTabs`, old `SubjectChips` kept), `MatchSetup.tsx`, `ChapterList.tsx` (`head` prop) |
| Play over 5 chapters (server limit `MAX_CHAPTERS = 5`) now reads "Pick up to 5 chapters" with a note, instead of failing with a 422 (pre-existing issue the tester hit via Select all) | `LevelDock.tsx` (`max` prop), `MatchSetup.tsx` |
| `/api/art/v1` allows exactly one more public host: `pf` = `static.prod-images…/jobs/e040b72a-f0e4-4d3b-bdb9-c67176298512/images/` (`pi` = the 85b19c14 job path, as before) | `backend/features/art/router.py` |
| Tests | `backend/tests/test_phase104.py`, `phase104/p104_journeys.mjs`, `p104_perf.mjs`, `p104_shots.mjs` |

## 2. Art (crop only; nothing redrawn, recoloured, stretched or overlaid)
Bubble crops (1024² sources, measured on a 50-px grid overlay; circle = whole sphere + whole pill):
- Formula star `71a44e0b…` centre 512,515 r370 → `{x .1387, y .1416, s .7227}`
- Dream target `3a1d35d9…` centre 512,545 r400 → `{x .1094, y .1416, s .7813}`; alternate `2ea6bb79…` (pill under the sphere) `{x .0703, y .1172, s .8594}` in a comment (one-line swap).
- Match still `72da3e87…` and base `8cf87564…` share one layout: centre 513,520 r380 → `{x .1299, y .1367, s .7422}`.
- All four are served as 384-px webp derivatives through `/api/art/v1/{pf|pi}/384/…` (5–10 KB each), original URL as fallback; the placeholder (star icon / plus / ∞ glyph) stays if both fail, so art never shows broken.

**Transparent infinity layer** (`frontend/assets/images/match_infinity.webp`, 480×232 RGBA, **29 KB**), from `632a847b…` (infinity on white):
1. distance-from-white `d = 255 − min(R,G,B)`; core mask `d > 26`.
2. background = flood fill from the border + flood fill of the two loop holes; everything else is the object (fills white speculars inside the tube).
3. alpha = 1 inside the 3-px-eroded object; on the edge band (5-px dilation) `clip(d/70)`, Gaussian 0.6 px → soft anti-aliased edge; the drop shadow outside the band is dropped.
4. colour decontamination `F = (C − (1−α)·255)/α` (no white fringe).
5. crop to alpha bbox (856×414), Lanczos to 480 wide, webp q88.
Checks: composited on navy, white and mid-grey at 2×: no halo (shots `p104_match_bubble_*`); unit test asserts keyed corners + both loop holes fully transparent, ≤ 40 KB.
Placement: centred on the still art's infinity (511, 509.5 of 1024), 491 px wide (478 px of coloured tube + soft edge) = `MATCH_SPIN` in `subjectArt.ts`.
Deviation: the white-background infinity is a different render from the one inside the still art (aspect 2.07 vs 1.94), so at 0° the tube is ~4 % shorter than in the still art; scaled uniformly (no stretch). Side-by-side: `/tmp`-only compare, visually the same at bubble size.

Spin: `rotateY` 0→360° in 6 s, linear, `perspective(400)`. Native: Reanimated shared value + `useAnimatedStyle` (UI thread, no JS per frame). Web: a CSS keyframe on the layer (`will-change: transform`, compositor). Layers 2+3 exist only when `portal on && decor (not Reduce Motion, not Smooth Mode's slowest level) && !LOW_END` (web: `deviceMemory ≤ 2 || hardwareConcurrency ≤ 4`); otherwise the still art. While Home is not focused or the app is away the layer **holds still** (`animation-play-state: paused` / cancelled shared value, resumed from its angle) instead of unmounting, so leaving Home costs no extra work in the tap frame (deviation from "still art when not animating": Home is not visible then). The level/New badge sits at the ring's top-right corner, clear of the MATCH pill.

## 3. Portal (preview only)
```
cd /app/backend && python -m features.match.portal show
cd /app/backend && python -m features.match.portal set JEE on --by "phase104 builder: JEE Match portal ON in preview (owner order 24 Dec)"
```
Result: `/api/match/v1/catalog` → `features.portal = {"JEE": true, "NEET": false}` (updated_at 2026-12-24 22:36 UTC). This is the real `match_flags` doc the catalog reads (release.py's loader does nothing on preview; the portal CLI is in charge), not the dev override.
**Revert:** `cd /app/backend && python -m features.match.portal set JEE off --by "<who: why>"` (logged in `match_flags_log`).
`backend/data/match_release/portal.json` is unchanged (`{"JEE": true, "NEET": false}`; git shows no diff).

## 4. Numbers vs the Q targets (web export served locally, preview backend, fresh profile per run)
| Q | Meter | Before (pre-104 build) | After | Target | Status |
|---|---|---|---|---|---|
| Q-10401 Reach | rings reachable from Formula screen + subject screens | JEE 0/6 reachable with portal ON | **JEE 6/6, NEET 8/8** (journeys + pytest) | 100 % | met |
| Q-10402 SubjectOpen | phase102 `p102_perf.mjs`, 6× CPU / Fast 4G, 3 runs, median (tap Physics → `subject-totals`) | 1144 ms (portal ON); 1128 ms (portal off) | **1164 ms** (+20) | ≤ +50 ms | met |
| | same, NEET Botany | 3946 ms | **3949 ms** (+3) | ≤ +50 ms | met |
| Q-10404 Spin | `p104_perf.mjs` fps, 4× CPU, JEE Home, ∞ turning (`match-bubble-spinning` confirmed), 3 runs | idle 59.9 fps, scroll 59.0 fps, 0 long frames (3 portal rings) | **idle 60 / 60 / 60 fps, 0 frames > 50 ms (worst 17 ms); scroll 59.3 / 55.9 / 59.3 fps, 0 frames > 50 ms (worst 33 ms)** | ≥ 55 fps, 0 long frames | met (Plan 60 idle met) |
| Q-10405 TabSwitch | press → tab's chapters painted (2 rAF after display), 6× CPU, each tab 3× per run, 2 runs | n/a (chips) | **median 126–157 ms, max 165 ms** | ≤ 200 ms | Must met, Plan ≤ 100 missed |
| Q-10406 HomeTap | phase102 tap metric (pointerdown → first frame after paint), 6× CPU / Fast 4G | Dream 55 ms, Physics portal 170 ms | **Formula 58, Dream 41, Match 40 ms** (medians of 3) | ≤ 100 ms (Plan ≤ 61) | met (Plan met) |
| Home cold (for info) | p102_perf | home_tti 5258 / art 7726 ms | 5214 / 7553 ms | – | no regression |

The first Formula-row build measured +73 ms on Physics (rings mounted one frame after first paint, while the syllabus render was still pending). Fix: the rings mount only after the screen's chapters are in, then a frame, then idle (≤ 400 ms); the row's box is reserved from the first paint so nothing moves.

Raw: `/tmp/p104/*.json|log` (not kept under /app for disk).

## 5. Tests
- Own journeys `node phase104/p104_journeys.mjs`: **26/26 PASS** (JRN-10401…10416; JRN-10417 via the tester).
- Independent tester (`/app/test_reports/iteration_85.json`): every journey JRN-10401…10417 passed; light + dark; no page errors. Its findings and what was done:
  1. Select all → Play with > 5 chapters failed (pre-existing server limit) → fixed in the dock (Play says "Pick up to 5 chapters" + note).
  2. Resting tap opened setup so the note barely showed → resting tap now shows the note and stays on Home (JRN-10414). Deviation: the old offline-cached portal tap opened setup for offline practice.
  3. Dream ring is a plain disc for a chosen college with no photo → pre-existing (`Photo`, REQ-10422 "as today"); left for W11.
  4. Inactive tab names faint in light → fixed (the rim's opacity no longer dims the label).
- Backend: `tests/test_phase104.py` 5 passed; Match suites (phase90/91/95/96/97/97b/97c/98/99/99_conflicts, v2 rounds, lint, release r1, w4, w5b) **135 passed**; **goldens v2 86/86** (`parity.v2_check`); `test_phase102_speed` + `test_phase102_p2` passed; RF `test_phase18` passed.
- Known legacy failures (pre-existing, listed in `phase102/full_suite_99c.log`): `test_phase34a_stories::test_read_api_serves_every_ring_with_both_svg_looks` (expects 10 slides, rings have 40), `test_phase13::test_scoring_tamper_and_idempotent`, `test_phase14::test_weak_and_revision`.
- Lint: ESLint clean on all touched files; `tsc --noEmit` clean.

## 6. Shots (`phase104/shots/`, 412×915, light + dark)
`p104_home_jee_*`, `p104_row_jee_*`, `p104_home_neet_*`, `p104_row_neet_*`, `p104_formula_jee_*`, `p104_formula_neet_*`, `p104_subject_physics_*`, `p104_subject_botany_*`, `p104_match_tabs_jee_*` (Physics 2 + Chemistry 1 chosen), `p104_match_tabs_neet_light`, and the ∞ bubble at 3× (`p104_match_bubble_still_*`, `_turn1_*`, `_turn2_*`). Match setup keeps its own light world in dark mode (pre-existing `WorldScreen`).

## 7. Other deviations / calls (interpreted)
- Ids: the live API returns `jee-physics-11` style ids (the requirement's note had it the other way round; `jee-phy-` is the Match chapter prefix). The code never builds ids: it groups what `/api/stories/rings` returns, so either form works.
- Labels: "Formula / Class 11 · 12" and "Match / Play" (two lines, the row's fixed label height).
- The ∞ band uses the old portals' candy colours in one ring.
- Low-end heuristic is web-only; on native the existing Smooth Mode frame probe is the tier (no new device-info dependency).
- No seed or test data was created: only throwaway guest ids (`p104*`, `t104-*` in localStorage); the tester's one guest set IIT Delhi as dream college and started a few Match practice rounds. No Mongo data was deleted.
