# Phase 30 · The series constant (G3 "The exam", part 10 of 12)

Phase version: phase-30
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 30 (B–X); fixed A / Y / Z: `../plan/README.md`.

What Phase 29 delivered:
- High Chance uses the NMC NEET units (P 20, C 20, B 8, Z 8).
- 13 High Chance screens now use the home exam.
- Independent test: iteration 384, all findings fixed. Routes are 485 / 527.

Carried from earlier phases (FIX_LIST):
- `/series/all-india-jee` still opens and is empty.
- The All India NEET Master type page has no path line.
- Students who open the series or 2027 page address directly see "not live yet".
- A series paper is still tagged "JEE Main" behind the scenes.
- The series record is seeded hidden with JEE placeholder dates.
- `master_jee_series_iso181` fails 4 of 17 date checks.
- Speed probe: the timing check uses an old JeeLive catalogue address that returns 404 on NeetLive.

## Overall goal
The All India series becomes a NEET series end to end:
- **One address constant** (front and back), made per-exam: `/series/all-india-neet`, series id `all-india-neet-2026-27`, API under `/api/series/all-india-neet/*`.
- **Every series surface on the new path:** hub, leaderboard, /my-days, insights, analysis, StartSheet, test pass and share links.
- **Old JEE series addresses** redirect students to the NEET ones.
- **Home banner** is owned by NEET UG. The title is "All India NEET Test Series", and papers are 180 questions / 180 min.
- **Series admin** lives under Master › NEET UG › All India Test Series, with its path line.

Decisions:
- **Old API paths:** the old `/api/series/all-india-jee/*` routes stay in code (hide, don't delete) but aren't used by NeetLive screens. Add the new routes and record their contracts. Route count goes up and none is removed.
- **Dates:** the series dates aren't confirmed. Use clearly marked placeholder dates in LOCAL config, keep the series hidden until the owner sets Live, and keep it in `PENDING_OWNER.md` (non-blocking). The hub shows a calm "Series coming soon" state when nothing is live, never a dead end.
- **Paper tag:** series papers are tagged NEET UG, with no "JEE Main" tag behind the scenes on a NeetLive series paper. Check this with a data search.
- **Date-bound tests:** fix `master_jee_series_iso181` so it doesn't rely on the date (use a fixed clock).
- **Speed probe:** repoint it to the NeetLive catalogue address and re-take the baseline honestly.
- **App note:** add the new series address to `APP_CONTRACT_NOTES.md`. Add a MACHINE CHANGELOG line: series constant made per-exam.
- **Search check:** `rg "all-india-jee"` returns 0 hits on student paths; any hits left are JEE-only code, each explained in `LEDGER_P30.csv`.
- **Word pass:** "teeno subjects" → "chaaron subjects" is NOT this phase (it's Phase 31's word pass), unless the line sits on a series screen.
- Same rules as before: re-run every earlier guard; routes ≥ 485 / 527 with none removed; speed ≤ +5%.

## Functional requirements
- REQ-269 [always] The series address shall live in one per-exam constant (front and back). For NeetLive it shall be `/series/all-india-neet`, with id `all-india-neet-2026-27`.
- REQ-270 [always] Series APIs shall be served under `/api/series/all-india-neet/*` with recorded contracts. Old JEE series APIs shall stay in code but not be used.
- REQ-271 [event] When a student opens an old `/series/all-india-jee…` address, the system shall redirect them to the matching NEET address.
- REQ-272 [always] Hub, leaderboard, /my-days, insights, analysis, StartSheet, test pass and share links shall all use the NEET path.
- REQ-273 [always] The Home banner shall be owned by NEET UG. The series title shall be "All India NEET Test Series", and its papers shall be 180 questions / 180 min, tagged NEET UG.
- REQ-274 [always] Series admin shall sit under Master › NEET UG › All India Test Series, with its path line. A hidden series shall show students a calm "coming soon" state.
- REQ-275 [always] `master_jee_series_iso181` shall not depend on the date. The speed probe shall use the NeetLive catalogue.
- REQ-276 [always] The isolated series suite on the new id, the app note, the CHANGELOG line and the ledger shall be done, with 0 "all-india-jee" on student paths. Guards green. Routes ≥ 485 / 527. Speed ≤ +5%.

## Journeys
- id: JRN-246
  steps: As a TEST student, open `/series/all-india-jee` and one deeper old series address.
  expected: Each redirects to its `/series/all-india-neet` equivalent.
- id: JRN-247
  steps: Home → series banner → hub, at 390 px and on laptop, with the series hidden; then as owner set a TEST series paper Live.
  expected: "All India NEET Test Series". A calm "coming soon" while hidden. Once Live, the hub shows the 180 / 180 min paper. No sideways scroll, no page errors.
- id: JRN-248
  steps: A TEST student starts the TEST series paper from the StartSheet, submits, and opens the leaderboard, /my-days, insights and analysis.
  expected: All on NEET paths, with 4 subjects and no JEE wording.
- id: JRN-249
  steps: Copy a share link and the test-pass link.
  expected: Both use `/series/all-india-neet`.
- id: JRN-250
  steps: As owner, open Master › NEET UG › All India Test Series.
  expected: Series admin with its path line "Website aur App: Home › NEET UG › All India Test Series".
- id: JRN-251
  steps: Search the series paper data for a "JEE Main" tag, and the student code paths for "all-india-jee".
  expected: 0 on NeetLive series papers and student paths. Any remaining hits are explained in the ledger.
- id: JRN-252
  steps: Run the isolated series suite on the new id plus the fixed-clock `master_jee_series_iso181` and every guard; count routes; run the speed median of 3 on the NeetLive catalogue probe.
  expected: All green. Routes ≥ 485 / 527 with none removed. Speed recorded from a real 200 probe, ≤ +5%.
