# NeetLive app contract notes (for Phase 84, the mobile app)

Notes the app build must honour. Each note names the phase that set it and the evidence.

## Phase 26 — NEET UG is single-correct MCQ only (Dec 2026)
- Every NEET UG question the API serves is `type: "mcq"` with four options and one key, A to D. The app has no numerical answer box, no number keypad and no decimal or sign handling for NEET.
- The answer save contract stays `PUT /api/attempts/{id}/answers/{qid}` with `{"value": "A" | "B" | "C" | "D" | null, "revision", "request_id"}`. A digit, a decimal or any other letter is never valid for NEET. The server already refuses values that are not among a question's options.
- Keyboard and hardware keys: A–D (and a–d) choose an option; the digit keys 0–9 do nothing (web player: `MCQ_ONLY` in `frontend/src/lib/examProfile.js`).
- Wording: no "numerical" or "integer" words on NEET student screens: instructions, player, result, solutions, analysis, the PDF reports, Choice, High chance or Score 650 (walk `scripts/neetlive/p26_walk.py`, 0 words at 340, 390 and 1440, light and dark).
- Profile: `profile.numerical` is `false` (both `backend/assets/exams/site.json` and `frontend/src/exam-site.json`); the app should read it rather than hard-code it. JEE builds keep `numerical: true`.
- Score 650: papers are 180 questions, 45 per subject (Physics, Chemistry, Botany, Zoology), MCQ only, out of 720 (`GET /api/score200/home` returns `name: "Score 650"`, `maximum: 720`). There is no credited-figure rule for NEET (`profile.score_figures: null`).
- Content entry refuses numericals for NEET, so the app never meets one. If a non-MCQ NEET question ever arrives, show "Is sawaal ke options nahi mile. Isse chhod kar aage badhiye." (web `player-mcq-only-note`), never an input box.

## Phase 28 — chapter time (Dec 2026)
- Minutes a question (NEET UG): Physics 1.4, Chemistry 1.0, Botany 0.8, Zoology 0.8. 45 a subject = 63 + 45 + 36 + 36 = 180 minutes. A made paper's time = the sum rounded up to a whole minute, 180 at most.
- The app must read the rates from the server, never hard-code them: `minutes_per_question` in `GET /api/choice/home`, `GET /api/high-chance/chapters` and the Misfire home; the owner can change them in Super Admin › Student Choice (each change is a new revision; the website follows within 15 s).
- Every made paper uses the same rates: chapter tests, Choice, Misfire Mock, High chance, Score 650 fresh (weightage) papers, Matched mocks, and the analysis par (90 % of the paper's time shared by the rates).
- Fixed papers stay 180 minutes whatever the rates: All India / live series, PYQ papers and the 24 Score 650 original mocks.
- The paper's `rules.minutes` sent with every set is the truth for the timer; the app never recomputes it.

## Phase 29 — High Chance syllabus units

- High Chance uses 4 subjects: Physics, Chemistry, Botany, Zoology (from the profile; the app must not assume 3 or a Mathematics box).
- Units are the NMC NEET UG units (version `neet-ug-hc-units v1 (NMC 22 Dec 2025)`): Physics 20, Chemistry 20, Botany 8, Zoology 8 (Biology split by chapter). Read them from the server (`GET /api/admin/high-chance/{exam}/gaps`, `GET /api/high-chance/coverage` → `units[s]`), never hard-code.
- Book labels PHY- / CHE- / BOT- / ZOO-; MAT- is not offered for NEET. The exam slug in every High Chance call is the home exam (`neet-ug`), never `jee-main`.

## Phase 30 — the series address (one per-exam constant)

- NeetLive's All India series: page `/series/all-india-neet`, id `all-india-neet-2026-27`, title "All India NEET Test Series", API `/api/series/all-india-neet` (+ `/history`, `/streak`, `/my-days`, `/compare`, `/insights`, `/leaderboard`). The same contracts as the old routes (same endpoints, `series_const.alias`).
- The app reads the address from one constant per exam (back `tejas/series_const.py`, front `lib/exams.js` SERIES; LOCAL values in site.json / exam-site.json) — never hard-code `all-india-jee`. The old `/api/series/all-india-jee…` routes stay in code (JeeLive) and are not used by NeetLive screens; old web addresses redirect to the NEET path.
- While the series is hidden the catalogue answers `coming_soon: true` (no `set_id`, nothing startable) and `placeholder_dates: true`: show a calm "Series coming soon", never the placeholder dates as real ones. Papers: 180 questions / 180 min / +4 −1, exam "NEET UG".

## Phase 31 — words

- The app must use the same word map: NEET UG, Physics / Chemistry / Botany / Zoology, marks out of 720 and rank; never "JEE", "Maths", "numerical", "shift", "BITSAT", "COMEDK", "JoSAA", "IIT / NIT", "teeno subjects", or "AI" on a student screen. Percentile only when quoting NTA ("not an official percentile").
- `profile.percentile_words` (false on NeetLive) — hide percentile tiles; `GET /api/attempts/{id}/analysis` already omits the percentile metrics there. Solution label from the API: "Generated solution".

## Phase 32 — collected (G3 closed)

For the app (Phase 84), in one place: exam profile NEET UG (180 = 45 × P / C / B / Z, MCQ A–D, +4 / −1, 720, Biology total) — Phase 23 / 26; Score 650 — Phase 26; chapter time rates — Phase 28; High Chance 4 subjects and NMC units — Phase 29; series address /series/all-india-neet + coming soon — Phase 30; words and percentile_words — Phase 31. Health names the service from site settings (neetlive.ai). /api/openapi.json is owner-only (401 signed out, 403 student, 200 owner) and is never needed by the app.
