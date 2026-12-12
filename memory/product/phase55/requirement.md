# Phase 55 · The All India NEET series, end to end (covers old Phases 55–61) · G6 part 1 of 2

Phase version: phase-55
Context: `../overview.md` › "Lean re-plan"; checklist: `../plan/G06_G07.md` › Phases 55–61 (pocket lists used as the checklist only).

G5 is closed:
- Builder iterations 401–404.
- Orchestrator gate check: `/app/e1_test_reports/iteration_6.json`, whose bugs were fixed, then retest `iteration_7.json` with 10 passed, 0 failed.
- Routes are 495 / 538.
- One LOCAL `site_url` = `https://neetlive.ai` for public identity (the domain's DNS is still pending with the owner).

What Phase 30 delivered:
- One per-exam series constant: `/series/all-india-neet`, id `all-india-neet-2026-27`, API `/api/series/all-india-neet/*`, with old addresses redirecting.
- Placeholder dates (1 Feb 2027, 50 days) in LOCAL. The series is hidden with "coming soon", and "TBC" shows if it's set Live before the dates are confirmed.
- Master refuses date edits, so hub, streak and insights never disagree.

## Overall goal
The series machinery JeeLive already has works fully on NEET, with 180-minute papers. The only genuinely new piece is **an owner date editor with one source of truth**.

Series admin:
- under Master › NEET UG › All India Test Series
- days list, per-day date, open 00:01 IST and close 23:59 IST
- last start = close − 180 min (20:59), computed; a last start that runs past close is refused
- a paper per day
- owner preview of a day
- after the series starts, edits are allowed on future days only
- an edit audit (who, when)
- the Home banner owned by NEET UG

The live window rule (`live_window.py`, unchanged logic):
- every starter keeps the full 180 minutes; a start just before close still gets full time
- a start after the last start is refused kindly; before opening, a countdown shows
- results open at once; late attempts are marked practice
- the cron finishes expired attempts
- IST throughout, with UTC stored and clock skew handled

Series pages:
- the hub and start pop-up
- results, rank join and the leaderboard
- streak, /my-days and insights
- the rank journey, display name and share
- the test pass "Aage ke AITS", in NEET words

## New piece: owner date editor (decision)
- Replace Phase 30's "Master refuses date edits" with a date editor that writes ONE source of truth: a DB-backed series schedule, seeded from the LOCAL placeholders. Hub, streak, /my-days, insights, banner and leaderboard all read only that source. Back it with a test that changes a date and finds every surface agreeing.
- **Placeholders stay marked:** they show "TBC" until the owner saves real dates. The first save clears TBC.
- **After the series starts:** only future days can be edited. Past days and today are locked, with a reason.
- **Audit:** every edit is recorded (who, when, old → new).

## Scale pockets (kept from the plan, measured, preview only)
- The window-state API p95, with the window state cached publicly (no personal data).
- A rush simulation: 1,000 starts in the first minute on preview, with no lost start. Record it as a Phase 91 capacity note. Never claim 10M from this.

## How to run it
Do it in three halves, each with a clean save point and gate note:
- **55a:** admin and the date editor.
- **55b:** the window rule and the rush.
- **55c:** hub through test pass, the walk at 340 px, 390 px and laptop in light and dark, guards, and the independent test.

Use a 3-day TEST series fixture on isolated databases. The preview series stays hidden after the phase, with placeholders untouched unless a TEST copy is used. Also fix the small host-ledger row `scripts/neetlive/brand_name.py:13`: explain or clean it so `test_p6_hosts_isolated` is green.

Same rules as before: guards green (G3–G5 proofs, `board_basis_iso54`, `site_url_iso54`), routes ≥ 495 / 538 with none removed, speed ≤ +5% (interleaved), Hinglish labels unchanged, TEST data only. Refresh the in-progress fixtures with `seed_preview_g5.py` before walks.

## Functional requirements
- REQ-368 [always] The series admin shall support the days list, per-day dates, open and close times, the computed last start (with over-close refused), a paper per day, owner preview, future-only edits after the start, and an edit audit.
- REQ-369 [event] When the owner saves a date, every series surface shall reflect it from one source of truth, and placeholder TBC marks shall clear.
- REQ-370 [always] The live window rule shall hold for every case listed, in IST.
- REQ-371 [always] The window state shall be cached publicly with no personal data, with its p95 measured. A 1,000-start rush shall lose no start.
- REQ-372 [always] The hub, start pop-up, results, rank join, leaderboard, streak, /my-days, insights, rank journey, display name, share and test pass shall all work on NEET with 180-minute papers.
- REQ-373 [always] The isolated series suites shall pass, and the walk shall be clean. `test_p6_hosts_isolated` shall be green. Guards green. Routes ≥ 495 / 538. Speed ≤ +5%.

## Journeys
- id: JRN-342
  steps: As owner, on a TEST series copy, set 3 days with dates; try a last start past close; preview day 1; change day 3's date; open the audit.
  expected: The last start is computed as 20:59 and the over-close one is refused. The preview works. Every surface shows the new day-3 date, and TBC is cleared. The audit lists the edit.
- id: JRN-343
  steps: Start the TEST series; try editing day 1 (today) and day 3 (future).
  expected: Day 1 is locked with a reason. Day 3 can be edited.
- id: JRN-344
  steps: As TEST students, start before open, inside the window, just before close, and after the last start; finish one after the day ends.
  expected: Countdown, full 180 minutes, full 180 minutes, and a kind refusal respectively. The late attempt is marked practice. The cron finishes expired attempts.
- id: JRN-345
  steps: Measure the window-state p95; simulate 1,000 starts in the first minute.
  expected: p95 recorded, the response cached publicly with no personal data, and 0 lost starts.
- id: JRN-346
  steps: A TEST student opens the hub, uses the start pop-up, takes day 1, sees the result, rank join and leaderboard, then streak, /my-days, insights, rank journey, display name, share and the test pass, at 340 px, 390 px and laptop, light and dark.
  expected: Everything works on NEET (180 minutes, 720 marks). No JEE words, no sideways scroll, no console errors.
- id: JRN-347
  steps: Day 2 is missed and day 3 taken.
  expected: The streak and /my-days reflect the gap correctly.
- id: JRN-348
  steps: Run the isolated suites, `test_p6_hosts_isolated` and every guard; count routes; run the speed comparison.
  expected: Green. Routes ≥ 495 / 538. Speed ≤ +5%.
