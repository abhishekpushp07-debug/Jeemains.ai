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

**CLOSED (Phase 39 S1, accepted iteration 399):** L1–L5 now open the PDF only in the sealed worker `tejas/pdf_seal_worker.py` (via `tejas/pdf_seal.py`; chroot, uid 65534, seccomp, CPU / memory / wall limits). Proof: tests/pdf_seal_iso39.py 18/18 with fitz.open blocked in the API process; tests/t1_pdf_seal_probe_iso39.py 20/20; tests/t1_pdf_seal_wall_iso39.py 1/1.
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

- MOVED → Phase 19 item 1 / pocket R (fixed there). Was: (Phase 17) /super-admin/high-chance at 340 px scrolls sideways (before and after Phase 17 — layout, not colour; not touched).
- FIXED Phase 20 (brand_name.py). Was: (Phase 18, iteration 368) Mission copy still says JeeLive: components/mission/MissionCard.js:19 'Creator, JEELIVE.AI', MissionPopup.js:19 'JEELIVE.AI sab students ke liye free hai', missionApi.js:26 share text 'JEELIVE.AI: 100% free JEE Main, BITSAT & COMEDK prep' — copy, outside the colours-only phases; for the copy / branding pocket.
- LEFT by root ruling (Phase 20: the A4 PDF is the print path). Was: (Phase 19) Browser print of the result / analysis page keeps the sticky header and the analysis tab bar over the content (only seo.css has print rules). The A4 PDF report is the print path; a print stylesheet is layout work outside Phase 19's three items.
- MOVED → Phase 50 (result). Was: (Phase 19, iteration 369) Result analysis info buttons (a2-info-*) are 26–30 px, under 44 px; the Phase 4 baseline row was the empty result, so there is no like-for-like comparison. Tap-target sizing is layout, outside Phase 19's three items.
- FIXED Phase 20 (absolute from %REACT_APP_BACKEND_URL%). Was: (Phase 19, iteration 369) public/index.html og:image / twitter:image are relative (/brand/...); seo/Head.js makes them absolute at runtime, but crawlers that skip JS see a relative URL (SEO, not colour).
- FIXED Phase 20 (iteration_371, retest iteration_372 pass). Was: brand pictures 503 under scroll (read lane), jeelive-* download file names, PDF caption named JeeLive, no Brand nav tab, squeezed h2 small, 390 board 10 px over.
- MOVED → Phase 99 (root ruling). Was: after pictures show the preview host in the share line; retake on production before showing outside the team (iteration_372, cosmetic).
- CLOSED Phase 30 (fixed clock / redirect / path line + direct-address states) — was OPEN (Phase 21): tests/master_jee_series_iso181.py 4 of 17 fail on dates (it assumes 9 Dec 2026 has not opened); JEE series suite, not run on NeetLive's catalogue — fix its clock when the series moves (Phase 30).
- CLOSED Phase 30 (fixed clock / redirect / path line + direct-address states) — was OPEN → Phase 30 (Phase 21): /series/all-india-jee (and its Home banner path) still answers for students, empty; Phase 30 E redirects it to the NEET path.
- OPEN → Phase 23 (iteration_373 note): RULE_EXAMS has no 'NEET UG' (EXAM_RULES does). NEET uploads get the destination's section rules as a custom exam would; confirm imports / chapter books keep 180 / +4 / −1 for NEET in the 180-question work.
- FIXED Phase 22 (iteration_374 note): PYQ Write dialog title box replaced by the automatic-name line.
- CLOSED Phase 30 (fixed clock / redirect / path line + direct-address states) — was OPEN → Phase 30 (iteration_374): All India NEET Test Series type page has no student-path line (series pages never had one); students opening /exams/neet-ug/aits or /neet-2027 directly see 'not live yet' (hub hides them correctly).
- OPEN (iteration_374, soft): the one-PYQ-a-year warning also counts a Draft of that year; wording could say 'Draft ya Live'.
- MOVED → Phase 24 (Phase 23): draft-aware one-PYQ-a-year warning (frontend).
- OPEN (Phase 23): tests/t200_iso306.py and t200_wf_iso306.py need /root/p2/t200src (source PDFs no longer on this pod); re-run when the files are back.
- OPEN → Phase 33 (Phase 23): High chance syllabus (hc_syllabus) and imports' High chance subject list are JEE; NEET units arrive with the NEET High chance list.
- FIXED Phase 23 (iteration_375): NEET High Chance owner 500s; misfire subject tie order; Score 650 taglines; t200_check shape / recipe; ledger honesty.
- OPEN → Phase 26 (iteration_375): Score 650 engine credited-figure rule FIG 8 (JEE release DNA) rejects a NEET-shaped paper; NEET fresh-paper rules with MCQ-only.
- OPEN → Phase 27 (iteration_375): Level aur Tags is JEE Main only (404 'abhi sirf JEE Main' for neet-ug).
- NOTE (iteration_375): high_chance_iso277 / hc_memory_t1_p3 / choice_six_iso276 keep their DB by design (logged to /root/p2/kept_test_dbs.txt); drop after a run.
- FIXED Phase 24: draft-aware one-PYQ-a-year warning.
- C4 root cause (Phase 24): app tap path works on Chromium + WebKit iPad touch (c4_ipad_tap.py); the iOS walk's tap timing is at fault → Phase 49 corrects the walk.
- OPEN → Phase 31 (Phase 24): footer 'JEE Guides' and other JEE exam words on Choice / Score pages' footer.

- OPEN → Phase 32 (P31-PROD): /api/health says "service": "jeemains.ai" (server.py title / health; also report template_version "jeemains-ai-v1") — rename to NeetLive with the app-contract check (Phase 84 note).
- OPEN → Phase 32 (P31-PROD): production /api/openapi.json 404 instead of the owner-only 401; unknown /api paths answer a bare {"detail":"Not Found"} (no envelope) — investigate with production access.
- OPEN → platform (P31-PROD): /a32d1aaef965f4a45233cd0c11928cf1.txt and /downloads/* answer 200 + app "Page not found" on production instead of HTTP 404 (SPA fallback).

- OPEN → Phase 49 (G3 gate iteration_4, low): player A–D keys do not register right after clicking "Next question" while focus stays on that button; they work once the question has focus.
- OPEN → Phase 49 (G3 gate iteration_4, low): results / analysis log expected 503s (held capabilities, by design) and one 404. The 404 is measured: GET /api/question-tags/{set_id} → 404 "Is paper ke tags abhi nahi hain." for a paper with no tag file (seen on TEST_NEET_FIXTURE_MOCK_1; frontend lib/questionTags.js asks once per paper). Page renders fine; Phase 49 to answer an empty tag list instead of 404.
- OPEN → Phase 39 (iteration_391, cosmetic): book originals are stored as neetlive/jeelive/books/{id}/original.pdf — private and rooted under NeetLive, but the inner folder still says jeelive; renaming needs a copy of existing objects.
- OPEN → Phase 49 (iteration_393, low): after a 'dropped' key correction the subject cards under the key version keep their old subject maximum (Physics 92 / 180); the total is right (716).

## Phase 42 (G4 close)
- Stuck uploads: the one-tap action was trivial and isolated, so it is built (not deferred): "Library mein bhejo" on a stalled row moves only that upload to the Library (the existing dismiss route; restorable). Delete for good stays in the Library and touches only the item's own folder. Proof: p39_machine_walk 'removed' step.
- Open: none from G4.
- Cosmetic (iteration 400): the panel heading on PYQ Papers reads "Mocks" (MasterType.js line 69, a shared MACHINE label). Left as is under the label rule; a section-aware heading needs an owner word first.

## Phase 43 (iteration 401 review notes, not bugs)
- Built HTML inline route script names the legacy redirect paths (/series/all-india-jee, /jee-main/pyq): redirects only, never shown; a raw source scan for "JEE" will find them.
- Preview ingress rewrites cookies to SameSite=None; Partitioned while delete_cookie uses lax without Partitioned: on the preview a browser may keep a dead partitioned cookie after sign-out / delete; the server session is revoked (auth/me 401). Production check in Phase 91.
- Delete account checks the PIN before the running-test 409 (a wrong PIN during a test gets 403): order kept.

## Phase 46 notes
- The old iOS journey walk (tests/ui_ios_journeys.py) still checks JeeLive-era words (AITS / Rapid Fire / High Chance) that NeetLive does not show; only its iPad answer-tap checks are NEET checks (3 / 3 green after T4). Retire or re-word in Phase 91 (walk clean-up).
- My Tests opens on "In progress" by default; a student who just finished sees 0 there and his paper under Completed (unchanged; owner may prefer Completed first).

| G9-HC-PICS | High Chance question pictures are signed, expiring links (`/api/media/high-chance/{hc_id}/{index}-{exp}-{sig}`) | Target G9 / Phase 93 (paper delivery at scale): public HC question pictures move to immutable hash URLs (cacheable, content-addressed); the originals stay private. Unchanged in Phase 66 (root, 11 Dec). | **Closed for the feed (Phase 83):** feed pictures are `/api/media/feed/v1/{sha256}.png` (content-hash, `public, max-age=31536000, immutable`, a changed picture = a new hash, originals private, stored once under the neetlive storage root). The website's own student links are unchanged (Phase 93).

## G8-MATCHED-WORDS (Phase 75 finding, for Phases 78–82)
- The Matched tabs that later phases convert still carry JeeLive copy on NeetLive: lowercase "shift" in body text (50 Mocks "shift count mein" / "Real shifts", Poora database "har shift khud Publish", January din "har shift ke din", Students tak "published shifts chuniye" / "koi shift nahi chuni"), and "AITS" labels (Jaanch "AITS ID", Cards CSV header "AITS ID", Students tak "AITS dinon", Settings "AITS line mein"). Phase 75 fixed the visible headings and the JEE Main lines (Real papers, the Jod hint, Students tak "Papers", Jaanch "Sab papers"). Owner: Phase 78 (Upload, 50 Mocks, Settings) and the Real papers / Students tak phases. "AITS" as the id prefix (AITS-M01-Q001) stays by decision (DECISIONS.md, Phase 75).
- Yaad shows two reader names: "claude-opus-5-5" (the card fill reader, yaad_read) and "gpt-6-astra" (the database padhai). Both are as the code names them; a clearer label is for the paid-reading phase (77).
