# Witcircle / app parity (Phase 99 B · C, 13 Dec 2026)

This table lists every door the JeeLive mobile app uses and what NeetLive does for it. Opt-ins are optional: an old app client that sends none of the new headers keeps getting exactly the answers it gets today. Proof is by the suites named in the last column; all of them are in REGRESSION_SET or the p62 guards.

## 1. App server doors (JeeLive `app_connect.py`, the app team's hand-off pack)
| JeeLive door | What it is | NeetLive | Proof |
|---|---|---|---|
| `GET /api/rank/{meta…}` | rank tool lists | **Replaced**: `GET /api/witcircle/rank/meta` (signed relay to Witcircle, owner switch, calm 503) | witcircle_inbound_iso84, witcircle_ready_iso99 L / M |
| `POST /api/rank/{predict…}` | rank band + colleges | **Replaced**: `POST /api/witcircle/rank/predict` {score, category, state} | iso84, iso99 L / M |
| `GET /api/mission/me` | Mission counts | **Replaced**: `GET /api/witcircle/mission` | iso84 |
| `GET /api/dream` | Dream meter + list | **Replaced**: `GET /api/witcircle/dream` (website mocks go to Witcircle in the feed's `results`) | iso84 |
| `PUT /api/dream/dreams`, `POST /api/dream/mocks`, `POST /api/dream/cheered` | Dream writes | **Not on NeetLive**: Witcircle owns the Dream list; NeetLive only supplies results (feed) | — (parked with G9) |
| `GET /j/{code}` | Mission join link | **Not on NeetLive**: Witcircle's Rapid Fire / Mission links come from `GET /api/witcircle/rapid-fire` | iso84 |
| app server env (`APP_API`, app key) | — | **Not used**: NeetLive never calls the JeeLive app server | grep: no APP_API use under NeetLive |

## 2. App-first glimpse doors (`app_first.py`, signed-out, names / dates / counts only)
| Door | NeetLive |
|---|---|
| `GET /api/app-first`, `PUT /api/admin/app-first` | **Same** (owner switch, Off) |
| `GET /api/glimpse/pyq/jee-main` | **Not offered** (JEE-only; the NEET catalogue door below covers PYQ) |
| `GET /api/glimpse/score200/home`, `/glimpse/attempt-papers/{slug}`, `/glimpse/choice/home`, `/glimpse/catalog/exams`, `/glimpse/catalog/exams/{slug}` | **Same** doors and shapes, NEET content | app_first314 |

## 3. Student doors the app uses (the same `/api` as the website)
| Doors | NeetLive | Proof |
|---|---|---|
| sign-in / sign-up / PIN / session (`/api/auth/phone*`, `/api/auth/me`, sign-out, delete `/api/me/account/delete`) | **Same** words and rules (Phase 97: soft address wait, sign-up cap 600 per address per 15 min) | auth_iso97, g5_accounts_iso43 |
| catalogue, sets, preflight, start, resume (`/api/sets/*`, `/api/my/*`, `/api/attempts/{id}`) | **Same**; NEET profile (180 Q, 4 subjects, +4 / −1) | e1_tests, structure suites |
| answers (`PUT /api/attempts/{id}/answers/{qid}`), submit, status | **Same** | e1_tests, answer_batch_iso94 |
| results, analysis, leaderboard, report PDF, share | **Same** (Phase 96 board snapshots are byte-identical) | board_live_iso96, grade_sweep_iso95 |
| live-day status `GET /api/live/status` | **New, optional** (Phase 98): banner + switches + deadline_v | live_day_iso98 |

## 4. Optional opt-ins (an app that sends nothing gets today's answers)
| Opt-in | How the app asks | What changes | Off / old client |
|---|---|---|---|
| Phase 93 paper pack | header `X-NL-Pack: 1` on start / attempt read | the questions come by reference `{pack: {id, url, count}}`; one immutable, cacheable `GET` of the pack | the full questions inline, as today |
| Phase 94 batch save | header `X-NL-Batch: 1` + `POST /api/attempts/{id}/answers/batch` {batch_id, answers[≤…]} | many answers in one call, idempotent by batch_id | `PUT …/answers/{qid}` one by one, as today (a batch without the header → 404 / not offered) |
| Phase 95 summary first | `GET /api/attempts/{id}/results?view=summary` + header `X-NL-Result: 1` | the score and subjects first; the full result is the same URL without `view` | the full result, as today |

The site switches (`split_pack`, `batch_save`, `result_split`) are On for NeetLive. The client header is what opts a single client in. Tested: answer_batch_iso94, student_pack_iso93, grade_sweep_iso95.
