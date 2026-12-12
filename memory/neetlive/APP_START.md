# APP_START — what the mobile app can rely on today (Phase 54, Dec 2026)

Short list for the mobile-app work that may start after G5. The website stays the primary surface. All calls are under `/api`, the session is the website's cookie session. Details per phase: APP_CONTRACT_NOTES.md.

## Ready to rely on (proven in G3–G5 suites)
- **Auth (students):** `POST /api/auth/phone/signup` (phone + PIN + confirm), `POST /api/auth/phone` (sign in), `GET /api/auth/session`, `GET /api/auth/me`, `POST /api/auth/refresh`, `POST /api/auth/logout`, `POST /api/auth/pin` (change PIN), `POST /api/auth/pin/reset` (Forgot PIN). Account delete with an optional fixed-list reason. Proof: g5_accounts_iso43 (117 / 117).
- **Catalogue:** `GET /api/catalog/exams`, `GET /api/catalog/exams/neet-ug` (NEET UG only: Mock Tests, PYQ Papers, All India NEET Test Series; Chapter-wise is Off at start), `GET /api/sets`, `GET /api/sets/{id}`.
- **Player:** `POST /api/sets/{id}/preflight`, `POST /api/sets/{id}/start` (`start_key`, `device_checked`), `POST /api/attempts/{id}/begin`, `GET /api/attempts/{id}`, pictures via `GET /api/attempts/{id}/assets/pack` / `assets/links`, answers `PUT /api/attempts/{id}/answers/{qid}` with `{"value": "A"|"B"|"C"|"D"|null, "revision", "request_id"}`. 180 MCQ, 45 each Physics / Chemistry / Botany / Zoology, 180 minutes (`rules.minutes` is the truth for the timer).
- **Submit:** `POST /api/attempts/{id}/submit` (`{"manual": true}`); the receipt comes back at once, grading finishes in the background.
- **Result:** `GET /api/attempts/{id}/results`. +4 / −1, out of 720; a dropped question lowers that subject's and the total's maximum (e.g. Chemistry 176, total 716). The **latest key version is the default**; `?score_version=original` gives the score as submitted; `grade_versions` lists the versions with the owner's note.
- **My Tests:** `GET /api/my/tests?tab=completed|progress|saved` (with `counts`; `GET /api/attempts` is the plain list). Open on Completed when `counts.progress` is 0 (web rule from Phase 54 C2).
- **Analysis:** `GET /api/attempts/{id}/analysis`, `/analysis/questions` (same `score_version` rule). Compare (cohort and with a friend) uses the latest key, like rank and the leaderboard.
- **PDF / picture:** `GET /api/attempts/{id}/analysis/report.pdf`, `POST /api/attempts/{id}/report`, `GET /api/attempts/{id}/analysis/share.png` — each takes `score_version`; the share picture prints the configured public site (neetlive.ai).

## Stays off for the app for now
- **Rank** (national rank screens and scenarios): not part of the app start.
- **Dream:** answers a soft "off" (`?soft=1` → 200 off; plain call 503) until its server and key exist.
- **Rapid Fire** (and other JeeLive-only extras such as High Chance and BITSAT words): not on NeetLive.
- Also not for the app yet: invite / referral (soft "off" like Dream), Chapter-wise (Off at start, owner switch).

## Rules the app must keep
- NEET UG only, A–D only, no numerical box; read exam profile and time rates from the server, never hard-code.
- Hinglish labels exactly as on the website.
- TEST accounts only for trying it: see test_credentials.md › "Phase 54 G5 fixtures".
- **Series days (Phase 55):** `GET /api/series/all-india-neet/days` (public, same for everyone, Cache-Control public max-age=30): the days, times (opens 00:01, last start 20:59, closes 23:59 IST) and date words; `placeholder` true until the owner's first save.
