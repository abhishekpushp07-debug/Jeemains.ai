# Contract `jeelive.ceo.execution.v1`: routes and rules

## 1. Calling the feed
- Base: `https://jeelive.ai/api/ceo/v1`. Header on every call: `X-CEO-Key: <CEO_DASHBOARD_KEY>` (24+ characters). From the dashboard's
  server only, never from a browser. Answers carry `Cache-Control: private, no-store` and `Referrer-Policy: no-referrer`.
- Every JSON answer is the site's usual wrapper `{"data": ..., "error": null, "meta": {...}}`. Inside `data` the feed's own envelope:

```json
{"contract_version": "jeelive.ceo.execution.v1", "source": "jeelive_website", "generated_at_utc": "2026-12-09T22:08:07Z",
 "data_as_of_utc": "2026-12-09T22:08:07Z", "coverage_start": "2026-12-09", "evidence_state": "live", "data": { ... }}
```
- `evidence_state`: `live` (complete now), `partial` (some of it is still being worked out, for example grading catching up),
  `stale` (not used by the website today), `unavailable` (nothing to show yet, for example a future day).
- Errors (`data` is null, `error.message` says why): 401 wrong or missing key · 429 more than 20 wrong keys from one address in 10 minutes
  (the right key always works), or too many reports at once ·
  503 the feed is switched off in Super Admin, or the key is not set · 404 not in the feed · 405 wrong method ·
  409 the report is not released yet · 422 bad input.
- Times: `*_utc` are UTC (`Z`), `*_ist` are India time (`+05:30`). Every date filter is an India-time day, midnight to midnight.
- Lists: 100 rows a page (`page_size`), `total`, `page`, `pages`.

## 2. Routes
| Dashboard name | Method and path | What it gives |
|---|---|---|
| health | `GET /feed/health` | Switch, every part's state and coverage start |
| practice | `GET /practice` | The shared examples worked out by the website's code |
| aits/runs | `GET /aits/runs` | Every day of the series: paper, version, India and UTC times, state |
| aits day summary | `GET /aits/runs/{date}/summary` | Started, submitted, in progress, grading, ranked, rank state |
| participants | `GET /aits/runs/{date}/participants?page=&sort=rank\|newest\|name&status=all\|in_progress\|submitted\|graded\|grading_failed` | The day's full learner list, no cap |
| participants search | `POST /aits/runs/{date}/participants/search` body `{"q": "...", "page": 1}` | Name, phone (7+ digits) or rank (`3`, `#3`, `rank 3`) |
| attempts detail | `GET /attempts/{id}?part=summary\|chapters\|review\|analysis&version=original` | One attempt, loaded in parts |
| report-state | `GET /attempts/{id}/report-state?version=original` | The Analysis PDF's state, sha-256, size, history |
| report prepare | `POST /attempts/{id}/report-prepare?version=original` (no body) | Ask for the PDF to be made (small queue) |
| report-content | `GET /attempts/{id}/report-content?version=original` | The PDF bytes (`application/pdf`) |
| registrations | `GET /registrations?page=&sort=new\|old&from=&to=` | Every account, newest first |
| registrations search | `POST /registrations/search` body `{"q": "...", "page": 1}` | Name or phone |
| registrations daily | `GET /registrations/daily?from=&to=` | Signups per India day, web / android / unknown |
| mocks/kinds | `GET /mocks/kinds` | The paper kinds and their labels |
| mocks/recent | `GET /mocks/recent?kinds=all\|mock,pyq,...&limit=1000..10000&page=&as_of=&from=&to=` | Finished papers: total + newest list |

Searches go in the body so a phone or a name never sits in a web address or a log. A GET to a search path answers 405.

## 3. Who counts
- Only real students. Left out everywhere: staff accounts, the owner's test accounts, names starting `TEST_`, the numbers in
  `CEO_EXCLUDE_PHONES` (the same list as the old CEO routes), owner previews, "Aage ke AITS" TEST copies and Run Your Institute (coaching) tests.
- AITS day lists hold only the live day's paper: practice after the day and retakes are not in them (they are finished papers, see 7).
- `absent` is always `null`: the series has no list of who was expected, so no one is counted absent.
- Names: the student's own name, or `"Name not provided"` (`name_provided: false`). Phone: the student's own registered number in full.

## 4. An attempt row (AITS lists, finished papers, attempt summary)
`attempt_id`, `student {id, name, name_provided, phone}`, `status` (`in_progress`, `submitted` = waiting for its grade, `graded`,
`grading_failed`), `paper {set_id, title, exam, kind, kind_label, series_date, live_day}`, `started_at_utc`, `submitted_at_utc`,
`start_source` and `submit_source` (`web`, `android`, `unknown`), `score`, `maximum`, `attempted`, `correct`, `wrong`, `left`,
`subjects [{name, score, attempted, correct, wrong, left}]`, `rank`, `report_state`.

- Numbers come from the official grading record (the frozen ledger), never from display text. Shown only once graded (`null` before).
- `wrong` = attempted minus correct. `left` = the questions not answered.
- Worked example (practice): 75 questions at +4 / -1 / 0, 50 attempted, 36 right, 14 wrong, 25 left: 36 × 4 - 14 = **130** of 300.

## 5. Ranks
- The day's All India rank is exactly the rank the student sees: graded live attempts of that paper, the owner's test accounts left out,
  rank = 1 + how many scored more. Equal scores share a rank and the next is skipped: 130, 130, 125 → 1, 1, 3. A search for rank 2 finds no one.
- Because the rank is the student's own, it counts everyone the student's rank counts (an owner's early attempt or a `TEST_` name too),
  while the learner list leaves those people out. `ranked` in the day summary is that same count, so it can be larger than the listed
  learners, and a list can start at rank 2 when the rank-1 attempt belongs to someone the list leaves out.
- `rank.state`: `provisional` until the day is settled, then `final` once the day has closed and no live attempt is still open,
  waiting for its grade or failed grading (a failed one can still be graded again and move ranks). The day summary's `rank_note`
  says what it is waiting for. `not_ranked` for an attempt not yet graded. Other papers: `no_rank` with a `reason`.
- An overall series standing is not in Phase 1.

## 6. The student's exact Analysis PDF
- It is made through the student's own path: the same analysis, the same notes (the student's "3 seekh", as the student sees them), the
  same kept file. The dashboard gets the bytes the student gets at that moment. The tests check this byte for byte.
- `report_state`: `not_released` (the paper or its live window is still open), `being_prepared` (grading, or a prepare is running),
  `not_prepared` (graded, no file yet: ask with report-prepare), `ready`, `failed` (try report-prepare again), `not_available`
  (the paper was removed, or that grading version does not exist).
- `report-content` answers the PDF with headers `X-Report-SHA256`, `X-Report-Version`, `X-Contract-Version` and the student's own file
  name in `Content-Disposition`. It is made on the spot if no file is kept (at most two at once, so live exams come first). At most 20
  reports wait or get made for the dashboard at a time, and report-prepare queues at most 20: beyond that, 429 (try again in a minute).
- Versions: `original` or a re-grade id listed in `grading_versions` (attempt summary). A change of grade or notes makes a new file;
  `history` in report-state keeps every file's fingerprint (`current: true` for the one handed out last, older ones `current: false`), with how
  often it went to the student and to the dashboard. The bytes of an old file are not kept.
- The kept file lives as long as the student's analysis copy (14 days after it was last made); after that it is made again from the same
  grading record, with the same look and file name (its fingerprint may differ). The Solutions PDF is a different report and never
  passed off as this one.

## 7. Finished papers (`/mocks/recent`)
- `total`: every finished paper of the chosen kinds (all time, or `from`/`to`). Kinds: `aits`, `mock`, `misfire`, `choice`,
  `high_chance`, `pyq`, `chapter`, `matched`, `shift`, `other`, or `all`. AITS includes live, practice and retakes.
- The list: the newest `limit` (1,000 by default, up to 10,000) of the chosen kinds, 100 a page. **The kind filter applies before the
  newest-N limit.** Rows are papers, not people: a student with three papers is three rows.
- Steady paging: page 1 returns `as_of`; send it back on every later page. Papers sealed after it never shift a page. Equal finish
  times are ordered by attempt id (descending), so no row repeats or goes missing (1,001 papers → the newest 1,000, the oldest left out).

## 8. Registrations
- One account is one signup, whatever later logs in. Row: `id`, `name`, `name_provided`, `phone`, `joined_at_utc`, `joined_at_ist`,
  `signup_source`, `signup_device` (for web: android, ios or desktop browser), `account_state` (`active`, `blocked`, `deleting`,
  `deleted`: phone null, name "Account deleted"),
  `contacts_shared {total, items}` (the newest 20 numbers the student chose to share, none once the student asks to delete the account;
  `GET /students/{id}` lists all).
- Registration search: a phone (7 or more digits) or a name part; blank answers 422. (Rank search, `3`, `#3`, `rank 3`, is for AITS learners.)
- `signup_source`: `web` (a browser on the website), `android` (the app's server with its secret, or the phone's own Android/Expo HTTP
  client; a wrong app secret is never android), `unknown` (anything else, and older accounts). Never guessed.

## 9. Sources and coverage
| Part | Coverage start |
|---|---|
| AITS | 2026-12-09 (Day 1) |
| Registrations | the first account |
| Signup source | web since the first recorded browser signup; android from the next publish |
| Start / submit source | from the next publish (`/feed/health` shows the exact moment) |

## 10. Two additions to the shared contract
1. The paper-kind filter applies before the newest-N limit.
2. The limit can be 1,000 to 10,000, read 100 rows a page.
Also: the dashboard's own request was to keep `X-CEO-Key`, so there is no second key and no short-lived per-action permission; instead
the key works only server to server, the feed can be switched off at once, and every call is logged.

## 11. Rollout and rollback
1. The owner publishes the website (`deploy`), outside a live AITS window.
2. The dashboard calls `/feed/health` (200) and `/practice` (`all_match: true`).
3. The dashboard compares its screens with the website for one day: started, submitted, ranked, a few ranks, a few PDFs (same sha-256 as
   `report-state`), the registrations total and the finished-papers total.
4. Only then does the dashboard turn the new screens on.
- Rollback: Super Admin › Dashboard access › Switch off (the feed answers 503 at once; the old CEO routes and all student features stay as
  they are). Changing `CEO_DASHBOARD_KEY` in Secrets also stops the old key.
