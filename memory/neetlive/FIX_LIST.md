# NeetLive FIX_LIST (code defects and open leads found by the suite baselines; fixed in Phase 4, never in Phases 2–3)

No code was changed to make any of these pass. "Proven" = root cause shown in code or a run; "lead" = cause not yet proven.

## Defects (ledger class "defect")
None proven in Phase 2. (D1 test_iter134_canonical_faults_isolated was first listed here as an unproven lead; the independent check iteration_347 showed, and the builder confirmed in logs/phase2/test_iter134_canonical_faults_isolated__n0.log, that 7 of its 8 failures are `[XPASS(strict)]`: tests marked `xfail(strict=True, reason='FAULT: …')` at tests/test_iter134_canonical_faults_isolated.py:166-172 now pass because the faults (app-clock premature seal ×5, render_crop SHA check, limiter DuplicateKey) were fixed in JeeLive. The 8th is `len(PackEntry)` at :283 on an API that has `.count` (tejas/papers.py:25-27). Reclassed to harness/stale.)

| # | Suite (ledger) | Checks | file:line | Root cause | State |
|---|---|---|---|---|---|

## Sandbox-bypass leads (REQ-40; static reading of app code, Phase 3; no code changed)
Uploaded PDFs are meant to be opened only inside the sealed worker (tejas/sandbox.py: chroot + low uid + seccomp + resource limits). These app paths open an uploaded PDF with PyMuPDF in the main API process instead (inferred from code; owner-only upload routes):
| # | file:line | What it opens | Route kind |
|---|---|---|---|
| C4 iPad option tap (Phase 4 walk) | tests/ui_ios_journeys.py (device `ipad_new`: 834×1194, touch, Mac user agent, maxTouchPoints 5 shim at :44): "tapping option A selects it" and "after a reload the answer is still A" fail; the same steps pass on iphone15 / iphone_se and submit→result passes on iPad. Root cause NOT proven: either the walk taps the wrong element in the tablet layout, or the player's option handler ignores a touch tap from a Mac-UA touch device | unproven (inherited from JeeLive) | not G0-blocking → **scheduled Phase 49** (the player): reproduce on the bridge at 834 px with touch, read the option button's handler in the player; fix as MACHINE with the walk as the red test, or correct the walk |
| L1 | tejas/t200_store.py:114 (`_check`) | Score 200 upload: reads metadata title + page count | owner upload |
| L2 | tejas/t200_store.py:259 (`render_many`), :351 (`page_png`) | Score 200 source PDF, renders crops / page PNGs | owner review + publish |
| L3 | tejas/t200_read.py:293 (`read_pdf`) | whole Score 200 release PDF (TOC, text, keys) | owner upload job |
| L4 | tejas/t200_machine.py:80 | Score 200 source written to a temp file and opened in-process (the cut itself goes through book_pdf.run's sandbox) | owner "machine" job |
| L5 | tejas/matched_store.py:195 | Matched upload: page count check | owner upload |
Not leads: analysis_pdf.py:53/530, reports.py:50, book_replace.py:117 create new PDFs (`fitz.open()` empty). Test-side: tests/cut_scan209.py and tests/repro_book_rebuild.py read a real book with fitz directly (developer tools; need a PDF argument, not run).

## Candidates recorded (not counted as defects; listed so Phase 4 decides)
| # | Where | What | Evidence |
|---|---|---|---|
| C1 | tejas login limiter (race on first upsert) | In the login race where another request wrote the limiter row first, the code answers 503 + Retry-After instead of retrying once | JeeLive's own record `memory/hc900/PHASE10_OLD_SUITES.md` lines 25-29 ("P2 finding for the owner"); test_iter135_canonical_regression_isolated `[login-True]` (503 < 500 fails) |
| C3 | expired attempt result (test_iter139_pyq_isolated, 11/12) | `r2['summary']` is None when the test reads the results of an attempt whose deadline passed while still active | inferred stale: results are graded in the background (tejas/attempts.py:622-624 answers 202 + Location until ready); Phase 4 confirms the result appears after grading |
| C2 | reviewer access | test_iter118_auth_cors_isolated `test_reviewer_cannot_owner_route_and_lockout` expects 200 for a reviewer step and gets 403 | unproven: either reviewer powers were narrowed on purpose (stale) or a regression; check tejas/auth.py reviewer deps |

## Not defects (looked like it; proven stale)
- Preflight source proof (test_iter141 ×11, test_iter177_t1 ×1, test_iter145_load `cold proof`): removed on purpose in commit e2d3c32d (16 Nov 2026); `tejas/attempts.py:207-238` is a connection check ("Connection checked. No attempt or timer has started.").
- PIN limits (test_iter154/155/156/161): sign-in counts wrong PINs only, 10 per number per 15 min (`tejas/phone.py:146-151`); sign-up needs `confirm_pin` (`tejas/request_contracts.py:140-148`).
- Series day fill (library_aits_iso180 ×1): fill takes only days not yet opened (`tejas/live_series.py:427`); the fixture assumed 9 Dec was in the future.
- `live_window.score_sealed` gone (test_start_window177): live score shown at once (JeeLive record PHASE10_OLD_SUITES.md:34).

## Environment (fixed or recorded)
- E3 (Phase 3) RAPID_FIRE_RETURN_URLS is empty on purpose (Phase 1 pocket B), so tests/rapid_fire_link_api.py (7/12) and rapid_fire_link_adv.py (2/4), which pin JeeLive's return URL, are refused by tejas/rapid_fire_link.py:37. Comes back in Phase 85 with NeetLive's own app address (G9).
- E4 (Phase 3) three "pure" scripts read os.environ['MONGO_URL'] without loading .env; re-run once with their own documented dead DB (`MONGO_URL=mongodb://127.0.0.1:1 DB_NAME=dev_dummy`): hc_near_t1_p3 61/61, test_hc_whole_review_t1_323 30/30 (hc_label_read_t1_325 / hc_tagbank_t1_325 ran that way first time: 10/10, 7/7).
- E1 `pip install -r backend/requirements.txt` → ResolutionImpossible (pinned litellm URL wheel vs emergentintegrations 0.2.2); both already installed at those versions. Recorded, requirements.txt not changed (Phase 1 note).
- E2 pytest.ini forces `-n 2 --dist loadscope`; suites with a fixed DB name (test_iter144_student_reset → tejas_isolated_reset144) collide across the 2 workers. Phase 2 ran every pytest suite serially (`-n0`, as JeeLive's runners p10_old.sh / n1_chain.sh do): iter144 10/81 → 81/81.

## Phase 4: root cause + decision for every lead (REQ-50)
| Lead | Root cause (file:line) | Defect? | Decision |
|---|---|---|---|
| C1 login limiter race | `tejas/rate_limits.py:27-35` `count_wrong()` upserts with `find_one_and_update(upsert=True)`; two first wrong tries at the same moment race on the same `_id` → `DuplicateKeyError` (a `PyMongoError`) → caught at :34 → 503 "busy" + Retry-After 3. `increment()` (:41-49) already retries on `DuplicateKeyError`; `count_wrong()` does not | yes, minor (rare; the student gets a retryable 503, no lockout bypass, no data loss) | not G0-blocking → **scheduled Phase 43** (MACHINE). Plan: in `count_wrong` wrap the upsert in `try … except DuplicateKeyError:` and repeat the same pipeline update once without `upsert`; red test: 2 concurrent first wrong PINs (asyncio.gather) on an empty limits collection → today one answers 503, after the fix both 401 and count == 2 |
| C2 reviewer studio list | `tejas/content.py:177-178` `studio_sets` changed `Depends(staff)` → `Depends(owner)` on purpose in commit 540346b2 (23 Nov 2026, reviewers narrowed); test_iter118 still expects a reviewer 200 | no (stale test) | closed: test expectation is old; no code change |
| C3 expired attempt result | `tejas/attempts.py:650-653`: a completed attempt without a ledger yet is graded in the background (`ensure_grade`); the answer is 202 `status: 'grading'` with `grading_status`, `job_id`, `retry_after_ms` and no summary (by design; :644-648 is the live-exam embargo branch); test_iter139 line 361 reads `summary.get` at once | no (stale test; it must poll) | closed: no code change |
| L1 | `tejas/t200_store.py:114` `_check()` opens the uploaded Score 200 PDF (metadata title, pages) in the API process | yes (safety: untrusted-parser isolation; capacity: CPU in the API worker) | **scheduled Phase 39** (MACHINE) |
| L2 | `tejas/t200_store.py:259` `render_many()` and `:351` `page_png()` render crops / page PNGs in-process (called via `run_in_threadpool`, t200_store.py:172/176/300) | yes | **Phase 39** |
| L3 | `tejas/t200_read.py:293` `read_pdf()` reads the whole release in-process | yes | **Phase 39** |
| L4 | `tejas/t200_machine.py:80` opens the source from a temp file in-process (the cut itself already goes through `book_pdf.run`'s sandbox) | yes | **Phase 39** |
| L5 | `tejas/matched_store.py:195` page count of a Matched upload in-process | yes | **Phase 39** |

Fix plan for L1–L5 (Phase 39, MACHINE, one pocket each): add a sealed worker `tejas/t200_pdf_worker.py` started exactly like `tejas/sandbox.py:15-50` (chroot + low uid + seccomp + resource limits, JSON on stdout, size cap, 55 s budget, result must carry `sandbox == 'chroot_low_uid_seccomp_resource_limits'`) with four verbs: `meta` (title, pages), `read_release` (today's `t200_read.read_pdf`), `render` (crops / page PNG, returned as files in the worker's out dir), `pages`. Replace the five in-process `fitz.open` calls with calls to that worker; keep the Hinglish error texts. Red-then-green test per lead: monkeypatch `fitz.open` in the API process to raise → today the route works (proves in-process use) and after the fix it still works (the worker does it); plus a static guard test: no `import fitz` in t200_store/t200_read/t200_machine/matched_store. Measure upload time before/after (SPEED_BASELINE method).

G0-blocking defects found in Phase 4: none, so no application code changed (REQ-51/54).

## Phase 5 pocket A
- C4 (iPad 834 px answer tap, ui_ios_journeys): **root cause in Phase 24** (player 4-subject pass), **fix in Phase 49** (root ruling, 9 Dec). Nothing changed now.

## Phase 8 pocket A (root ruling 9 Dec)
- Mission card 3-tile layout (Rapid Fire tile hidden) → **Phase 15**.
- Rank PDF relay 30 s limit (app_connect.py:121) → **Phase 86**.

- Phase 8 lead: tejas_storage has no delete; TEST objects from storage proofs (neetlive/jeelive/health/TEST_p8_*.bin, ~31–86 bytes) remain in preview storage. Also the health path name keeps a `jeelive/` folder under the neetlive root (inside NeetLive's own space; rename with G2 words).

- Phase 11 lead (iteration_358): share_png bottom line 'Free mock tests + poora analysis: <host>' has no width fit; the long preview host is clipped at the right edge (a short live domain fits). Fit or shorten with the share-picture work (G2 later / Phase 31).
- Phase 12 lead (iteration_359): --learn-amber #9A5A06 and --learn-red #C2102C keep JeeLive values (not in 06 §3) and now differ from --warning / --danger; align with the hard-coded colour work (Phases 14–18). Also .light ::selection #FCDDE2 and scrollbar #CFCFD7 are JeeLive literals.
- Phase 13 (dark, hard-coded — not tokens, outside the allowed files; for Phases 14–18): header ground rgb(8 8 10 / .92) (vibrant-ui.css `.simple-header`, near-black on the navy page); red buttons "Open series hub" (series card) and choice.css:112 `.ch-btn` red gradient; result page red "Report download" card, red active "Overview" stepper, red "Solutions dekho" in light; series hub page pink streak card / pink-red "Analysis" tile (series-app / live-series css); mytests-look.css (6 dark rules), result-look.css (2: #16161B tabs), rank.css (17 dark rules incl. #F4A3AE / #FCA5A5), jee-hub.css (4), analysis2.css `:root.dark` --a-brand #FB7185 / --a-fill red, highchance / mission / guides / master (1 each); glow.css `body:has(.s2-hub…)` near-black page bottoms; `.dark .header-nav .header-rapid` #8FA6FF (hidden while Rapid Fire is off); `.feature-dark` inner --a-* analysis colours (pink-red --a-brand / --a-fill) and the player timer `.urgent` #D90F23.
- Phase 13: sonner toasts, dialogs / sheets, charts and Super Admin tables follow the shadcn / app tokens (now navy); none of them was seen with its own JeeLive dark literal in the allowed files — anything found in their own files goes with the list above.
- Phase 13 (iteration_361): public/index.html inline pre-JS theme script still paints a stored dark choice #08080A for the moment before theme.js sets #0B122B (a brief near-black flash); index.html is outside the Phase 13 files — change it to #0B122B (or read BROWSER_BAR) with the Phase 15 header / page-ground work.
- Phase 15 (iteration_364): series-hub streak card 'Today's marks' silver glass tile — pale-pink caps and white line on silver, low contrast (same before Phase 15) → Phase 19 polish. Rank tool gradients flattened to one royal blue → two-stop blue gradient in Phase 19. Keep App.js import order (app-theme.css after vibrant-ui.css / App.css): the kept JeeLive layer slots rely on it.
