# Phase 6–8: Solution button during a JEE Main paper (website + server). Built 4 Dec 2026, preview only

## Server (additive: one new attempt field `live_solution`; nothing old changes meaning)
- `backend/tejas/solution_rules.py`: pure rules.
  - Kinds and switches: `tejas_solution_settings`, doc `jee-main`, off|test|all, 5 s cache.
  - `kind_of`: JEE Main only. Never AITS, TEST copies, live, competition, bonus papers or other exams.
  - Timing math (`opening`, `closing`), `REFUSE` codes with Hinglish sentences.
  - `block()` builds the `solution` block. `guard_save` is the answer-save lock. `seen()` gives the result marks. `log_open` writes `tejas_solution_opens`.
- `backend/tejas/solution_live.py`: the doors.
  - `GET /api/attempts/{id}/solution` (state), `POST /api/attempts/{id}/solution/open {question_id, request_key}`, `POST …/solution/close {question_id}`.
  - `GET /api/attempts/{id}/solution/{qid}`: content, only while that sheet is open (owner preview always).
  - Owner: `GET /api/admin/solution`, `PUT /api/admin/solution/switches {switches, expected_revision}` (audited as "Solution switches").
- Hooks:
  - `attempts.py`:
    - GET attempt carries the `solution` block and the settled deadline.
    - Submit `{auto: true}` is refused with `not_yet_ended` while time remains. So is a flagless old-phone submit at an earlier end time (`live_solution.past_deadlines`).
    - Results carry `solution_seen` and, per question, `solution_seen_in_test` / `solution_seen_seconds`.
    - The solution picture route opens only for the open sheet.
    - Visit returns `deadline` and `server_now`.
    - **A Mistake retry drops `live_solution`.** Before the 4 Dec fix, a retry copied the parent's locks.
  - `answers.py`: the lock guard sits inside the same atomic write, and the save receipt carries `deadline`.
  - `attempt_status.py`: `solution_open` in the light status poll.
  - `server.py` / `contracts.py`: dict refusals become `error.code`, `error.message` and the extra fields.
  - Also: `request_contracts.py` (`auto`), `route_contracts.py`, `db.py` (2 indexes).
- Rules (from the approved plan, Phase 6 point 7 and the Assumptions):
  - Each question gets **one** sheet, up to 10 minutes. A closed sheet never reopens in the test: `already_seen`, button "Solution result mein milega".
  - There is no confirm box. The rules are shown on Get Ready.
- Clock:
  - Open: sheet = min(10 min − already used on that question, total left). End time = sheet end + paper time left (the paper clock stops).
  - Close: end time = close time + paper time left at open.
  - Total = 5 h − the paper's minutes. If the sheet ends with the total, end time = sheet end, and today's expiry submits the paper.
  - Untimed (Mistake retry): no clock, lock only.
  - Switch Off: an open sheet closes at the next read, and its time is given back (logged with why `switch_off`).
- Tests: `backend/tests/solution326.py` **47/47** (isolated DB, kept).

## Website
- Player files:
  - `frontend/src/components/player/SolutionButton.js`: states Solution / Internet chahiye / Solution result mein milega / Solution nahi; no confirm.
  - `SolutionSheet.js`: a **portal on document.body**, because inside the player it was painted under the page.
  - `SolutionRuleCard.js`, `solution.css`.
  - `useAttempt.js`: `solution(action, qid)`, `serverNow`, frozen edits.
  - `Player.js`: the button; the stopped clock "Ruki hai"; the locked note; options dimmed and Clear off on a locked question; after the 10-minute auto-close it moves to the next question (on the last one, the navigator opens).
  - `GetReady.js`: the rule card. `lib/api.js`: `err.code`, `err.info`.
- Result: `Results.js` + `SolutionNavigator.js` add the "Solution dekha" badge, the `solution-seen` filter and the summary note (under `?view=solutions`).
- Owner page: `features/admin/AdminSolution.js` (Super Admin › Solution button).
- Mere High Chance mocks: `components/highchance/HcMine.js` on /high-chance, behind the chapter-wise switch (like `hc_mine.py`).
- Browser: `tests/ui_sol328.py` on bridge `tests/sol_bridge328.py` (127.0.0.1:8806), runner `tests/runners/sol_ui328.sh`, result **67/67**.
  Desk, 390 and 340 px. It also covers the owner's Yaad / Poora database tabs, High Chance "Theek karo" fill and AI pages a day.

## App pack
- `docs/app_reply_v7/WEBSITE_REPLY_V7.md`: routes, fields, every refusal, timing, release order.
- `samples/01–34`: real JSON, made by `tests/app_pack328.py` (01–33) and `tests/bank327.py` (34).
- `screens/`: website screenshots. `MESSAGE_FOR_APP.md`: the owner's paste-ready message.

## Also built 4 Dec (High Chance, Phase 5A points 6 and 7)
- `tejas/hc_fix.py`: `POST /api/admin/high-chance/{exam}/held/{hid}/fix {answer, chapter, expected_revision}`.
  - It cuts from the same original PDF, adds the question to the list once, and marks the held row fixed. Nothing is deleted.
  - Held rows from before 4 Dec have no type/options and say "PDF dobara daalne par".
- `tejas/hc_switch.py`: `PUT /{exam}/ai-pages {pages 1–5000}` and `ai_pages()`, default 600. `hc_whole.step` uses it.
- UI: `components/highchance/HcFixRow.js`, and the AI pages row in `HcSwitch.js`.
- Test: `tests/hc_fix328.py` **14/14**.
