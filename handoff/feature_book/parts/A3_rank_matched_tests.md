# Part 13 — Rank (JEE Advanced + WBJEE), Matched mocks, My Tests sections, Rapid Fire's start (new in version 8)

*The same text as the website note `JEELIVE_Rank_Matched_MyTests_Handoff.md`.* Original title: JEELIVE.AI: Rank (JEE Advanced + WBJEE), Matched mocks, My Tests sections and Rapid Fire's start — what the website gets and what it must build (30 Nov 2026)

## Owner ke liye, chhote mein (Hinglish)

- **Rank mein do naye exam: JEE Advanced aur WBJEE.** Paanchon tools mein (Rank predictor, Cut off, Target marks, College predictor, College compare) ab JEE Main, BITSAT, COMEDK ke saath **JEE Adv** aur **WBJEE** bhi hain. Saara data **2026 ki official counselling** se hai: JoSAA 2026 ke IIT (aur IISc) seats Round 1–5, aur WBJEEB 2026 counselling Round 1–3, **har college aur har branch**, har seat type, quota aur category. Student apni category, PwD, gender (JEE Adv) ya West Bengal domicile + TFW (WBJEE) chunta hai, bilkul JEE Main jaisa.
- JEE Advanced mein marks se rank **official JEE (Advanced) 2026 report** se aata hai. WBJEE ka marks-rank board publish nahi karta, isliye wahan COMEDK jaisa **3 public analyses** ki range dikhti hai; rank card ka GMR daalo to wahi chalta hai.
- **Website ko yeh hisaab khud nahi banana.** Saara kaam app ke server par hai; website par dikhana ho to wahi routes call karne hain (13.1). Data files aur unhe dobara banane ke scripts app project mein hain.
- **Matched page par 2 tab: Shifts | Mocks.** Mock = kai shifts ke matched sawaal ek paper mein, **zyada se zyada 75 sawaal, har subject se 25**. Website ko apni Matched list mein `mocks` bhejna hai aur har mock ka ek asli paper banana hai (13.2). Jab tak website nahi bhejti, Mocks tab mein "jald aayenge" dikhta hai.
- **My Tests:** har test apne section ke hisaab se alag (Chapter-wise, PYQ, AITS, Student Choice, High chance, Matched, Shift paper, Misfire Mock…) chhaanta ja sakta hai, aur har section ke page par "Mere … papers" ki line hai jo seedha uske results aur analysis kholti hai. Website ko bas har row par sahi `test_kind` bhejna hai (13.3).
- **Rapid Fire:** match shuru hote hi (entry effects ke baad) ab "FIGHT!" ki jagah **"PEN DOWN · & fight with logic and memory"** aata hai. Website ko kuch nahi karna (13.4).
- **Chapter ke 150 naye sawaal:** aapka faisla yaad rakha hai (13.5); website kaise bhejegi, uske baad hi app mein kuch banega.
- Sab kuch **preview** par bana aur check hua hai. Students tak tab jaayega jab aap Publish karoge aur naya build install hoga.

## 0. Status, plainly

| What | App | Website |
|---|---|---|
| Rank: JEE Advanced + WBJEE in all five tools | Built, preview, checked | Nothing to compute. To show it on the website: call the routes in 13.1 |
| Matched: Shifts / Mocks tabs, mock cards, mock paper | Built, preview, checked with sample mocks (hidden) | Send `mocks` in the Matched list and make each mock's paper (13.2) |
| My Tests: a filter by kind of paper, "Mere papers" lines in the sections, more pages | Built, preview, checked | Send `test_kind` on every row (13.3); optional: honour `kind=` |
| Rapid Fire: the words at the start of a match | Built, preview | Nothing (13.4) |
| Chapter questions (150 a chapter) | Decision saved, nothing built | Tell the app which of the two ways (13.5) |

## 13.1 Rank: JEE Advanced and WBJEE

### What the student gets

- **Rank predictor:** marks → every rank list the student is on. JEE Advanced: CRL, the category list (GEN-EWS, OBC-NCL, SC, ST) and CRL-PwD, read off the official report's tables (every 100th rank and its marks). WBJEE: the GMR range of three public analyses, each one shown. "Is score se colleges dekho" carries the marks into the College predictor.
- **College predictor:** marks or the rank card's rank (+ category / PwD rank for JEE Advanced, + JEE Main CRL for WBJEE's JEE(Main) seats) → the 50 college-branches in reach, Safe / Likely / Borderline, "Bas thoda sa door" ones with the marks still needed, a Govt / Private filter (WBJEE), a branch filter; any card opens that college's every branch round by round.
- **Cut off:** a college's every branch, or a branch's 100 most wanted college-branches, every round; a score is optional and adds the chance and the rounds the student is inside.
- **Target marks:** a college's every branch with the marks its 2026 closing rank needed, round by round.
- **College compare:** a third side "Adv · WBJEE": 2–3 colleges side by side (toughest branch, Computer Science, easiest branch, branches).

### Who may take which seat (decided on the app's server)

- **JEE Advanced (IIT + IISc, JoSAA 2026):** an Open seat is for everyone; a category seat only for that category (closing rank = that category's rank list); PwD seats only for PwD students (GEN-PwD on CRL-PwD; a category-PwD list is not printed in the report, so those seats need the student's category-PwD rank from the rank card); Female-only seats only for girls.
- **WBJEE (WBJEEB 2026):** Home State seats only for West Bengal domicile; All India seats for everyone; category seats (OBC, SC, ST, EWS) only for that category; TFW seats only for domicile students who say they are TFW-eligible; PwD seats only for PwD students. WBJEE seats close on the **GMR** (category seats too); **JEE(Main) seats close on the JEE Main CRL** and appear only when the student gives that rank. B.Arch is left out.

### The data (all official, in the app project)

| File | Built by | Source |
|---|---|---|
| `backend/rank_data/jee_adv_2026.json.gz` (24 institutes, 320 programs, 3,202 seat paths) | `backend/tools/rank_data/build_advanced.py fetch | build` | JoSAA 2026 OR/CR (IITs), Round 1–5; JoSAA 2025 final round (trend); JEE (Advanced) 2026 Joint Implementation Committee Report, sections 6.8–6.13 |
| `backend/rank_data/wbjee_2026.json.gz` (87 institutes, 535 programs, 1,876 seat paths) | `backend/tools/rank_data/build_wbjee.py fetch | build` | WBJEEB 2026 counselling OR/CR, Round 1–3; WBJEEB 2025 counselling, final round (trend); marks → GMR: CollegeDost 2026, CollegeDost 2025 trend table, CollegeDekho 2026 |

### The routes (open, no sign-in; production after the owner's next Publish: `https://jeelive-mobile.emergent.host/api`)

`{exam}` is `adv` or `wb`. Every POST takes the same body; fields an exam does not use are ignored.

| Route | Body adds | Answer |
|---|---|---|
| `GET /rank/x/{exam}/meta` | — | rounds, branch groups, Govt/Private kinds (WBJEE), categories, which fields the form shows, every college with its id, notes, sources |
| `POST /rank/x/{exam}/estimate` | `marks` | the rank card (`main`, `lines`), the 3 analyses (WBJEE) or each list's qualifying marks (JEE Advanced) |
| `POST /rank/x/{exam}/predict` | `branches`, `kind`, `page` (1–2) | `result`, 25 `items` a page (50 in all), `near` (5) |
| `POST /rank/x/{exam}/college` | `id` (score optional) | every branch on the student's best (or own) seat path, `cells` per round with `need` marks, `you` |
| `POST /rank/x/{exam}/branch` | `group` (score optional) | the 100 most wanted college-branches of that branch |
| `POST /rank/x/{exam}/compare` | `ids` (1–3) | per college: `toughest`, `cs`, `easiest`, `branches` |

The body: `marks` (JEE Adv −100…360, WBJEE −50…200), `rank` (CRL / GMR from the rank card; wins over marks), `cat_rank`, `pwd_rank` (JEE Advanced), `jee_rank` (WBJEE's JEE(Main) seats), `category` (JEE Adv: GEN, EWS, OBC-NCL, SC, ST; WBJEE: GEN, OBC, SC, ST, EWS), `female`, `pwd`, `home` (WBJEE domicile), `tfw`. A wrong value → 422 with one plain sentence; an unknown college or branch → 404.

Example (`POST /rank/x/adv/predict`, cut to one item):

```json
{"request": {"marks": 180, "category": "OBC-NCL", "female": true, "pwd": false, "branches": [], "page": 1},
 "answer": {"result": {"summary": "180 / 360 marks · OBC-NCL · Female", "main": {"label": "OBC-NCL rank", "range": [443, 459]},
   "lines": [{"label": "OBC-NCL rank", "range": [443, 459]}, {"label": "CRL", "range": [2351, 2451]}], "from_marks": true, "in_reach": 317, "total": 320},
  "page": 1, "pages": 2, "total": 50,
  "items": [{"id": 49, "inst": 3, "college": "IIT Delhi", "place": "New Delhi", "kind": "IIT", "branch": "Computer Science and Engineering", "degree": "5-yr dual",
    "group": "Computer Science", "close": 563, "round": "R5", "path": "OBC-NCL · Female-only", "rank_type": "OBC-NCL rank", "y25": 718, "tag": "safe"}],
  "near": [], "rounds": ["R1", "R2", "R3", "R4", "R5"], "trend_label": "JoSAA 2025 R6"}}
```

Example (`POST /rank/x/wb/college`, `{"id": 8, "rank": 900, "home": true}`, cut to one row):

```json
{"college": {"id": 8, "short": "Jadavpur University", "city": "Kolkata", "state": "West Bengal", "kind": "Govt"}, "rounds": ["R1", "R2", "R3"],
 "rows": [{"prog": 105, "branch": "Computer Science & Engineering", "group": "Computer Science", "path": "Home State · Open", "rank_type": "GMR",
   "cells": [{"open": 17, "close": 108, "in": false, "mine": 900, "hi": 950, "need": 175}, {"open": 110, "close": 137, "in": false, "mine": 900, "hi": 950, "need": 172},
             {"open": 141, "close": 161, "in": false, "mine": 900, "hi": 950, "need": 169}],
   "final": {"label": "R3", "close": 161}, "y25": 238, "need": 169, "tag": null, "first_in": null}],
 "total": 14, "trend_label": "WBJEE 2025 R2", "you": {"summary": "GMR 900 · General · WB domicile", "main": {"label": "GMR", "range": [900, 900]}}}
```

### What the website must build

Nothing to compute. If the website shows these tools, it calls the routes above (as it already does for the app server's Rank, Dream and Mission services) and keeps the same words: "estimate, guarantee nahi", the sources, and that WBJEE's marks → GMR is three public analyses. Dream College stays JEE Main / BITSAT / COMEDK (no change asked).

## 13.2 Matched: the Mocks tab

### What the student gets

The Matched page has two tabs, **Shifts | Mocks**, each with its count. A mock card shows its number, title, the shifts it was made from ("21 Jan S1 · 21 Jan S2 · 22 Jan S1"), each subject's questions, the questions, the minutes and the marks (+4 / −1). "Mock do" opens the website's ordinary paper page (`/set/<paper_id>`); a signed-out student is asked to make a free account first. A mock without a paper yet says "Is mock ka paper jald yahan khulega". Inside the paper and its solutions, every question of ours shows the JEE Main question it matched, with **its own** day and shift.

### The owner's rules

- A mock mixes **several shifts**; at most **75 questions**, at most **25 a subject** (Physics, Chemistry, Mathematics).
- Time, when the website does not send `minutes`: Physics 2.4, Chemistry 1.6, Mathematics 3.2 minutes a question, rounded up, **at most 180** (25 + 25 + 25 = exactly 180). Marking +4 / −1 / 0.
- A mock that breaks a rule is never shown. A mock the website stops listing is hidden here (`published: false`), never deleted.

### What the website sends: one more list in its Matched answer

The app's server already reads `GET {website}/api/matched` every two minutes (the `shifts` list). Add `mocks` to the same answer. A website that does not send `mocks` leaves the app's mocks as they are.

```json
{"shifts": [{"id": "2027-01-22-s1", "updated_at": 1800000000}],
 "mocks": [{"id": "matched-mock-2027-01", "number": 1, "title": "Matched Mock 1", "paper_id": "<the paper's id on jeelive.ai>",
            "shifts": ["2027-01-21-s1", "2027-01-21-s2", "2027-01-22-s1"],
            "counts": {"Physics": 25, "Chemistry": 25, "Mathematics": 25},
            "question_ids": ["<our question id>", "..."], "minutes": 180, "updated_at": 1800000000}]}
```

| Field | Rule |
|---|---|
| `id` | 6–80 of `A–Z a–z 0–9 _ -`; stays the same for the mock's life |
| `number`, `title` | optional; the title defaults to "Matched Mock <number>" |
| `paper_id` | the mock's ordinary paper on the website; `""` until it is made |
| `shifts` | the shift ids it was made from (`YYYY-MM-DD-sN`), the same ids as the shifts list |
| `counts` | questions a subject, each 0–25, total 1–75; only Physics, Chemistry, Mathematics |
| `question_ids` | our questions in the paper (the ones whose matched JEE question is shown under them) |
| `minutes` | optional; else the time rule above |
| `updated_at` | changes whenever the mock changes (the app re-reads only then) |

The paper itself: an ordinary paper of the website with `test_kind: "matched"` (so it never counts in the Dream College meter, and My Tests files it under Matched), the usual timer, result, analysis and solutions.

## 13.3 My Tests and each section's results

- My Tests (All exams / JEE Main / BITSAT / COMEDK; Completed / In progress / Saved) now also narrows by **kind of paper**: Sab, Chapter-wise, PYQ, AITS, Student Choice, High chance, Matched, Shift paper, Misfire Mock, Offline Misfire, and any new kind with its own word. "Aur tests dikhao" loads the next pages of the website's list.
- Student Choice, High chance (JEE Main page) and Matched (Mocks tab) each have a **"Mere … papers"** line that opens My Tests on Completed, narrowed to that kind, so the result and analysis are one tap away.
- **The website:** send `test_kind` on every row of `GET /my/tests` (and on the paper, attempt and result): `chapter`, `pyq`, `series`, `choice`, `high_chance`, `matched`, `shift`, `misfire`, `full`. A row without it is shown under "Baaki". Optional, later: honour `kind=<test_kind>` on `GET /my/tests` (checked on 29 Nov with a TEST account: `per_page` and `type` are ignored today, so the phone filters the pages it has).

## 13.4 Rapid Fire: the start of a match

After the entry effects, the arena now says **"PEN DOWN"** with **"& fight with logic and memory"** under it, where it said "FIGHT!". Same moment, same timing, nothing else changed. The browser Rapid Fire is the app server's own, so it changes with the next Publish. **Nothing for the website.**

## 13.5 Chapter questions: the owner's decision (saved for later)

For the 150 new questions a chapter: best, every question goes into **its own chapter**. Only if the website cannot do that well: three groups of 50, named like **"Organic mix 1", "Organic mix 2", "Organic mix 3"**. The final shape depends on what the website can send: **tell the app project which way, and the names**. Either way each is an ordinary chapter-wise paper (`test_kind: "chapter"`), so the app shows it with no change.

## 13.6 Checked on our side (30 Nov 2026, preview)

- Rank: 7 server tests (official report values, seat rules for every profile, every route, bad input), a live run in the browser (WBJEE 110 marks → card, list, Jadavpur's every branch). Answers in 1–3 ms.
- Matched: 15 server tests (the mock rule, its time, a mock's paper showing each question's own shift, hidden-not-deleted).
- My Tests: TEST account read only (11 completed rows, 1 page; `per_page` and `type` ignored by the website).
- The app's JS stays inside the 2 % growth budget.

## What to send back to the app project

1. When `mocks` is in the Matched answer (and one TEST mock's paper id), so it can be checked with a TEST account before students see it.
2. Whether every My Tests row now carries `test_kind`, and if `kind=` is honoured.
3. Which way the chapter questions will come (13.5).
