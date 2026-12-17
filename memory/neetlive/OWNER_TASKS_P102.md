# Phase 102 A: inventory (reuse, not duplicate), before numbers, and the owner task list → handbook

## What already existed (reused)
| Area | Existing piece | How Phase 102 uses it |
|---|---|---|
| Upload | Master › NEET UG › mock type › **Upload PDF** (book import: read → Fix list → ready → Live; `book_worker`, `book_publish.publish_ready`) | Handbook 01. The content gate sits in `publish_ready`, before the set is saved; a failing paper is held by the worker's own `hold()` with the Hinglish reason |
| Question rules | `content.question_issues` and `publish_validated` (complete content, verified key, matched solution, rights, profile, picture refs) | Unchanged and still first. The gate adds only the NEET-pattern checks they did not have (180, 45 × 4, exactly A–D, duplicates, per-question marking + total 720, picture proof for non-book papers) |
| Grading rules | `structure.EXAM_RULES['NEET UG']` (180, +4, −1) and `scoring.score` (q.scoring or the paper's rules) | The checker reads the same constants and applies them per question the same way (no second rule set) |
| Pictures | `picture_proof.prove` (the proof Live / Off→Live waits for) | The "pictures" check of a built paper |
| Exam pack | `tests/exam_pack_check.py` (pack + owner-only readers) | Unchanged; part of regression (JeeLive 27/27) |
| Final check | Super Admin › Final check (deploy steps) | Linked from Handbook 07; not duplicated |
| Matched / Score 650 / High Chance | Their own pages and checks | Linked from Handbook 04; not re-checked |
| Regrade | Key-correction picker (`/api/admin/key-corrections/{set}`), versioned regrade, the student note | Handbook 02; proven in the dry run (0 differences) |
| Bulk Live | Master `change_status` (clash, day, picture rules) | Bulk publish passes only passing papers to it |
| Student Choice pool | `choice._load_pool`, `settings_of`, `split_of` | The chapter pool checker reads the live pool and the limits in use |
| Switches, TEST cleanup | `SWITCH_LIST_P103.md`, `scripts/neetlive/test_cleanup103.py` (Phase 103e L / T) | Referenced (rows L and T done in 103e) |
| Owner student directory | Super Admin › Students (full phone, existing) | Search opens it with `?q=<last 4>`; the search itself shows only masked phones |

## Before numbers (measured, 14 Dec 2026)
- **Q-80** (`tests/content_before102.py` on the before tree): of 8 seeded broken papers, **6 published**. Only "key missing" and "empty text" were blocked, by the existing rules. After Phase 102: **0 of 8** publish.
- **Handbook:** none existed (Q-82 coverage 0 %). Owner search: none. "Ab kya karna hai": none. Chapter pool view: none.

## Owner task list → handbook section (Q-82: 100 % covered)
| # | Task | Section |
|---|---|---|
| 1 | Upload a Mock / PYQ / Chapter book PDF | 01_upload |
| 2 | Fix held questions | 01_upload |
| 3 | Run the content check, read a failing line | 01_upload |
| 4 | Bulk publish with preview | 01_upload |
| 5 | Make the answer key complete | 02_keys_regrade |
| 6 | Correct a key after the exam (bonus / new option) and regrade | 02_keys_regrade |
| 7 | Set series dates, give a paper its day | 03_series_live_day |
| 8 | Release time and late release | 03_series_live_day |
| 9 | Run a live day (control room, runbook) | 03_series_live_day |
| 10 | Score 650 / High Chance / Matched / Misfire | 04_score650_hc_matched |
| 11 | Student Choice settings + chapter pool | 04_score650_hc_matched |
| 12 | Guides, PYQ pages, Google switches | 05_guides_pyq_google |
| 13 | Witcircle connect day, relays, pings | 06_connect_day |
| 14 | Wit Card connect day (own key, pull-only) | 06_connect_day |
| 15 | Key rotation (`..._NEXT`, retire) | 06_connect_day |
| 16 | Daily: "Ab kya karna hai", search, Final check, TEST cleanup, switch list | 07_daily_check |
