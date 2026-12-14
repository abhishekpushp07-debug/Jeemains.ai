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

## Phase 63 — practice engines quick-check (Dec 2026; a Witcircle feed note)
- Solution button during a paper: on NeetLive it is now offered on NEET UG papers (before, `solution.offered` was always false with `reason: "exam"`, because the rule named JEE Main only). Same block shape: `GET /api/attempts/{id}/solution` → `{solution: {offered, reason, reason_text, ...}, status, deadline, server_now}`; the open / close / content doors are unchanged. The owner's switch kinds keep their keys; on NeetLive two labels read `PYQ aur NEET 2027 paper` and `Baaki NEET UG practice tests` (JeeLive's are unchanged).
- Unchanged shapes (checked): Student Choice `GET /api/choice/bank`, `POST /api/choice/papers` (modes pick / random / misfire; 180 at most, 45 a subject, minutes from the rates), Misfire `GET /api/my/misfire/summary`, `/api/my/misfire/mock-home`; Chapter-wise catalogue `GET /api/exam-navigation/neet-ug/catalogue?kind=chapters` (404 while the switch is Off); `/api/question-tags/{set_id}?soft=1`; `/api/competitions`, `/api/book-series`, `/api/guides`.
- Every one of these is addressed by a stable id (set / paper / attempt) with its `revision` / `version`; a Choice or Misfire paper is a stable `tejas_choice_papers` id derived from the student and the request key.

## Phase 66 — High Chance supply shape (for G9 / Witcircle; Dec 2026)
- Student doors (signed-in, the same for every student, no answers): `GET /api/high-chance/bank?exam=neet-ug` → `{subjects: {Physics|Chemistry|Botany|Zoology: {open, count}}, max_questions: 180, minutes_per_question}`; `GET /api/high-chance/subjects/{subject}/questions?page=` → the subject's list in the owner's order `{items: [{id, number, type: "mcq", chapter, text, stem: [{url, w, h}]}]}`; `GET /api/high-chance/chapters`, `GET /api/high-chance/chapterwise/open`, `GET /api/high-chance/coverage`, `GET /api/high-chance/my-mocks`.
- Paper doors: `POST /api/high-chance/papers {exam, request_key, mode: random|pick, counts}` and `POST /api/high-chance/chapterwise/papers` → `{set_id}`; the id is derived from the student and the request key (the same request gives the same paper), then the usual `POST /api/sets/{set_id}/start` → attempt. Up to 180, 45 a subject, +4 / −1 / 0, no rank, no Dream; no daily paper limit (owner, 30 Nov).
- Stable addresses: list questions `hc-<sub>-<hex>` (never reused; taken off = `removed`, put back keeps the id); the owner page `revision` (`tejas_hc_settings.revision`) increases on every owner change (switches, list, tags sheet and its undo) — the epoch a feed can poll; a made paper keeps its questions.
- Pictures: today a signed, expiring link per question piece (`/api/media/high-chance/{hc_id}/{index}-{exp}-{sig}`, private crops). **Gap for G9:** Witcircle needs immutable hash URLs; the stored crops are files with their own ids, so a hash-named, cacheable door for the feed is to be added in Phases 83–84 (not changed now).
- Owner-only (never fed): the PDFs, "AI se padho" (`GET .../pdfs/book/{id}/ai-cost` cost first, `POST .../read-with-ai` with `cost_pages`), tags sheet and `tags/undo`, Tag Bank, gaps, "Theek karo".

## Phase 66 — Score 650 supply shape (for G9 / Witcircle; Dec 2026)
- Student doors (machine name stays `score200`; the NeetLive address is `/score-650`, `/score-200` redirects): `GET /api/score200/home` → `{series: [{series: bloodline|wingfire, name, tag, live, weightage_on, mocks, done}]}`; `GET /api/score200/{series}` → `{live, live_mocks, phases: [{label, mocks: [{mock, open, done, ...}]}]}` with the mocks the bank has (NEET: no fixed 24); `POST /api/score200/{series}/start {mock}` → the mock's paper; `POST /api/score200/{series}/weightage`.
- Papers: one Live paper per mock and release version, id `s200-<bl|wf>-<mock 2 digits>-r<version>` in `tejas_choice_papers` (`test_kind` Score kind): 180 questions in the printed order (`BL-01-001` … `BL-01-180`), 45 a subject, MCQ only, 180 minutes, +4 / −1 / 0. A new release is a new version (`r2`); the old paper and its attempts stay.
- Stable addresses: Question IDs `BL|WF-<mock>-<3-digit position>` (never reused), the release `version`, the series switch state. Keys and the nine-part worked solutions are released with the result (after submit), never before.
- Pictures: the crop job's pieces (question + 4 options + solution) are private files; students get them through the paper's own signed picture door. **Gap for G9 (same as High Chance):** immutable hash URLs for public question pictures, originals private (FIX_LIST G9-HC-PICS, Phase 93).
- Owner-only (never fed): bank files, dry run, DNA join, double cut, Crop Pass, Recipe aur Samples, "Format aur sample" (`GET /api/admin/score200/format/{format.pdf|sample_bank.pdf|dna_template.xlsx}`).

## Phase 75 — Matched cards and tags (what NeetLive will supply to Witcircle, G9 / Phases 83–84)
- **Pack** (`GET /api/admin/matched/exams`, owner): `{id: 'neet-ug', name: 'NEET UG', version: 1, subjects [P, C, B, Z], formats ['mcq'], shifts ['Single shift'], sections [PYQ, Chapter-wise, Mocks], chapters {subject: [82 chapter names]}, levels [{upto, id, name} ×4], tags 10, scores 21}`. The pack id + `version` address every card's meaning; a new pack version is a new epoch.
- **Card** (one per question, `tejas_yaad_cards`): stable id `Y` + 20 hex (a hash of subject, type, words, options, key and picture marks — the same question in several places is one card). Fields: `exam`, `subject`, `type` (always `mcq` on NEET), `text`, `options` [4], `answer` [letter], `pictures` (bool), `chapter` (the website's), `locations` [{section (Series | PYQ | High Chance | Chapter-wise | Bloodline | Wing Fire | Mocks), set_id, question_id, number, title, label, visible_from}], `sections`, `visible_from`, `gone` (never deleted; a card whose places all went keeps with none).
- **Card fields** (`card`): `path {value {chapter, topic, subtopic}, from {part: source}}`, `tags {value {F1..F10}, from}`, `scores {value {21 ids, 0–100}, from}`, `level {value easy|medium|hard|extremely_hard, from}`. `from` names the source (`owner`, `sheet:…`, `ai:…`, `site`, `formula`). Students only ever see AI-filled parts when the owner's "Card AI students" switch is On.
- **Tags** F1–F10: the pack's fields (text or choice, `required` from the pack); the same ten on JEE and NEET, so one Witcircle reader serves both.
- **Joins** ("Ek sawaal, do bhasha"): `tejas_yaad_joins {_id: from card, into: card, kind language|same, undone}` — a joined card's places live on the card it joined; undo restores both.
- Revision: a card's content change gives a new card id (the old one keeps as `gone`); field edits keep the id and are audited (`owner_history`, last 20).

## Matched student doc (Phase 81)
- `GET /api/matched/{id}` items: `n`, `subject` (Physics / Chemistry / Botany / Zoology on NEET), `jee` (machine field name: the real NEET paper's question), and `ours[]` (our Series question with `correct` only when its day's result is out). While Students tak is Off: 404.

## Phase 83 — the Witcircle feed v1 (NeetLive → Witcircle)
- NeetLive builds no app of its own. Witcircle, one app for JEE + NEET, pulls NEET from `GET /api/feed/v1/{feed}`: signed server to server (HMAC-SHA256, new `WITCIRCLE_FEED_KEY`), cursor delta with tombstones, ETag pages, pictures by content hash. The contract is `WITCIRCLE_FEED_V1.md`; the shapes are mapped to the JeeLive app doors in `WITCIRCLE_FEED_INVENTORY.md`.
- 14 named feeds: catalogue, papers, series, score650, high-chance, chapter-wise, choice, misfire, keys, results, rank, matched, matched-cards, pictures.
- Keys and solutions go out only after release (series day result release). Otherwise they travel inside a submitted attempt's result. Content never carries `answer`, `solution` or `correct`.
- Students are pseudonyms `p_<32 hex>`, never a phone, PIN, name or session.
- Off by default (owner switch) and off without the key: 503 `{off: true}`.

## Phase 84 — Witcircle inbound v1 (Witcircle → NeetLive)
- Rank (NEET rank & college predictor, Dream 0–720, Mission counts) and Rapid Fire are hosted by Witcircle and shown on the website through signed relays to `WITCIRCLE_SERVER_URL` (same HMAC and key as feed v1; the student is only `p_…`).
- 3 s timeout, breaker 5 in 60 s → 30 s, calm 503 "Abhi jud nahi paaya…", never a sign-out. Replies are sanitised (no phone, no other student's name, no non-NEET row).
- The proposal is in `WITCIRCLE_INBOUND_V1.md`; the handover is `WITCIRCLE_HANDOVER.md`.
- The JeeLive app-server connector is blank on NeetLive.


## Phase 99 (13 Dec 2026)
The app door parity table and the optional opt-ins (X-NL-Pack, X-NL-Batch, view=summary + X-NL-Result) are in `WITCIRCLE_APP_PARITY.md`. An app that sends none of the headers gets exactly today's answers. Feed v1 is frozen and additive-only (`WITCIRCLE_FEED_V1.md`). The connect-day steps are in `WITCIRCLE_CONNECT_DAY.md`.

## Phase 100 (13 Dec 2026)
No app contract change. With `MEDIA_CDN_URL` set, `pack.cdn` and picture-part links point at the CDN host (Phase 93 contract, unchanged). The app should try them first and fall back to `pack.url` on the API host, as the web player does. New owner-only door: `GET /api/admin/infra` (NeetLive `infra_card`; students 403, JeeLive 404); the app never calls it.

## Phase 101 (13 Dec 2026)
No contract change. On NeetLive a GET read may now wait up to 1 s for a free slot before the calm `503 capacity_busy` (+ `Retry-After`) that apps already handle. The bodies of 200 answers are unchanged.
