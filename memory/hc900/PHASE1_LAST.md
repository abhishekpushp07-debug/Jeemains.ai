# Last phase, Phase 1 (plan: /app/plan/plan.md, deep plan v2). Progress log

Owner's decision (4 Dec, in answer to the plan): live switches On. Solution = "Sab students" for every type, and High Chance chapter-wise /
coverage / Mere mocks = "Sab students". They come on by themselves with the next publish: a switch the owner never saved counts as On, and
his own saved choice always wins. Yaad "Padhai chalao" and "Abhyaas chalao" stay his buttons.

## 1A.1 Live doors and pages: DONE (4 Dec)
- Every new door answers 401 when signed out on jeelive.ai:
  - Solution ×6
  - High Chance chapterwise/open, chapters, review, papers, my-mocks, coverage
  - Matched Yaad/bank ×8
  - hc fix, ai-pages, chapterwise, chapters, tag-bank, read-with-ai
  - attempt status
- Baseline: an unknown /api door gives 404 `{"detail":"Not Found"}`, so 401 proves a door exists.
- `/api/admin/matched/bank/{id}/remove` gives 422 for a body that breaks its field rules, because field rules are checked before sign-in on every door. With a correct body it gives 401.
- `GET /api/matched` is public: 200 with no shifts yet.
- Pages render with no page errors. Protected pages go to /login or /owner-login.

## 1A.2 Live switches and TEST phones: DONE (deployer, read-only)
- `tejas_solution_settings` jee-main: does not exist, so all 9 types become Everyone with the next publish.
- `tejas_hc_settings` jee-main: chapterwise = 'all', saved by the owner (audits all → test → all), revision 20.
- `tejas_yaad_settings` yaad: does not exist (Yaad Off).
- +919000004281 / +919000004282: no test_account, no test_pass, not deleted.
- No 5xx in 24 h for cron, solution, high-chance or matched.
- Full report: /app/deployer-agent-docs/RCA_205365d2-b769-41f6-aa2d-9ba14f4e75ba.MD

## 1A.3 Upkeep key: DONE
- WEBHOOK_CRON_SECRET is set in preview AND live. The ROADMAP P0 "missing" note was out of date.
- Preview: tejas_operations maintenance last_run minutes ago, 1162 receipts.
- Live: last_run fresh, 1402 receipts, every count 0, status 200.
- Stage 1B therefore needs no key step (1B.1/1B.2/1B.5 come down to "already running"). What is left in 1B: 1B.3 (Yaad and matching carry on) and 1B.4 (nightly Yaad refresh).

## 1A.4 Switches On by default: DONE (4 Dec)
- Code: `tejas/solution_rules.py` `NEVER_SAVED = 'all'` (used in `switches()`) and `tejas/hc_switch.py` `state_of` (absent → 'all').
- Saves already write only the type pressed, so "never saved" is exact.
- Tests updated, only their "starting state" checks:
  - solution326 (49), hc_cw320 (68), hc_chapters319 (56), hc_cov321 (19), hc_mine322 (32)
  - ui_hc_cw321 saves Off first
  - app_pack328 saves Off before sample 24
- Chain `tests/runners/reg1a4.sh`: all pass (get_ready_iso189 8/9, the same as before).
- Browser chain `tests/runners/ui1a4.sh`:
  - attempts 42/42, Misfire 30/30, High Chance 46/46, chapter-wise 65/65, Score 200 63/63, Solution walk 67/67.
  - ui_choice229: 2 out of date since 30 Nov/1 Dec (it expects "today 0 / 5"; the owner removed Student Choice's daily limit, the page says "Roz ki koi had nahi"). Not caused by 1A.4; corrected in 1D.3.
- Guide `docs/app_reply_v7` section 0 and `MESSAGE_FOR_APP.md` now say: Solution on for everyone with the next publish; chapter-wise already "Sab students" on live.

## 1B.3 Yaad and matching carry on after a restart: DONE (4 Dec)
- `tejas/bank_match.py` `resume()`: starts the one worker again only if the Yaad switch is On, work is left (an unread card or a queued real question), this server is not running it and no other server holds the lease. Never raises.
- `tejas/jobs.py` `maintain()`: one fenced call after matched intake; a failure only logs a warning.
- Test `tests/bank_resume1b3.py` 11/11.
- Neighbours: bank327 29/29, matched_intake_iso266 53/53, matched_intake_adv_t1_267 20/20, storage_stuck_edge232 25/25, test_integrity176_isolated 32/32 (whole upkeep).
- Old pytest suites fail for old reasons only, nothing from 1B.3:
  - test_iter135 (7): old login body, exact status set (now has `solution_open`), drain quantum, exam_nav
  - test_iter137 (22): exam_nav 404
  - test_ai_pause: refuses by design

## 1B.4 Nightly Yaad refresh: DONE (4 Dec)
- `tejas/yaad_sync.py` `nightly(at=None)`:
  - runs only from 2:30 to 5 AM India time, and only after Yaad has been brought in once (live: not yet, so nothing happens there)
  - claims the night with `night: 'YYYY-MM-DD'` on `tejas_yaad_settings`, atomically, so one refresh per night across runs and servers
  - runs `sync()`: no AI, readings kept, gone cards kept with no places
  - on failure releases the claim so the next run of the night tries, and never raises
- `tejas/jobs.py`: `run_later(nightly, seconds=0)` beside the run, fenced.
- Test `tests/yaad_night1b4.py` 19/19. Neighbours: bank327 29/29, bank_resume1b3 11/11, integrity176 32/32.
- 1B.5 (live): the key and upkeep already run on live. 1B.3/1B.4 reach live with the next publish; the first live runs are then read through the deployer.

## 1C.1 Cost and finish date: DONE (4 Dec)
- `tejas/yaad_sync.py`:
  - `SUMS` per section: cards, read, reused (`read.reused == 'aits'`), left (unread), figures (unread + `pictures` + no saved `figure`); `calls = left + figures`
  - `A_DAY = 600`, `a_day()` (settings `calls_a_day`)
  - `cost(used_today)`: whole-Yaad totals, days and finish date (UTC day = Matched's day, it turns at 5:30 AM India)
- `bank_api.yaad_view` adds `cost`, using today's `taken` (or `calls` for a day begun before 1C.2).
- `MatchedYaad.js`: a per-section line "AITS se N · N baaki · ~N AI calls", plus `yaad-cost` / `yaad-finish`.
- Test `tests/yaad_cost1c1.py` 17/17 (no AI, nothing started).

## 1C.2 Yaad's own daily limit + 1C.3 Clean stop: DONE (4 Dec)
- `tejas/yaad_read.py` `gate()` before every Yaad call, ahead of Matched's `_reserve()`:
  - AITS first: when AITS `ai_on`, Yaad waits if the 'ai' lease is held, `_real_next()` has work, or `_aits_next()` has a card (the same rule as the AITS tab's `aits_waiting`)
  - then Yaad's own limit: atomic `taken` on `tejas_yaad_daily`, pipeline update (a day begun earlier counts its `calls`)
  - both raise `A.Paused`, so the note goes on the tab and the card stays unread; the 1B.3 upkeep starts it again
- Balance over (`provider_budget`): drain notes "AI ruk gaya: …balance…", the card stays unread, no try is counted. Only a real BAD_REPLY marks a card failed (as before).
- `bank_api` Limits: optional `calls_a_day` (1..5000); left out = unchanged. A raised limit kicks the worker when On.
- `MatchedYaad.js`: input `yaad-limit-calls`.
- Test `tests/yaad_limit1c2.py` 26/26. Neighbours: bank327 29, bank_resume1b3 11, yaad_night1b4 19, yaad_cost1c1 17.
- bank327 fixture fix: the AITS card M12Q05 now has `link.read_key` / `read.key` (every real attached card has them; without them it looked like AITS work waiting).

## 1C.4 Abhyaas run + 1C.4c upkeep + 1C.5 result: DONE (4 Dec)
- 1C.4a shared engine:
  - `bank_match.Box(reals, pairs, pool)` with `real_box(box)` built at call time; `step`/`listed`/`shortlist`/`deep` take `box=None` (None = real shifts, unchanged).
  - LESSON: never hold a collection object from import time inside an object. The test harness rebinds module attributes only, so a captured handle points at the real DB (here its updates matched nothing, so the stage never moved and the worker looped; preview checked, 0 stray records).
  - `bank_view.build(paper, rs, bs, ps, gone)` lifted out of `view()`, same code.
- 1C.4b `tejas/abhyaas.py`:
  - collections `tejas_abhyaas_runs` / `_reals` / `_pairs`; claim `tejas_yaad_settings {_id:'abhyaas', active}`, atomic, so one run at a time
  - shifts = published JEE Main `pyq`/`shift` sets, never TEST
  - `plan()`: questions, left_out (own cards), reads, low = reads + 3n, high = reads + 7n
  - pool = the subject's cards, not gone, `locations.set_id != shift`, eligible before today (IST); the real side comes from the own card's Yaad reading + `full()`
  - worker: lease 'abhyaas', reads the own unread cards first; Paused/provider stops write a note and leave it running
  - `YR.RUN` contextvar counts the run's calls; `end()` stores seconds; `hide()` refuses while running; stop = 'stopped'
- Doors (bank_api, owner): GET /abhyaas, GET /abhyaas/plan/{set}, POST /abhyaas/{set}/start (409 when Yaad lacks the shift's questions), GET /abhyaas/run/{rid}, PUT /abhyaas/run/{rid}/hidden, POST /abhyaas/run/{rid}/stop.
- Fixed beside it: `bank_publish` for a paper Matched does not have gave 500, now 404.
- 1C.4c: `jobs.maintain` fenced `abhyaas.resume()` (only an active run; never starts or restarts a stopped one).
- Test `tests/abhyaas1c4.py` 32/32. Neighbours: bank327 29, bank_resume1b3 11, yaad_limit1c2 26, yaad_cost1c1 17, yaad_night1b4 19, integrity176 32.
- 1C.5 frontend: `MatchedAbhyaas.js` (new tab 'abhyaas' in MatchedHome; `Marks` exported from MatchedBank), CSS `.abh-pick` (border-box: it was 7 px too wide at 340) and `.abh-near`.
- Browser: `tests/abh_bridge1c5.py` (port 8807) + `tests/ui_abh1c5.py` via `tests/runners/abh_ui1c5.sh`: 47/47 at desk / 390 / 340. Screenshots /app/.screenshots/ui1c5/.

## 1D.1 Fast "Poora database" list: DONE (4 Dec)
- `bank_match.summaries` = `tejas_bank_summaries`; `touched(*papers)` does `$inc ver` (from `run_real`, now a try/finally wrapper over `_run_real`, and `queue()` for the changed papers).
- `bank_view.view` saves `{summary, built: ver read before building, yaad_read: read-card count, at}`.
- `bank_api.bank_list` builds a shift again only if:
  - its summary is missing, or `built != ver`
  - it is older than the latest of Yaad `synced_at`, `limits_at` (now written by the limits door) or Matched settings `updated_at`
  - its read count moved, or the Yaad read-card count moved
- Opening a shift always builds it.
- Test `tests/bank_list1d1.py` 23/23. Neighbours: bank327 29, abhyaas1c4 32, bank_resume1b3 11, yaad_limit1c2 26, yaad_cost1c1 17.

## 1D.2 One "today" for High Chance AI pages: DONE (4 Dec)
- `hc_ai_read.today()` uses India time. `_day()` marks the row `tz: 'IST'`. The first Indian row takes over the same-UTC-date old row's pages (so between 00:00 and 05:30 IST it is yesterday's UTC row): no double allowance. Later days start at 0.
- `take_page` and `give_page` use `_day()`; `hc_switch.ai_pages_view` uses `_day()`.
- Test `tests/hc_day1d2.py` 14/14 (fixed clock). hc_fix328 / hc_whole322 now use `R.today()`: 15/15, 17/17.

## 1D.3 Old checks settled: DONE (4 Dec)
- `get_ready_iso189` "pskip set built :: held": cause found. Its PDF has Q2 with 2 printed options and the test fixed all three as 2-option MCQs. The later four-option rule (book_cutter: "Chaar option hone chahiye") keeps that mock held. Not a Get Ready defect.
  - Test corrected: ABCD for every question, and Q2's missing C/D typed via `option_texts`.
  - Then two masked pack checks were out of date as well:
    - the pack now renders via `media._one` (its own `render_crop`, still leaving out a failing picture), so the test also patches `media.render_crop`
    - missing source files now give the designed 503 `vault_unavailable` (the app retries) instead of an empty 200
  - Now 15/15. Get Ready code unchanged.
- `ui_choice229`: "today 0 / 5" and "2 / 5" became "Roz ki koi had nahi" and "Aaj 2 paper bane" (the owner removed the daily limit, 30 Nov / 1 Dec).


## 1E.2 End of Phase 1: DONE (4 Dec)
- `tests/runners/reg1e.sh` (app_pack328 now before bank327, so app sample 34 stays): every backend suite passes; browser walks 47 / 67 / 42 / 35 / 30 / 46 / 65 / 63 at desk / 390 / 340.
- Independent review: 3 findings, all fixed in `tejas/abhyaas.py` + 2 screens:
  - a start that broke after taking the one-run lock left it stuck: now the run is marked failed and the lock freed (missing card -> clear 409)
  - a run started right after "Roko" waited for the 15-minute upkeep: the old worker now starts it when it ends
  - small: the Abhyaas result reloads every 15 s while running; Yaad's cost line says "sirf padhne ke (shift milaane ke calls alag, isi seema se)"
- Review suite `tests/abhyaas_adv_t1_1e.py` 18/18 (added to reg1e); abhyaas1c4 32/32; bank327 29/29 (34 samples); abh_ui1c5 47/47.
- Readiness check (read-only): five pre-existing items (integrity.py 208/223 hard deletes after archiving, cohorts.py 93 one-time staff cleanup, TTL on tejas_events / tejas_analysis). Not from this phase and live since 14 Nov; left for the owner.
- 1E.1 (first live Physics PDF 300/300/300) waits for the owner's upload after publish.
