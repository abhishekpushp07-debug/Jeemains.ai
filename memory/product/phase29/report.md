# Phase 29: JEE TARGET MARKS, COLLEGE COMPARE, DREAM COLLEGE (port of the reference Rank and Dream code)

Date: 2026-12-13. No Universal Key or LLM was used. No old-app host was contacted. The no-old-app guard found 0 hits in 9 live paths. No git writes. `/api/openapi.json` returns 200.

## What was built
### Backend (`backend/features/rank/`)
The reference rules were copied line for line; only imports and data paths changed.

- **`jee_cutoff.py`**, from `rank_tools.py`:
  - TARGET MARKS: `POST /api/rank/target/jee`.
  - COLLEGE COMPARE of saved branches: `POST /api/rank/compare`.
  - College vs college: `POST /api/rank/compare/colleges` (JEE Main; other exams get 422, REQ-737).
- **`jee_pdf.py`**: the reference target PDF, `POST /api/rank/pdf/target/jee`, branded Wit Cards with estimate wording.
- **`dream.py`** (new, from `dream.py`): Dream colleges kept with the Wit Cards account.
  - Routes: `GET /api/rank/dream`, `PUT /api/rank/dream/dreams`, `POST /api/rank/dream/cheered`.
  - Same merge rule as the reference: the phone sends its list plus the account list it edited, so another device's dreams are never wiped. Max 5 per exam.
  - Writes are guarded by a revision number, so two phones saving at once can't overwrite each other.
  - A guest's list lives under the guest id. It joins the account **once** on sign-up, through the existing guest merge (`register("dreams", ...)` in `accounts/merge.py`).
  - `mocks` is always `[]`: Wit Cards has no full mock tests, so the mock endpoints were not ported.

### Frontend (Rank tab only; Home is not touched, REQ-735)
- **Ported files:**
  - `src/jl/rank/`: `TargetMarks`, `Compare`, `CompareColleges`, `compareKit`, `CollegeBranches`, `colleges`.
  - `src/jl/dream/`: `DreamPanel`, `DreamMeter`, `ProgressChart`, `DreamShare`, `need`, `useDreamToggle`, and `store` (the reference store on our account and guest calls).
- **Wiring in `app/(tabs)/rank.tsx`:**
  - TARGET MARKS, COLLEGE COMPARE and DREAM COLLEGE now open their tools.
  - The tool grid shows the saved counts ("2 college · 2 branch", "1 dream chune").
  - The dream store follows the signed-in account or the guest.
- **Phase 28 buttons now lead to working tools:**
  - COLLEGE WORLD's **Dream** button pins a dream with its marks needed: "🎯 Dream mein juda: 170 marks chahiye".
  - **Add to Compare** fills COMPARE's branch view.
  - The `dreamSoon` stub is gone. The temporary `TargetKit` from Phase 28 is replaced by the real `TargetMarks`.
- **Prefill:** TARGET MARKS starts from Meri details, like the other tools. COMPARE works out marks for Meri details' profile.
- **Other exams:** BITSAT, COMEDK, JEE Adv and WBJEE in each tool's switch say "Jald aa raha hai" in the form's colour (REQ-737). The college-search line now reads "JEE Main ka koi bhi college".

**Not ported, with reasons:**
- **HomeDream card:** Home stays unchanged (REQ-735).
- **DreamCheer ("Dream Unlocked") and the routine:** both fire only when a full mock score crosses a dream. Wit Cards has no full mocks, so they could never run. Porting them would also pull in the arena cheer squad, sound and juice code (tens of KB). **Your call:** see the question at the end.
- **The COMEDK / BITSAT / Adv / WBJEE parts:** they come with the other exams (REQ-737).

## Journeys (production export, test-5 with Meri details: rank 15,000 / OBC-NCL / Female / Rajasthan)
- **JRN-340:** TARGET MARKS opens prefilled. Picking NIT Trichy shows every branch with marks per paper type. Row 0: "Computer Science and Engineering · Other state · Open · Female-only · Closing 3,545 CRL · R5". Opening it shows every round.
- **JRN-341:** COMPARE → add NIT Trichy and NIT Warangal → the side-by-side table, including the easiest-branch line.
- **JRN-342:** "Add to Compare" on two COLLEGE WORLD cards → COMPARE's branch view shows both (`cmp-items: 2`) with its table.
- **JRN-343:**
  - The Dream button on a card shows "Dream mein juda: 170 marks chahiye".
  - DREAM COLLEGE lists it with its marks needed.
  - After a reload it is still there, read from the account.
  - Guest dreams moving into the account once on sign-up is covered by the backend test below.
- **JRN-344:** the other exams in TARGET, COMPARE and DREAM say "Jald aa raha hai".

## Measurements
**Q-220 Accuracy: 0 differences.**
- `tests/test_phase29_accuracy.py` runs 500 random inputs against the reference modules, which are imported in the test only. 125 of each:
  - TARGET MARKS (college, category, gender, PwD, state, plus unknown colleges).
  - Saved-branch COMPARE (1–3 items, real and unknown seat paths).
  - College vs college (1–3 colleges, including unknown ones).
  - The Dream list merge rule (two phones, removals, the 5-dream limit).
- The Dream "marks needed" is the target's final-round marks, which `need.ts` reads from `/target/jee` as the reference does. So equal target rows mean equal Dream needs.

**Q-221 Look parity: 0 unexplained differences.**
- Side-by-sides: `shots/sbs_target_340.jpg`, `sbs_compare_340.jpg`, `sbs_dream_340.jpg`.
- Explained differences:
  1. Phase 27's Wit Cards title and details bar.
  2. Other exams are "Jald aa raha hai".
  3. The Dream Meter shows its no-mock state ("Pehla full JEE Main mock do…"). The reference picture has mock data, which Wit Cards does not have.
  4. To avoid cut text (Q-225): the COLLEGE COMPARE tile's count line can wrap to 2 lines, and a branch line in COMPARE's branch cards can wrap to 2.

**Q-222 Speed (production export, median of 10)**

| CPU | TARGET pick → result | COMPARE add college → table |
|---|---|---|
| 1× | 110 ms | 127 ms |
| 4× | 181 ms | 200 ms |

Plan is 500 / 250, so both are inside Plan.

**Q-223 Lightness: +64 KB.**
- JS grew by +65,709 bytes (≈ +18 KB gzipped), comparing the Phase 28 export with the Phase 29 export.
- **This is inside Must (≤ 100 KB) but not Plan (≤ 50 KB).** The ported tools' own code is about this size: TargetMarks, Compare and CompareColleges alone are about 1,000 source lines.

**Q-224 Isolation: 0.**
- Only `backend/features/rank/*`, `frontend/app/(tabs)/rank.tsx`, `frontend/src/jl/rank/*`, `frontend/src/jl/dream/*` and two new backend tests changed.
- Home, Quiz, Battles and Mission are untouched.
- Phase 22 and 28 accuracy tests pass.
- Backend suite run alone: see the end of this report.

**Q-225 Layout: 0 cut or overlapping text.**
- Checked every text node of every new screen and sheet in 18 states × 390×844 and 340×720.
- States: TARGET open / list / rounds / other exam; COMPARE open / colleges / table / branches / branch table; COLLEGE WORLD after Dream; DREAM panel / meter / other exam.

## Shots: `shots/`
- `ours/<state>_{390,340}.jpg`: the states above.
- `sbs_target_340.jpg`, `sbs_compare_340.jpg`, `sbs_dream_340.jpg`: reference vs ours.

## Question for root
Wit Cards has no full mocks, so the Dream Meter's progress chart, the "Dream Unlocked" cheer and the Dream share card can never fill.

Should the latest Rank World or Meri details marks count as the student's "score" for the meter? That would be a small, honest bridge, but it is a reinterpretation, so I left it out.

## Clean-state checks (2026-12-12, 05:35 UTC)
- **Backend suite**, run alone with nothing else running: **281 passed**, 0 failed, 12 m 05 s.
  - Two earlier runs showed different timing-sensitive failures each time: the websocket-through-ingress handshake, the Cup Night QA-clock loop, and 503s. They happened while about 37 leftover local static servers from my measurement runs, and the deployment scan, were still running.
  - The same tests pass on their own, and the whole suite passed once those servers were stopped.
- **Smoke** (preview, test-5): Home, Me, Rapid Fire arena, Rank World, CUT OFF and COLLEGE WORLD (list shown) are all ok, with 0 page errors.
- **Deployment health check:**
  - Export and type check pass, and ESLint is clean.
  - The frontend uses only `EXPO_PUBLIC_BACKEND_URL`; the backend reads Mongo, the DB name and the share URL from the environment.
  - No preview, localhost or old-app hosts are in live code (no-old-app guard: 0).
  - `/api/health/content` reports ok with `files_ok: true`, and `/api/openapi.json` returns 200.
  - Test seeding is off (`WC_ALLOW_TEST_SEED` unset), and both QA clocks are off (`rf_qa` daily_clock and cup_clock: `on: false`, offset 0).
  - `/jeelive_reference/` is git-ignored. The Phase 28/29 accuracy tests now skip when it is absent, so a deployed copy never needs it.
  - The deployment agent's two warnings existed before this phase:
    1. The root `.gitignore` has `.env` lines; the platform injects env itself.
    2. `app.json` has no app icon; the build doesn't fail, but store builds will want one.
- **Browser checks:** `p27-rank-fixed-look-tiles`, `rank-home-link-chart-share` and `rank-shell-details-world` now expect the working TARGET / COMPARE / DREAM tools, plus "Jald aa raha hai" for other exams. All pass, and `rank-neet-soon` passes.

## Phase 29 follow-up: Dream score (root's decision, 2026-12-12)
Wit Cards has no full mocks, so the student's latest saved marks now count as the Dream score once a dream is set.

**What it does**
- **Where the score comes from:** a Meri details save with marks, or a Rank World marks query.
- **Chart:** each save is one point (newest first, up to 30), titled "Saved marks (estimate)".
- **Dream Unlocked:** plays the first time a saved score reaches a dream's marks. It counts only dreams picked before that save, hardest first, as in the reference.
- **Once per dream:**
  - The server claims each dream atomically, so it plays once on any device, even with parallel saves.
  - Dropping below and crossing again does not replay it. This is the reference rule: once per dream college.
- **Guests:** their points live under the guest id and join the account once on sign-up, through the existing guest merge.

**Backend** (`features/rank/dream.py`)
- `POST /api/rank/dream/score` takes `{marks, at}` and returns `{mocks, cheer}`. It does nothing until a dream is set.
- `GET /api/rank/dream` now returns the points.
- `GET /api/rank/dream/cheer.m4a` serves our copy of the reference cheer track.
- The guest merge now also merges points.

**Frontend**
- `src/jl/dream/DreamCheer.tsx` and `routine.ts` are ported from the reference. The routine is the dance timing, so it needs no mocks.
  - The arena scene comes from our server (`sceneArt`), and the track from the route above.
- `store.ts` gained `recordScore` and `claimCheer`.
- `app/(tabs)/rank.tsx` hosts the celebration and reports Meri details saves; `RankWorld.tsx` reports marks queries.
- Reduce Motion follows the reference rules: no confetti cannons, the celebration goes straight to its card, and there is no "phir se dekho" replay.

**Tests**
- `tests/test_phase29_dream_score.py` (5 tests):
  - The crossing rule as a unit test.
  - The score counts only once a dream is set.
  - Each save is one point, and the same save twice gives one point.
  - Cheer fires once per dream, including across drop-and-recross.
  - 5 parallel saves produce exactly 1 cheer.
  - Points join the account once on sign-up, and the cheer track route works.
- The Phase 29 accuracy test still finds 0 differences.

**UI check** (preview, test-5, dream IIIT-Delhi CSE needing 170):
- Rank World 187 marks → "Dream Unlocked" plays (`shots/score/cheer_motion.jpg`), then the card reads "TARGET 170 · TUMHARA SCORE 187 · UPAR +17 · Saved marks (estimate) · … estimate, guarantee nahi", with SHARE and Continue (`cheer_card_motion.jpg`).
- A second save of 190 gives no second celebration.
- DREAM COLLEGE's meter shows the two points: best 190, average 189, +3 per save (`meter_after.jpg`).
- With Reduce Motion: no cannons, and the card appears at once (`cheer_reduce.jpg`, `cheer_card_reduce.jpg`).

**Size:** +19 KB JS for this follow-up. The cheer reuses Rapid Fire's ported cheer squad and confetti, which are already in the app. Phase 29 in total is +85 KB, inside Must.

**Known wording:** the reference meter text still says "LAST MOCK / pichhle mock se / FULL MOCKS". Each point is titled "Saved marks (estimate)". I left the reference labels unchanged; renaming them is one small text change if you want it.

**Clean state after the follow-up** (06:13 UTC):
- Backend suite run alone: **286 passed**, 0 failed.
- Smoke: Home, Me, Rapid Fire arena, Rank World, CUT OFF and COLLEGE WORLD all ok, 0 page errors.
- `/api/health/content` reports ok, and `/api/openapi.json` returns 200.
- ESLint and type check are clean; the no-old-app guard finds 0.

**Wording (root, 06:14 UTC):**
- The meter now says "LAST SAVED" (was "LAST MOCK") and "PROGRESS · n SAVED MARKS" (was "FULL MOCKS"), at the same sizes. Both fit at 340 (`shots/score/meter_340.jpg`).
- Dream, Rank API and accuracy tests: 9 passed.
- One other cut text at 340, not touched because this edit was text-only: the dream row's branch name "Computer Science and Engineering" is truncated (the reference's one-line limit).
- **Dream row branch name (root, 06:17 UTC):** the branch now sits under the college at the card's full width, wrapping to 2 lines. It was squeezed to 63 px beside "✓ Pahunch mein" and cut. 0 cut text in the meter at 340 (`shots/score/meter_branch_340.jpg`, `meter_branch_390.jpg`, `meter_340.jpg`). Dream tests: 9 passed.
