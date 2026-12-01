# Score 200 (Tejas 200) · Bloodline "Push to 160" + Wing Fire "Fly to 200" · website ↔ app connection
Written 2026-12-01, v2 the same day (after the app's `memory/WEBSITE_SCORE200_NOTE.md` v2). Preview only, NOT deployed. Answers Prompt_Connection.pdf (responsibility map, evidence, owner decisions).

## 1. Responsibility map (the server owns all truth; the app and the website are two views of it)
| Truth | Owner (actual component) | What the clients do |
|---|---|---|
| Bank release (which IDs, version, source pair, figures) | `tejas/t200_store.py` (upload, dry run, "Lagao" = apply, crop job) + `t200_read.py` (PDF) + `t200_meta.py` (Wing Fire text / Bloodline Excel) + `t200_check.py` (reconcile, release checks) + `t200_machine.py` (the main upload machine's own cutting engine, PDF Engine 2.0, cuts every question a second time; where the two cuts differ the item is Held) | Nothing. Only Super Admin › Score 200 changes a bank. |
| Eligibility (matched / held / unresolved) | `t200_check.py` + hold/release in `t200_admin.py` | Never filter or substitute on the client. |
| Original mock paper (75 printed IDs, printed order) | `t200_papers.py` → frozen paper in `tejas_choice_papers` (existing `choice.py` machinery), id `s200-bl-01-r1` style (series, mock, bank version) | Open by paper id. |
| Generated paper — student name **"Weightage Precised Mocks"** (one paper: "Weightage Precised Mock #3 · Mock 07 recipe") | `t200_engine.py` (recipe, chapter × 5-point bin, figures, families, routes, unseen first) → `t200_papers.py` freezes it, private to the student, id `s200w-bl-…` | Ask once with `POST /api/score200/{series}/weightage` (with a `request_key`); then treat like any paper. |
| Attempt (start, deadline, answers, submit, expiry) | existing `attempts.py` + `answers.py` | Same calls as every other paper. |
| Result, solutions, chapter analysis | existing `attempts.py` results / solution-open / assets | Same calls as every other paper. |
| Picture crops (3 in question block, 1.2 in option block, solution) | `derivatives.py` `render_crop` via the crop job; served only inside an attempt (existing assets routes); owner gallery `GET /api/admin/score200/picture/{fid}` | Show the served pieces; never build a crop on the device. |
| Rank / Dream Meter | not counted (`test_kind` Score 200 is excluded in `class_stats.py`, `dreams.py`, `my_tests.py`, `exam_navigation.py`) | Do not add Score 200 to rank screens. |

## 2. Student API (signed-in student; same for web and app)
- `GET /api/score200/home` → `{series:[{series:'bloodline'|'wingfire', name, tag, live, weightage_on, mocks}]}` (both tracks always listed; `live:false` = "Coming soon").
- `GET /api/score200/{series}` → `{series, name, tag, live, weightage_on, rules:{questions:75, minutes:180, correct:4, wrong:-1, skipped:0}, server_now, phases:[{label:'01–04 · Accuracy baseline', mocks:[{mock, title, open, paper_id, mine}]}], live_mocks, papers:[…your generated papers…]}`. `mine` = your latest attempt on that paper (status, deadline, best, attempt id) or null.
- `POST /api/score200/{series}/weightage` body `{"mock": 7, "request_key": "<uuid>"}` (`mock` optional: without it the server picks a Live recipe by rotation) → `{paper_id, title, mock, summary}`. **Same `request_key` = same paper** (racing taps and a retry after a lost answer give one paper); a refused try frees its key. A shortage answers 422 with the exact cells, e.g. `Physics · Atoms and Nuclei · [40, 45): 1 chahiye, 0 hi eligible.` (show `error.message` word for word). No paper is invented. No daily limit; a second NEW key within 5 seconds is refused (409).
- Then the existing flow: `POST /api/sets/{paper_id}/start {start_key}` → `GET /api/attempts/{id}` → `PUT /api/attempts/{id}/answers/{qid}` → `POST /api/attempts/{id}/submit` → `GET /api/attempts/{id}/results`.
- Question ids inside a paper are UUIDs (needed by the answer route). The printed id (`BL-01-01`, `WF-06-23`) travels in each question's `source_evidence`.
- Numerical answers: signed integers, zero allowed. Scoring +4 / −1 / 0, max 300, clock 180 min. The 190-minute figure is staff-only accounting, never shown as the clock.

### 2a. The app's note v2 → the website's names (the website keeps one set of names; the app reads these)
| App note v2 | Website (live in preview) |
|---|---|
| `GET /api/score200/{track}` `open` | same door; `live` (false = everything "Coming soon") |
| `mocks[].n` / `set_id` | `phases[].mocks[].mock` / `paper_id` (all 24 rows always present; `open:false` = Coming soon) |
| `attempt.id / status / score / remaining_seconds` | `mine.attempt_id / status / summary.score / deadline` (remaining = `deadline − server_now`); `mine.best` = best score |
| `generated.open` | `weightage_on` (card hidden when false) |
| `fresh[] (set_id, reference_mock)` | `weightage[] (paper_id, mock, number, title, mine)`, newest first |
| `POST …/papers {request_key, reference_mock}` → `set_id` | `POST …/weightage {request_key, mock}` → `paper_id` |
| `bank_id` per question | `source_evidence.score200.qid` of each question is the printed id (`BL-07-31`); also `.mock`, `.pos` |
| phase names drawn by the app | the website also sends `phases[].label` (`01–04 · Accuracy baseline`); same six names |
| envelope `{data, error, meta}` | the website's normal envelope on every door |

## 3. Shared guarantees
- One paper = frozen ordered question ids, options, figures, recipe, bank version, rules. A later fix (hold, crop repair, new bank version) makes a NEW paper id for future starts; old attempts and results keep their saved paper.
- A hold takes the item out of the pool and returns its mock to draft (closed for new starts); running and finished attempts keep working; releasing unchanged content reopens the same paper.
- Mock goes Live only after the owner's "Crop check Pass" on that mock's gallery. Series and weightage have separate switches; weightage needs the 5 samples first.
- Retry / double tap: the existing `start_key` rule of `/sets/{id}/start` applies (same key → same attempt). Submit, expiry and results use the existing single-final-result machinery.
- Private things (keys, solutions before submit, raw source rows, staff accounting, held items, owner pictures) never reach a student.

## 4. Evidence (isolated throw-away test databases, real supplied PDFs and DNA files; dropped afterwards)
- 2026-12-01 v2 re-run: Bloodline end to end `tests/t200_iso306.py` **55/55 PASS** (adds: same `request_key` → one paper). Real DNA pair `tests/t200_dna307.py`: Bloodline PDF + `Bloodline_Final_DNA.xlsx` **6/6** (1,800 matched, 0 held, 8/8 release checks, route + seconds + 2025 count on all 1,800, crop 1,800/1,800, all 24 recipes give 5/5 valid samples); Wing Fire PDF + text **6/6** (same, 24 × 5/5). Wing Fire `tests/t200_wf_iso306.py` **19/20** (the one open item is WF-06-23 below). Weightage engine: every recipe × 20 seeds valid in both series (480 + 480).
- Main upload machine's second cut (`t200_machine.py`, `tests/t200_machine308.py` 7/7): Bloodline **1,800/1,800** and Wing Fire **1,800/1,800** cuts agree with the Score 200 blocks; a cut leaving printed lines out, a missing or spilling option picture, missing boxes or a held machine cut are each caught.
- Bloodline end to end `tests/t200_iso306.py`: **54/54 PASS** (2026-12-01). Dry run 1,800 matched, 0 held, 0 unresolved; figures supplied 599, credited 576 (the 23 listed BL ids outside quota); bands 1,260 / 540; 600 per subject; crop job 1,800/1,800; gallery 75 per mock; Live blocked before crop pass; original paper = 75 printed ids in printed order; answer, submit, results; generated paper obeys recipe (independent check), private to its student; hold → draft, old result still opens; release unchanged → same paper; staff audit has full accounting.
- Wing Fire `tests/t200_wf_iso306.py`: 1,800 question records + manifest + table rows read; answer keys **1,800/1,800** (current reader, 18 s); credited 576; bands 540 / 900 / 360; 600 per subject; mock maps agree. Release checks **18/19**: the PDF shows 598 supplied figures, the brief/text says 597. The difference is named in the report: **WF-06-23** has a figure in the PDF but no visual in the text (item note "PDF mein figure hai, DNA mein visual nahi likha"). Owner decides in the Mock 06 gallery before Live.
- Browser walk `tests/ui_t200_306.py` on a bridge with the real Bloodline bank: **36/36 PASS**, desktop and 390 px (Home card, hub, Bloodline result/resume/start/locked rows, stats, "Make my paper" opens the new paper, Wing Fire "Coming soon"; Super Admin status, dry run report, 24 mocks, gallery pictures, recipes).
- Not yet shown: the app client itself (it is a separate project), cross-client resume/score parity, negative/zero numerical keys on a real item (Bloodline Mock 1 has none), concurrent device edits for Score 200 specifically. These use the existing attempt machinery but were not re-run for Score 200.

## 5. What the app must build
Hub (two track cards, BITSAT below them with its own sections + Results & history + All), series page (Why box, stats with Target, "Weightage Precised Mocks" box with recipe chips, 24 mocks with phase 2–6 headings, Result / Resume with time left / Start / Coming soon), then the existing test player and result screens. Same look as the five app screenshots (website copy in `frontend/src/features/score200/`).

## 6. Owner decisions still open
1. Done: `Bloodline_Final_DNA.xlsx` arrived and is applied in the isolated runs above; in preview the owner uploads it with the PDF (Super Admin › Score 200), dry run, "Lagao".
2. WF-06-23 (Mock 06, Physics Q23, PDF page 599) prints a real figure (solid sphere on a plank); the text file has `credited_figure: false` and no visual, so the PDF supplies 598 figures, the brief says 597. Credited stays 576, so no recipe changes; the question shows its figure. The release check stays red until the owner looks at it in the Mock 06 gallery and passes the mock (it does not block Live).
3. Upload the real banks on the live Super Admin, review each mock's gallery, then turn on Live and the fresh-paper switch per series.
4. Deploy only when the owner writes "deploy".
