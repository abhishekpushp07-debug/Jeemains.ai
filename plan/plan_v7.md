# Plan v7 — the website's pack (docs/app_reply_v7, copied to plan/website_pack_v7) into the app (4 Dec 2026)

Checked live (TEST …4282, read-only): the Solution doors answer on jeelive.ai (`solution` block on `GET /attempts/{id}`,
`/attempts/{id}/status`, `/attempts/{id}/solution`, `solution_seen` in results); every switch Off (`reason: switch_off`).
High Chance chapter-wise doors answer and are open for this TEST account.

Rules for every pocket: read first; 1-3 files; new work in new small files; the player, save, clock and submit change only at
their joining points; nothing shows unless the website says so (`solution.offered`, `chapterwise/open`, new Matched fields);
TEST accounts only; nothing deleted; after each pocket its own check + all old checks; stop on any fail.

## A. Solution during a paper (first: it needs the Play Store build before "Everyone")
1. Reader of the `solution` block + refusal codes (pure code, checked on samples 01, 02, 07-17, 21, 22).
2. Submit: 00:00 sends `{"auto": true}` and reads the light `/status` first; 409 `not_yet_ended` → clock to its deadline, paper
   continues. The student's Submit sends `{"manual": true}`. (Phase 1 safety stays.)
3. Save refusals: `answer_locked` / `solution_open` show the website's sentence and keep the screen — never the "doosre device" box.
4. Get Ready: the website's rule lines when `offered`.
5. The button (own row just above the question card, right side) and its states: Solution / dimmed / Internet chahiye /
   Solution result mein milega / Solution nahi.
6. Open: pending answers saved first → open (request key) → full-screen sheet: stopped paper clock, sheet countdown, the
   result's solution part (key, written, pictures, AI).
7. Close and 10-minute end: close door, new deadline; at `until` → next question, last question → palette. Android back = Close.
8. Locked question: answer read-only, Clear off, "How sure?" hidden, both Mark for review working.
9. Restart / back from background with a sheet open (`open` non-null) → the sheet comes back.
10. Result: "Solution dekha" mark, count, filter.
11. Checks: browser-played from the 34 samples, then on the TEST phones once the owner sets the switches to "Test accounts".

## B. High Chance chapter-wise (only when `chapterwise/open` is true; Random mock unchanged)
1. Reader + gate. 2. Chapter-wise screen: ticks, search, "Sab chuno", MCQ / numerical counts. 3. Weightage (total or per
subject, "Zyada ×2") or Khud chuno (≤ 75) → review → "Haan, mock banao" (request key + expected; 409 → fresh review).
4. Mere mocks screen (#number, kind, Start / Resume / Result, made / taken / best; includes made-but-not-started mocks) +
coverage line "48% list dekh li". The "Mere High chance mocks" line opens it when open, My Tests as today when not.

## C. Matched whole database (no real shift yet: last)
1. Our server passes `headline` and the new per-match fields (`question_key, rung, tag, score, locations`); old phones ignore them.
2. `headline` in place of the AITS sentence. 3. The match's tag chip (Twin, Same concept…). 4. "Yeh sawaal yahan bhi hai" list.

## Owner's part
- Set Solution switches and High Chance chapter-wise to "Test accounts" for 9000004281 / 9000004282 (chapter-wise also needs
  "Aage ke AITS" on the account).
- After A: Publish + Android build, check on your phone, Play Store, then "Everyone".
