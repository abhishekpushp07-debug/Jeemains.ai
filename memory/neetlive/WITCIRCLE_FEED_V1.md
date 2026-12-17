# Witcircle feed v1: the contract (NeetLive → Witcircle, exam `neet-ug`)

Phase 83 (REQ-410–428). The code is in `backend/tejas/feed_core.py`, `feed_build.py` and `feed_api.py`. Proof: `tests/witcircle_feed_iso83.py` with the stand-in Witcircle server `tests/witcircle_standin.py`. Source shapes: `WITCIRCLE_FEED_INVENTORY.md`.

## Doors
- `GET /api/feed/v1` returns the index: `{version: "v1", exam: "neet-ug", feeds: [...], limit: 500, pictures: "/api/media/feed/v1/{sha256}.png"}`.
- `GET /api/feed/v1/{feed}?cursor=<string, "0" = from the start>&limit=<1..500>` returns `{version, exam, feed, cursor_in, cursor, more, count, items[]}`.
  - Every item carries `id`. A removed or hidden record arrives once as the tombstone `{id, gone: true}`.
  - Keep `cursor` and pull again with it until `more` is false. The next pull brings only what changed after that cursor.
  - **ETag:** each page carries an `ETag`. Asking the same page again with `If-None-Match` returns 304 when nothing changed.
- `GET /api/media/feed/v1/{sha256}.png` returns a picture by its content hash.
  - Headers: `Cache-Control: public, max-age=31536000, immutable`, `ETag`, CORS `*`.
  - It is unsigned, so a CDN can cache it. It answers only for pictures the feed has handed out, and only while the feed is On.
  - A changed picture gets a new hash; the old URL keeps serving the old bytes. Original uploads are never addressed.

## Switches and errors
- **503 `{off: true}`** (Retry-After 3600), with no data, while `WITCIRCLE_FEED_KEY` is unset **or** the owner's Super Admin "Witcircle feed" switch is Off. Off is the default.
- **401 `{error: "unauthorized"}`**, with no data, for any request that is unsigned, has a wrong signature, is older or newer than 5 minutes, reuses a nonce, or is signed for another path or query. A browser session (student or owner cookie) is never enough.
- 404 for an unknown feed name. 503 `{error: "feed_unavailable"}` (Retry-After 30) when building fails. The failure is logged, and website students are not affected.

## Signature (server to server, HMAC-SHA256)
Headers:
- `X-Feed-Timestamp`: epoch seconds, within ±300 s.
- `X-Feed-Nonce`: 16–64 characters `[A-Za-z0-9_-]`, used once.
- `X-Feed-Signature`: hex `HMAC_SHA256(key, "{ts}\n{nonce}\nGET\n{path}\n{query}")`.
  - `path` is for example `/api/feed/v1/papers`.
  - `query` is the url-encoded query with its pairs sorted, for example `cursor=0&limit=500`.

The key is the NEW shared `WITCIRCLE_FEED_KEY`, entered by the owner in the secret screen. It is never a JeeLive key. Tests use a TEST key that lives only inside the test process. Nonces are kept for 10 minutes.

## Cursor rule
- One change ledger, `tejas_feed_items`: one row per (feed, id) with a content hash and a global sequence number.
- A pull rebuilds the ledger from the source at most every 30 s, with one server at a time.
- A new or changed record gets the next sequence number. A record that left (hidden, Library, Draft again, deleted, or its subject closed) gets a tombstone sequence number.
- `cursor` is the last sequence number you received.

## Release rules
- **Only Live / released content** is fed:
  - published, Live (not `owner_unlive`, not archived), audience `all`, inside its `start_at` / `end_at`, not TEST-titled, not a TEST fixture;
  - series papers only after their day has opened;
  - High Chance only for open subjects, never a removed question;
  - Score 650 only open mocks;
  - Matched only while Students tak is On.
- **Never fed:** Draft, Library, restricted audience, TEST, owner-only (PDFs, sheets, cost, AI reads).
- **Keys and solutions:**
  - The `keys` feed carries a paper's key and solutions **only after release**: a series paper after its day's result release (`result_release_at`, else the day's `closes_at`).
  - Every other paper's key reaches Witcircle only inside a submitted attempt's `results` record, the same as the website, which shows it to that student after submit.
  - Content feeds never carry `answer`, `solution` or a `correct` flag. `rules.correct` / `defaults.correct` are the +4 marking.
- **Key corrections:**
  - A released paper's corrected key returns in `keys` as `key_version` n+1, with `versions[]` listing the old ones.
  - Every regraded attempt returns in `results` with the new `summary`, `default_version` set to the latest, and `score_versions` starting with `{id: "original"}`. `original_summary` stays.
- **Live exams:** answers wait until every student's time is up (`answers_sealed`), the same as the website.
- **Series days:** a series day's `results` and `rank` rows wait for that day's result release, because the website holds the day's rank until then.
- **Never fed:** test accounts' attempts (Super Admin › Students "test account"), staff logins' attempts, and TEST-imported High Chance lists.
- **Pictures are permanent:** a handed-out picture stays reachable by its hash even after its paper leaves (immutable, so a CDN can keep it). While the feed is Off it answers 503.

## Personal data
- A student is only `student: "p_<32 hex>"`, an HMAC of the user id with the shared key. It is stable across pulls; rotating the key changes it.
- Never a phone, PIN, name, email, user id or session.

## The named feeds (records)
1. **`catalogue`**
   - `exam:neet-ug`: `{slug, key, name, short, subjects, color, builtin, shown, order}`.
   - `section:<id>`: section fields plus `live_count`.
2. **`papers`** (`<set id>`): `{kind: paper|series_paper, title, exam: "NEET UG", exam_slug, section_id, test_kind (mock|pyq|chapter…|series), series_id, series_date, pyq_year, version, revision, rules {minutes 180, correct 4, wrong -1, skipped 0, …}, count, questions[]}`.
   - Each question is `{id, number, subject (Physics|Chemistry|Botany|Zoology), section, type: "mcq", text, options {A,B,C,D}, chapter, topic, bonus, pictures[]}`.
   - NEET is 180 = 45 × 4 subjects, MCQ A–D, +4 / −1, 720.
3. **`series`** (`<series id>`): `{id, title, exam {slug, name, color}, first_date, last_date, total, timezone, open_time, last_start, close_time, slots[{day, date, opens_at, last_start_at, closes_at, archive_at, set_id|null, title, ready}], builtin, shown, pattern, placeholder_dates}`.
   - `set_id` stays null until that day's paper is in `papers`.
4. **`score650`** (`s200-bl|wf-<mock>-r<version>`): `{title, series: bloodline|wingfire, mock, kind, version, rules, count, questions[]}`. The machine name stays `score200`.
5. **`high-chance`** (`hc-<sub>-<hex>`): `{subject, number, order, id, type, text, options, chapter, pictures[]}`.
6. **`chapter-wise`** (`chapter-wise`): `{open, syllabus? {version, chapters}}`. The syllabus is sent only while open; on the preview it is Off (Phase 74).
7. **`choice`** (`choice`): the Student Choice building blocks `{pick, random, misfire, shuffle, minutes…}`.
8. **`misfire`** (`rules`): `{on, daily_limit, minutes_per_question, derive_from}`. A student's Misfire questions are their wrong or skipped answers in `results`.
9. **`keys`** (`<set id>`): `{set_id, key_version, versions[], questions[{id, answer, disposition, solution, solution_pictures[]}]}`, released papers only.
10. **`results`** (`<attempt id>`): `{student, set_id, mode, submitted_at, summary, original_summary, score_versions[], default_version, answers {question id: letter|null}}`.
11. **`rank`** (`<attempt id>`): `{student, set_id, series_id, series_date, mode, score, maximum, started_at, submitted_at, seconds}`. This is the attempt data Rank needs.
12. **`matched`**: `paper:<id>` is the published Matched doc (same as `GET /api/matched/{id}`); `mock:<n>` is the mock row.
13. **`matched-cards`** (`Y…`): `{exam, subject, type: mcq, text, options, chapter, pictures, locations[{section, set_id, question_id, number, label}], fields {chapter, topic, subtopic, tags, level}}`.
    - Only cards placed on a fed paper are sent. AI-filled fields are null while "Card AI students" is Off. No card answer is sent.
14. **`pictures`** (`<sha256>`): `{url}`. Every picture any record names, so Witcircle can pre-fetch or warm a CDN.

## Owner card and log
- Super Admin › Witcircle feed (`GET / PUT /api/admin/witcircle-feed`; owner only, students 403):
  - the switch (Off by default; every press audited);
  - "Key: set / not set" (never the value);
  - the last pull, the errors of the last 24 hours, and the last 20 log lines.
- Refusals (off / 401) are only **counted per day and reason** (`refused_today` on the card), so an anonymous probe cannot flood the log. Without the key the switch cannot be turned On (409).
- The log `tejas_feed_log` (kept 30 days) has one line per **signed** request: `at, door, cursor, count, outcome (ok | 304 | off | 401:<reason> | 404 | error), ms`. It never holds the key, a signature or a nonce.

## Speed
- A 500-record page is served from the ledger. Its bytes are made once per content (keyed by the ETag).
- **Q-4:** p95 4–10 ms in the suite, against a must of 800.
- **Q-5:** student saves while pulls run nonstop are within +5% (suite: the server's own work per pull, interleaved, 240 samples each).

## Not in v1 (Phases 84 / 86)
- Rank and Rapid Fire coming back from Witcircle.
- The real Witcircle address, the shared key and their contract (see PENDING_OWNER).


## Frozen (Phase 99 D, 13 Dec 2026): the additive-only rule
v1 is frozen. Inside v1 only additions are allowed: a new optional field, a new feed in the index, a new optional request header, or a new error code that clients may treat as "retry later". Forbidden inside v1: renaming, removing or retyping a field, changing what a cursor means, changing the signing text, and changing an id. Any of those needs `/api/feed/v1` to keep working while `/api/feed/v2` is added.
Additions so far:
- Phase 99: the `students` feed (pseudonym tombstones), 429 + Retry-After, the `X-Feed-Sandbox: 1` header (sandbox only), absolute CDN picture URLs when `MEDIA_CDN_URL` is set, and the second accepted key (`WITCIRCLE_FEED_KEY_NEXT`).

## Phase 105 (14 Dec 2026, additive): a second reader, Wit Card
Wit Card reads this same contract (same doors, feeds, records, cursors, pseudonyms and sandbox file). It has its own key names (`WITCARD_FEED_KEY` / `WITCARD_FEED_KEY_NEXT` / `WITCARD_SANDBOX_KEY`), its own owner switch (`witcard_feed`, Off by default), and its own rate counters and log. It is pull-only, and the relays and pings stay Witcircle-only. Nothing for Witcircle changed: the byte-diff shows 0 differences. Handover: `WITCARD_HANDOVER.md`.
