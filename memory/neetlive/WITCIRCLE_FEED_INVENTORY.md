# Witcircle feed inventory: what the JeeLive app consumes today (Phase 83, pocket A)

Sources:
- `docs/APP_INTEGRATION.md`, §§ 4–16
- `docs/app_reply_*` (v3–v8, rf_v1 / rf_v2, no_ai) and `docs/app_packet`
- the app-facing relays in `tejas/app_connect.py` (Rank, Mission, Dream: relays to the app server under `X-JL-Relay`), `tejas/app_first.py` (glimpses) and `tejas/rapid_fire_link.py`

The JeeLive app reads JeeLive **as a signed-in student, one learner at a time**. Witcircle needs NEET content **server to server, for everyone**. So the feed is a new, pull-based contract, but each record copies the field names of the student door it mirrors. The "Feed v1" column names the NEET feed (`WITCIRCLE_FEED_V1.md`) that carries the same shape.

| JeeLive app door (today) | Shape used by the app | Feed v1 (NEET) |
|---|---|---|
| `GET /catalog/exams`, `GET /catalog/exams/{slug}` | exam `{slug, key, name, short, subjects, color, builtin, shown, order}`; `sections[] {id, exam_slug, slug, name, description, layout, kind, builtin, hidden, order, defaults, series_id, attempt, live_count, series_path}` | `catalogue`: `exam:neet-ug` + `section:<id>` (same fields; `live_count` = Live papers in the feed) |
| `GET /exam-navigation/{slug}/catalogue?section=` | section items (papers, owner order) | `papers` (`section_id`, `test_kind`) |
| `GET /sets/{id}`, `GET /my/sets/{id}` | public summary `{id, title, exam, rules, count, …}`, no keys | `papers`: `{title, exam, exam_slug, section_id, test_kind, series_id, series_date, pyq_year, version, revision, rules, count, questions[]}` |
| Attempt payload questions (`/attempts/{id}`) | `{id, number, subject, section, type, text, options{A..D}, chapter, topic, bonus}`, no `answer` / `solution` | `papers.questions[]` (same fields) + `pictures[]` (hash URLs) |
| `GET /attempts/{id}/assets/links`, `/api/media/pack/...` (CDN parts) | signed, expiring links per attempt | `pictures` + `/api/media/feed/v1/{sha256}.png` (immutable, closes G9-HC-PICS for the feed) |
| `GET /pyq/jee-main` (date-wise PYQ) | items with `years`, per-user attempt | `papers` with `test_kind: pyq`, `pyq_year` (no per-user fields) |
| `GET /series/all-india-…`, `GET /series`, `GET /series/{id}/schedule` | `{id, title, exam, first_date, last_date, total, open_time, last_start, close_time, slots[{day, date, opens_at, last_start_at, closes_at, archive_at, set_id, title, ready}]}` | `series` (same; moment fields `server_now / today / state / can_start` left out, Witcircle computes them from the times) |
| `GET /attempts/{id}/results` | `{summary {score, maximum, correct, incorrect, skipped, subjects…}, score_version, grade_versions[]}` latest key default, "Original" one tap away (Phase 46) | `results`: `{student, set_id, mode, submitted_at, summary, original_summary, score_versions[{id:'original'}, …], default_version, answers}` |
| `GET /attempts/{id}/analysis` (Analysis 2.0) | 8 sections, built from the attempt | `results` carries the inputs (summary per subject, answers); the analysis rules stay `docs/app_packet/analysis_rulebook.json` |
| `GET /attempts/{id}/series-rank`, Rank relay `/rank/{path}` | rank from the app server | `rank` (the attempt data Rank needs: `student, set_id, series_id, series_date, mode, score, maximum, started_at, submitted_at, seconds`) |
| `GET /score200/home`, `/score200/{series}` | `{series[{series, name, live, mocks…}]}` | `score650`: one record per Live mock paper `{title, series, mock, kind, version, rules, count, questions[]}` |
| `GET /high-chance/bank`, `/subjects/{s}/questions` | `{items[{id, number, type, chapter, text, stem[]}]}` | `high-chance`: one record per list question `hc-<sub>-<hex>` (open subjects only) |
| `GET /high-chance/chapters`, `/chapterwise/open` | `{open}`, syllabus | `chapter-wise`: `{open, syllabus?}` |
| `GET /choice/bank`, `POST /choice/papers` | ways open, minutes per question | `choice`: `{pick, random, misfire, shuffle, minutes…}` (papers are still made on NeetLive) |
| `GET /my/misfire/summary`, `/misfire/mock-home` | per student | `misfire`: the rules; per student it is derived from `results` (wrong / skipped answers) |
| `GET /matched`, `GET /matched/{id}` | published Matched papers (Phase 81) | `matched`: `paper:<id>` (same doc) and `mock:<n>` |
| Matched cards (owner side, Phase 75 notes) | card + `fields {chapter, topic, subtopic, tags, level}` | `matched-cards`: one record per card on a fed paper |
| Answer keys and solutions | after submit, per attempt; series right after submit; corrections → new grade versions | `keys` (global only for a released series day), plus per-attempt `results` |
| `/mission/me`, `/dream…`, `/j/{code}`, Rapid Fire sign-in | app server relays (JeeLive) | not in the feed. Witcircle hosts Rank / Rapid Fire (Phase 84) |
| Auth (`/auth/phone`, PIN, sessions) | student credentials | never in the feed (pseudonyms only) |

Not copied: per-learner fields (`attempt`, `attempt_count`, `latest_result_id`) and every auth / session door.
