# Phase 1, pockets 1-4: how the app works today (read from the code, 2 Dec 2026)
Read only. This is the map later phases join at. Files: `frontend/app/attempt/[id].tsx` (the player screen),
`frontend/src/useAttempt.ts` (clock, saves, submit), `frontend/src/analysis/timeCapture.ts` (time on each question).

## 1. Joining points in the player
| Part | Where | Today |
|---|---|---|
| Clock | `useAttempt.ts` `syncClock`, `secondsLeft`, timer effect | Counts on the website's clock: `server_now` is anchored to the phone's monotonic clock when the paper opens (`load`), after every accepted save and after Begin. `deadline` is read when the paper is read: on open, on return from the background, on "View server version", after a refused question-open, after a refused save (pocket 8 below). |
| 00:00 | timer effect `tick` / `seal` | Random 0-10 s wait, then (Phase 1) one read of the paper. Website end time still ahead: no submit, the clock runs on. Over: drain the pending answers, submit, open the result. Offline or busy: retry 5 s, 10 s, 20 s, 30 s (+0-5 s spread, Retry-After honoured). |
| Save | `edit` → `flush` (350 ms after a change) | `PUT /attempts/{id}/answers/{qid}` with `value`, `marked`, `confidence`, `revision`, `request_id` and the time record (`timeline`). Acknowledged per request id. |
| Question open | `visit` | `POST /attempts/{id}/visit` once per question. 409 → paper read again. |
| "Another device" box | player `player-conflict` | Buttons "View server version" (read again) and "Discard my drafts". While it shows, nothing can be edited. |
| Get-ready minute | `GetReady.tsx`, `begin` | Shown while `ready_until` is ahead. `POST /attempts/{id}/begin` returns `ready_until`, `deadline`, `server_now`. |
| Bonus lock | player `lockedMain`, `enterBonus` | `POST /attempts/{id}/bonus`. Main answers are locked through the one `disabled` rule. |
| One "closed" rule | player `disabled = timeUp \|\| conflict \|\| lockedMain` | Turns off options, number box, Clear, the top star and the lower Mark button together. |
| "How sure?" | player `player-confidence` | NOT under `disabled`. Hidden only when `confidence_observations[q]` exists. With an answer, a tap saves at once. |
| Card head row | player `styles.qHead` | Left: "Q n of N", tags (SINGLE CORRECT / NUMERICAL, BONUS, +4 · −1). Right: three round buttons `player-prev-button`, `player-star-button`, `player-zoom-button`. No room for a fourth at 340 wide. |
| Mark for review | `player-star-button` (top), `player-mark-button` (dock) | Two places, same save. |
| Android back | player `BackHandler` | Always opens "Leave this attempt?" (`player-exit-sheet`), even with another sheet open. |
| Palette | `PaletteGrid` in a sheet; side panel at ≥ 900 wide | Colours from `PlayerParts.tsx`. |

### Papers that open straight in the player (no start page)
Resume from: Home's Continue card, My Tests cards, a catalogue's Resume and history rows, Shift, Score 200 track
pages, Series days, Test Pass, Misfire website mocks, PYQ (active), Live (resumable). "Galtiyan dobara" on a result
(`POST /attempts/{id}/retry`, untimed) opens its new paper straight. New papers from Student Choice, Random and High
Chance go through the start page `/set/{id}` (`get_ready: true`).

## 2. Where an end time is read or shown
- Website papers: only the player (`useAttempt.ts`). The start page shows rules text, not a time. My Tests and Live
  show no website end time.
- Misfire offline mocks: their own end time on the phone (`src/misfire/mock/*`), never the website's. Untouched.

## 3. What the app does today when the website says no
| Door | Refused | Today |
|---|---|---|
| Save | 409 | Paper read again. Same answer already there: draft cleared. Otherwise "another device" box. Phone clock at 00:00: no read, the submit step takes over. (Phase 1: website's end time taken; over on the website's clock: no box.) |
| Save | offline / 408 / 429 / 5xx | Kept on the phone, retried with growing pauses (1.5 s in the last minute). "Safe on phone". |
| Save | other 4xx | Website's sentence shown, kept on the phone. |
| Question open | 409 | Paper read again. Other errors ignored. |
| Manual submit | any | Sentence in the submit sheet; answers stay on the phone. |
| Auto submit | refused (not network) | One read: completed → result; else the sentence. |
| Begin | any | Sentence on the get-ready screen, try again. |
| Bonus | any | Sentence in the player. |

## 4. Parts later phases reuse
- **Time on a question:** `timeCapture.ts` records when a question is on screen (`show`), answer changes and marks, on
  the website's clock. It rides on the answer save, the submit, or `POST /attempts/{id}/timeline` (100+ events).
- **Result's solution part:** `app/result/[id].tsx` `Solutions()`: subject tabs, filters, question rail, the solution
  card (question, pictures, written solution), `AiSolution` (`GET /attempts/{id}/ai-solutions`) and
  `POST /attempts/{id}/questions/{qid}/solution-open`.
- **High Chance today:** `src/highchance/` (`JeeMainPage`, `HighChanceButton`, `api`, `parts`, `ticks`) and
  `app/high-chance/[subject].tsx`. A made paper opens through `/set/{id}`.

## Phase 1 safety, done (pockets 5-9)
- **5:** before every automatic submit the paper is read once more. Submit only if the website's end time has passed.
- **6:** a new end time reaching the phone by any road stops a submit try on its way (checked after every step).
- **7:** returning from the background cannot submit on the old time: every automatic submit starts with that fresh read.
- **8:** a refused save's re-read now takes the end time and the website's clock.
- **9:** no read (offline or busy): no submit, try again later, answers stay on the phone.
- Unclear answer (no end time or no clock in the read): the app does what it did before.
- Refused outright at that read (401/403/404): nothing clear, the submit goes as before.
- Check: `tests/phase1_time_check.py` (made-up paper inside the check, TEST 9000004282, nothing written): 29/29. Independent check (iteration 184): 85/86, the one fail is an older start-page label.
