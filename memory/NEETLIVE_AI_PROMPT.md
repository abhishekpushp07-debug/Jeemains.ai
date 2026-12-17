# Prompt for the neetlive.ai builder (written 17 Dec 2026 by the app-side agent)

Build **neetlive.ai**: the NEET website and the NEET test + account backend for the Witcircle app.

## Why it exists
The Witcircle mobile app (JEE + NEET) is ready for the stores. For JEE it already gets accounts, tests, results and the
All India series from jeelive.ai through the app's own server. For NEET it will get exactly the same things from
neetlive.ai. The app server switches its NEET source to you with only an address and a key, with no new app build. So your
API must answer **the same requests, in the same shape, as jeelive.ai's API does today.** Copy jeelive.ai's API
contract and change only what NEET needs.

## Golden rules
1. Same paths, same fields, same envelope as jeelive.ai: every answer is `{ "data": ..., "error": null, "meta": { "api_version": "1" } }`,
   and errors use `{ "data": null, "error": { "code", "message" }, "meta": {...} }` with the right HTTP status. Fields may be added. Never rename
   or remove one without writing to the app team first.
2. Phones never call you directly. Only the app's server does, with your key. Accept the same server headers as jeelive.ai:
   `X-JL-Relay` (shared secret = the app's APP_SERVER_KEY), `X-JeeLive-Student-IP` (the student's real IP, for your limits),
   `X-JL-Surface` = android | ios | web on sign-up, test start and submit (to count the sign-up channel as "app").
3. Sessions are cookies, as on jeelive.ai: an access cookie plus a rotating refresh cookie. The app server keeps each student's cookie jar.
4. You own accounts, papers, attempts, grading, results, solutions, analysis, PDFs and the series. The app owns Rank, colleges,
   cutoffs, Rapid Fire / Quiz, Mission and Dream college. Never copy or recompute the other side's data.
5. Never delete student data. Submits are idempotent: a repeated submit returns the same result and never makes a second attempt.

## What to build (mirror of jeelive.ai's API)
- **Accounts (phone + PIN):** `POST /auth/phone`, `POST /auth/phone/signup`, `POST /auth/pin`, `POST /auth/login`,
  `GET /auth/session`, `POST /auth/refresh`, `POST /auth/logout`, `GET /auth/me`. Student fields include name, phone,
  exam "NEET UG" and class_level 11 / 12 / dropper.
- **Profile:** `GET/POST /profile`, `/profile/display-name`, `/profile/avatar` (`/profile/rank-details` optional, as on jeelive.ai).
- **Catalogue:** `GET /meta`, `GET /catalogue`, `GET /catalog/exams`, `GET /catalog/exams/{exam}`. Every row has a type: pyq
  (by year), full mock, chapter test, series test. It also has subject and chapter (Physics, Chemistry, Botany, Zoology),
  `class_level`, question count, duration and marks.
- **Tests:** `POST /sets/{id}/start`, `GET /my/sets/{id}`, `GET /attempts/{id}`, `POST /attempts/{id}/begin`,
  `PUT/POST /attempts/{id}/answers/{qid}`, `/visit`, `GET /attempts/{id}/status`, `POST /attempts/{id}/submit`, `/bonus`, `/timeline`.
- **Results:** `GET /attempts/{id}/analysis`, `/analysis/report.pdf` (the same bytes every time for the same attempt),
  `/analysis/share.png`, `/solution`, `/solution/{qid}`, `POST /solution/open|close`, `/learnings`, `/attempts/{id}/leaderboard`.
- **My tests and mistakes:** `GET /my/tests`, `/my/chapters`, `/my/misfire`, `/my/misfire/summary`, `/my/misfire/mocks`,
  `POST /my/misfire/{id}/try|done`.
- **All India NEET series:** `GET /series/all-india-neet`, `/series/all-india-neet/history`, `/series/all-india-neet/streak`,
  `GET /series-leaderboard`, `GET /leaderboard`. This mirrors jeelive.ai's `all-india-jee` series: schedule, each day's paper, live window,
  result time, streak.
- **CEO numbers (read-only, bearer token):** `GET /api/ceo/signups` and `GET /api/ceo/signups/daily`, with the canonical uid in every row.

## NEET specifics
- Paper pattern: 180 questions, all compulsory (Physics 45, Chemistry 45, Botany 45, Zoology 45), 180 minutes, +4 / −1 / 0,
  720 marks. Integer questions only if NTA uses them.
- Shelves the app shows: PYQ papers by year, full mocks, chapter tests, and the All India NEET series. A test row carries its
  source, which the app labels "neetlive.ai".
- Hindi / English: give each question's language, if offered.
- Pictures in questions and solutions: absolute https URLs, never private storage links.

## Hand over to the app team (one message)
1. A **staging** address and a key, then a **live** address and key. The keys go into the app server's secure settings, never into the app.
2. Three TEST accounts (phone + PIN) on staging: one new, one mid-way, one with finished tests.
3. A contract document: every request and answer with an example, plus `api_version`.
4. A short go-live checklist: key rotation, rate limits, uptime contact.

## Not needed from you
- Rank, college predictor, cutoffs, Quiz / Rapid Fire cards (the app has 7,500+ checked NEET cards; the owner can share the
  `neetlive-content.zip` bundle if the website also wants a quiz).
- Any app screens. The app is already built and waits only for your NEET tests and accounts.
