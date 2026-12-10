# Learnings (read before running tests)

## 2026-11-20: parallel isolated test databases crash the preview MongoDB
- What happened (this session, main agent's own mistake): 9 copies of `tests/cut_probe208.py` were started at once. Each makes its own `tejas_isolated_book170_<hex>` database (about 46 collections plus all indexes). The preview mongod has a soft limit of 1024 open files; it hit the limit (WiredTiger error 24, "Too many open files") and aborted. Supervisor log: 5 aborts, at 18:21:05, 18:21:18 and 18:22:20 UTC (during the parallel probes) and at 18:24:29 and 18:24:35 UTC (during a follow-up diagnostic script that ran `collStats` on every collection of 11 databases). The same abort is in the log for the earlier session too (2026-11-19 17:25, 2026-11-20 15:40 and 15:42).
- App data (`test_database`) was checked afterwards: users 1, sets 252, attempts 8, files 164; `validate` passed on tejas_sets and tejas_attempts; no unfinished jobs; /api/health and /api/ready 200.
- Rules:
  1. Never run more than 2 harness databases at the same time (one bridge + one suite).
  2. Stop harness scripts with SIGINT (`kill -INT <pid>`), not `pkill`/SIGTERM: only then does their `finally` drop their database.
  3. Do not walk every collection of every database (collStats, listIndexes in a loop): each one opens files.
  4. To test the cutter on many pages use `tests/cut_scan209.py`: it calls the page reader and the cutter directly on the PDF, needs no database and uses all CPU cores.
- Mitigation applied to the running process only: `prlimit --pid <mongod> --nofile=65536:1048576` (soft limit raised inside the existing hard limit; no config file changed). It is lost when mongod restarts, so apply it again before any harness run after a pod restart.
- Cleanup done: the 8 databases created by that run were dropped by exact name after checking each held only probe fixtures. Two older leftovers were NOT touched because this session did not create them: `tejas_isolated_book170_436fa878` (files made 14:58 UTC, no books, no users) and `tejas_isolated_book170_50fcbf47` (files made 15:41 UTC, no books, one harness user). They look like harness databases orphaned by the earlier aborts; they only cost open files.


## 2026-11-25: notes from the storage packets (A–D)
- Even ONE suite at a time is close to the default limit: the 26-suite regression ended with mongod holding 895 open files (limit 1024 by default). Raise the limit before every run: `prlimit --pid $(pgrep -x mongod | head -n1) --nofile=65536:1048576`. It is lost when mongod restarts or the pod is new.
- `tests/ui_storage_wait_qa224.py` needs `/tmp/uibridge224/qa_variant.pdf`; nothing creates it. Make it after the bridge says READY: `python -c "import sys; sys.path.insert(0,'tests'); from cut_bridge207 import cut_pdf; open('/tmp/uibridge224/qa_variant.pdf','wb').write(cut_pdf('QAVAR', long=True))"`.
- A new API route without an entry in `tejas/route_contracts.py` (and, with a body, in `request_contracts.MODELS`) stops the server at startup.
- The Supabase bucket name comes from `FRONTEND_URL`. A fork with a new preview address gets a new, empty bucket.
- `/root/p2` (scratch logs, runner scripts) is outside the repo. The runner scripts are copied to `backend/tests/runners/`; the logs that matter go to `test_reports/`.
- Write a code review's result into a file as soon as it arrives; one answer was cut off by the tool and a "medium" point was lost for hours.


## 2026-11-27: the long chain aborted the preview MongoDB seven times (the builder's own miss)
- What happened: `tests/runners/n1_chain.sh` (54 suites, one at a time) was started without raising mongod's open-file limit. mongod aborted at 13:13, 13:14, 13:15, 13:19, 13:22, 13:23 and 13:24 UTC ("Too many open files") and supervisor restarted it each time within 2 seconds. The limit had fallen back to 1024 after a pod restart.
- Effect on the tests: `publish_progress_iso217` failed 4 of 5 inside that chain with "connection closed"; alone it passed 5/5 twice. Any other result of that first run is less trustworthy for the same reason, so the chain was run again with the limit raised (14:47–15:00 UTC): no abort, 1,918 checks, 1,898 pass, 20 fail, the 20 old lines only.
- The app's own preview database afterwards: students 2, sets 252, attempts 8, staff 1; `validate` passed on tejas_sets, tejas_attempts, tejas_phone_profiles, tejas_users, tejas_sessions. Nothing was lost.
- Fix: `tests/runners/solo.sh` (and its copy /root/p2/solo.sh) now raises the limit itself (`prlimit … --nofile=65536:1048576`) before it starts anything. Always start suites through solo.sh.
- Two throw-away databases are still there from older failing suites (`tejas_isolated_book170_19f082e9`, `tejas_isolated_window177_66e69d`). Not dropped: that needs the owner's word.


## 2026-11-28 night — Pocket 4 (Matched intake)
- A page that starts work under a lease must be told when another request holds that lease. The Matched first page asked for /summary twice at once (React runs the effect twice in dev); one request held the `intake` lease and did the join, the other answered "0 card jude" and was the one the page kept. Fix: /summary and /papers answer `syncing: true` when the lease was held, and the page asks again in 4 s. Seen as 1 failing line in ui266 (20/21), then 21/21 three times.
- A finished AI step must set `tries` back to 0 in ONE place (`matched_ai._step`), in the record and in the worker's copy. Before, only the read did, so one bad reply at the shortlist plus one at the deep check stopped a question that never had two bad replies at one step. Check Y in tests/matched_intake_iso266.py.
- Flake, cause NOT proven: upload_delete_edge235 check 4B failed once (23:07 UTC, tries went 1 -> 3) inside the 71-suite run and passed 21/21 three times straight after, and in all 8 earlier logs. Reading only: `book_delete.sweep` puts `lease_until` back to 0 when a clean-up fails, so the second of two parallel `resume()` calls can claim it once the first has already failed. Pocket 4 did not change book_delete.py; no code changed for it. Failing log: /root/p2/in_reg_upload_delete_edge235.log.


## 2026-11-30 — BITS reader pocket
- The preview backend runs `uvicorn --reload` and watches /app/backend (tests too). Saving ANY file there while a long book step runs (the owner's AITS "Live" batch) makes the reload wait for that step: the preview API stopped answering from 13:22 to 13:51 UTC. If `curl localhost:8001` hangs and the log ends in "Waiting for background tasks to complete", run `sudo supervisorctl restart backend` (book steps resume from their saved place: stale lock expires, the 15-minute maintenance re-runs the job).
- Heavy scratch reads (3,800-page reader_base runs) slow the owner's live preview book steps; their 900 s job lease then lapses ("Worker lease lost") and the next run carries on. Keep such reads to one at a time.
- Reader changes are checked page by page: /root/p2/reader_base.py <pdf> <out.json> then /root/p2/reader_diff.py <before> <after>. Baselines: base_aits.json (old reader, AITS revised PDF must stay "changed 0"), base_bits.json / new2_bits.json.

- 9 Dec (Run Your Institute): the isolation harness (tests/iso_harness_book170.py) only rebinds module attributes that ARE a Motor
  db/collection. A collection kept inside a dict/list (e.g. COLL = {...}) keeps pointing at the real DB and test writes leak there.
  Keep every collection as its own module name; tests must `assert not H.leftover_real_handles()` before any write (fatal, not a check).
- Chromium does not hand a file part's bytes to a Playwright route (post_data_buffer is ~200 bytes), so a bridge walk must re-send
  the picked file itself (see tests/ui_institute_p1.py open_dev). WebKit is not installed in this pod; use Chromium at 340/390.

- FastAPI: one shared Path(...) object (S.RID) used under two different parameter names makes the second route demand a field that
  does not exist ("Field required"). Always name the path parameter `rid` when using S.RID (`/{rid}`), never another name.


- (9 Dec 2026) MongoDB in the preview crashed ("Too many open files" -> WiredTiger panic, fassert 50853) because 889 leftover
  tejas_isolated_* test databases (~51,000 data files) had piled up from runs cut off before their own drop ran (timeouts, kills,
  "left in place" suites). mongod's soft open-file limit here is 1024. Check: `ls /data/db | wc -l` (healthy ~500-600). Sweep only
  databases whose name starts with tejas_isolated_ (never DB_NAME / test_database), only when no test or bridge is running; files go at
  the next checkpoint (~1 min). Never run several isolated suites at once (also gives "database_busy").


## FastAPI: never share one Query()/Path() object between two parameters (2026-12-10)
`Day = Query(pattern=...)` used as default for both `start` and `end` made FastAPI read one value into both (a one-day period, all
report numbers zero); a module-level `BID = Path(...)` reused for `sid` left `sid` "Field required". Give every parameter its own
`Query(...)` / `Path(...)` call. A shared S.IID works only because it is always the same name (`iid`).


## Dev server can miss edits in a NEW folder (2026-12-10)
After creating `features/institute/public/`, webpack compiled the first version but ignored later edits to files in that folder
("Compiled successfully" kept printing for other files); localhost:3000 served the stale chunk. Check with
`curl -s localhost:3000/static/js/<chunk>.chunk.js | grep -c '<new string>'`; fix with `sudo supervisorctl restart frontend`.

- Playwright get_by_text is a case-insensitive substring match: 'Stopped.' matched an older toast "...has stopped.". Wait for the
  element/state change instead, or use exact=True.
- India phones: libphonenumber returns FIXED_LINE_OR_MOBILE for some landlines (0744 240 5555) and real mobiles (89xxx) alike; a
  "mobile only" rule = +91[6-9]\d{9} and type not plain FIXED_LINE. Never ask a carrier lookup for this.
- multi_search_replace: a no-op first edit (old == new) fails the whole batch. Twice now; never include an unchanged edit.


## 2026-12-09: JLive Command feed
- The isolated harness (book_publishing_iso170) already unwraps the site's {data, meta}: r.json() gives the route's own body.
- Synthetic attempt docs need a unique start_key (unique index per user). Live AITS retakes are mode series_practice, not series_live.
- A UI walk check right after the sign-in redirect can run before the Super Admin menu loads: check after the page's own card appears.
- Sample dumps: mask phones only inside quoted strings ("+91..."), never bare 10-digit numbers (epoch seconds match too).
- Server-to-server proof is the secret, never the user agent: a present-but-wrong app key must count as unknown.

- tests/runners/institute_ui.sh takes ONLY the walk name; the seed goes in BRIDGE_EXTRA and the phone count in BRIDGE_PHONES. Check the walk log's time is fresh.
- A 422 "does not match this operation's contract" in a permission test usually means the test body breaks a field limit (title min 2), not a wrong permission.
- Meeting links need a real meeting path: bare home pages and YouTube /redirect pages pass a host-only check.

- Never import one isolated suite from another: each ends with asyncio.run(run()) and would run (and drop its DB) on import. Copy the small helpers.
- multi_search_replace rolls back the whole batch on a no-op edit (old == new). Leave unchanged lines out.
- One video (same YouTube id) cannot be two lectures for the same batch (409): walks that keep a YouTube Live as a lecture need another id for later lectures.
- YouTube's IFrame API replaces the element it is given: give it a child div made in JS, never a React-owned node.

- Site questions carry their chapter as `topic` (yaad_sync projects questions.topic); a fixture with `chapter` gives cards no chapter.
- The no-hands reading (yaad_auto) knows the preview by MONGO_URL's host (localhost = preview: ONE sample only, never the whole run).
- A backend hot reload kills a running reading (MongoClient closed); the next 15-minute upkeep carries it on. Batch backend edits.
- An automatic resume keeps the run's money stop (cap0); only the owner's own "Aage chalao" sets a new one.

