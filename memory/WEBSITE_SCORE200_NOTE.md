# Score 200 · Bloodline and Wing Fire — what the app needs from jeelive.ai (1 Dec 2026, v2)

> **v3 (1 Dec 2026, after the website's pack `handoff/website_to_app/05_SCORE200_CONNECTION.md`, GitHub
> abhishekpushp07-debug/Jeemains.ai main fe3b43f):** the app now reads the website's own names, not the ones below.
> List: `GET /score200/{series}` → `live`, `weightage_on`, `server_now`, `rules`, `phases[].mocks[]` (`mock`, `open`,
> `paper_id`, `mine` = `attempt_id` / `status` / `deadline` / `best`), `weightage[]` (`paper_id`, `mock`, `number`,
> `mine`). Row rule = the website's rowState: Resume while `active` and `deadline > server_now` (time left =
> `deadline − server_now`), Result when `completed` (or `active` past its deadline, score = `best`/300), else Start;
> `open:false` = Coming soon. Create: `POST /score200/{series}/weightage {request_key, mock}` → `paper_id`; 409 / 422
> messages shown word for word. Papers: `test_kind "score200"` (kept out of the Dream meter), `render_mode "source"`
> with `pieces` from `c_refs` (question + A–D), solution pictures from `s_refs` — the existing player and result
> screens. Sections 1–3 below are the earlier proposal, kept for history.

The app is ready. Home's old BITSAT tile is SCORE 200 → WingFire (Fly to 200) and Bloodline (Push to 160) → Mock 1 …
Mock 24 in six phases, plus "Create … mock" (weightage paper). Every mock shows "Coming soon" until the website
answers the door below; the day it does, the mocks open by themselves on every phone (no app update).

The website owns the questions and everything about a paper: the released banks, crops, keys, worked solutions, the
24 published forms, every weightage paper, the attempt, the 180-minute clock, grading and the result. The app lists,
asks, opens and shows, through the paper / attempt / result doors every paper already uses.

Checked on the app side with the owner's files: both PDFs have the same layout (3,680 pages; index p.1-56, questions
p.57-1856 one per page, answer key p.1857-1880 one page per mock, worked solutions p.1881+). Answer keys of Mock 01
(P 1-5 and 21-25) match the PDF in both banks (Bloodline workbook, Wing Fire text). Numerical keys include negatives
(Bloodline 22, Wing Fire 20) and zero (4, 5): the app's numerical box takes −, + and 0.

## 1. The list door, one per track (as the signed-in student)

`GET /api/score200/{track}`, `track` = `bloodline` | `wingfire`, the student's own session, envelope
`{data, error, meta}`. 404 / 405 = not built yet (the app shows "Coming soon").

```json
{
  "open": true,
  "mocks": [
    { "n": 1, "set_id": "b1c2…", "attempt": { "id": "9f0e…", "status": "submitted", "score": 168, "maximum": 300, "result_available": true } },
    { "n": 2, "set_id": "c7d8…", "attempt": { "id": "1a2b…", "status": "in_progress", "remaining_seconds": 4325 } },
    { "n": 3, "set_id": "d9e0…", "attempt": null }
  ],
  "generated": { "open": false },
  "fresh": [ { "set_id": "e1f2…", "reference_mock": 7, "attempt": null } ]
}
```

- `open` false (or no door) = all "Coming soon". `mocks`: one row per LIVE published mock, `n` 1-24 (= Mock ID;
  `mock_no` / `paper_id` are read too). A mock without a row stays "Coming soon".
- `attempt` = this student's latest attempt of that paper, or null. `status`: `in_progress` → Resume (with
  `remaining_seconds`); `submitted` / `completed` / `expired` → Result; `score` / `maximum` shown only with
  `result_available: true`. `id` opens the existing attempt and result doors.
- `generated.open` = the weightage-paper switch (Off at the start: the card is hidden). `fresh` = the student's own
  weightage papers, newest first, 20 at most.
- IDs: letters, digits, `-`, `_`, up to 64.
- The six phase names (Accuracy baseline … Readiness check, Mocks 01-04 … 21-24) are drawn by the app; send nothing.

## 2. Create a mock (weightage paper)

`POST /api/score200/{track}/papers` `{ "request_key": "<uuid>", "reference_mock": 1-24 }` → `{ "set_id": "…" }`.
The same `request_key` on a retry returns the same paper. When no valid paper can be made, answer 409 / 422 with
`error.message` written for the student (e.g. "Is recipe ke liye abhi itne naye sawaal nahi bache. Doosra mock
chuno."): the app shows it word for word. No daily limit. Never relabel the reference as a new paper.

## 3. Each paper (existing paper doors, nothing new)

- `exam: "jee-main"`, `test_kind: "score200"` (the app keeps these papers out of the Dream College meter until Phase
  3; no rank: send none). 75 questions, Physics 1-25, Chemistry 26-50, Mathematics 51-75, each 20 single-correct then 5
  numerical (`type: "integer"`). 180 minutes, `+4 / −1 / 0` in both sections.
- Questions as cut pieces, the format the app already draws: `pieces: [{part: "q", w, h}, {part: "A", w, h}, …]`,
  sizes in PDF points, picture files at 2 px per point. One question block (511 × 216 pt, the bordered box only: never
  the ID / score / level / share lines above it) and one block per option (511 × 86.4 pt). Numerical: the question
  block only. `accessible_text` = the literal stem (for screen readers). The text-size button and sideways scroll
  already give the readable zoom.
- Each question's bank ID (`BL-07-31`) as `bank_id`: never shown; the owner's page checks papers by it.
- Solution after submit: the PDF's nine parts in order (Concept, Given / required, the numbered steps, Check, Answer,
  Insight, Useful shortcut, Common mistakes, Exam route / attempt advice) as `solution` text (each heading on its own
  line, maths in `$…$`) and/or solution pictures; the app shows both. The answer key as today (`answer` /
  `accepted_answers`; numerical keys as signed integer strings, "0" allowed).
- Tags as today (`topic` = Primary chapter, `subtopic` = Primary topic, `concept` = Primary subtopic, `type`, `skill` =
  Cognitive skill, `source` = "Bloodline" / "Wing Fire"; 40 characters each).

## 4. What the app server already knows

`backend/score200_dna` (from the owner's workbook and text; no stems, keys or solutions) and the owner's page
`/api/owner/score200` ("Check a paper": paste 75 bank IDs):

| | Bloodline | Wing Fire |
|---|---|---|
| Questions / distinct / released | 1,800 / 1,800 / 1,800 | 1,800 / 1,800 / 1,800 |
| Per subject · MCQ · numerical | 600 each · 1,440 · 360 | 600 each · 1,440 · 360 |
| Figures supplied · credited | 599 · 576 | 597 · 576 |
| Bands | [40,50) 1,260 · [50,60] 540 | (55,65) 540 · [65,80) 900 · [80,85] 360 |
| Published forms keeping every rule | 24 / 24 | 24 / 24 |
