# JEELIVE.AI website → app: one guide for levels, tags, Student Choice, Matched, 2027 Jan Attempt, chapter-wise and the 150 changed questions (29 Nov 2026)

> **Note, 29 Nov 2026 (shaam):** is file ka hissa 2.3 aur 2.4 (app ke liye `band`, `difficulty.bands`, `copy.bands`, `compare.by_band`) ab purana hai. App ne woh naam wapas le liye aur `questions[].level` + `compare.by_level` maanga hai. Sahi baat: `memory/MASTER_GUIDE_BAKI_KAAM_AUR_APP_SYNC_2026-11-29.md`, hissa 2 aur 8.1. Baaki hisse jaise hain waise lagu hain.
> (Parts 2.3 and 2.4 are superseded for the app: see part 8.1 of the master guide.)


(Copy and paste this whole file into the app project's chat. It is complete on its own. It answers the app's notes of
29 Nov 2026: "the tags pipeline", "2027 Jan Attempt shift papers" and "Matched + 2027 Jan Attempt". It **replaces** the
website's 7-band plan of 29 Nov.)

## 0. Owner ke liye, chhote mein (Hinglish)

- **7 band wala prastav wapas liya gaya hai.** Ab sirf **4 level**: Easy, Medium, Hard, Extremely hard. Score aur Excel wahi.
- **Purane phone par kuch nahi badalta:** website wahi 3 naam (Easy / Moderate / Tough) bhejti rehti hai. Naye build ke liye
  4 level ke **naye fields** saath mein aate hain (hissa 2).
- **App team ka kaam (store build se pehle):** Difficulty screen, Qs by Qs, Solutions ki line aur Compare naye fields padhein.
- **Aaj kya bana hai, kya nahi:** neeche ki table. Jo "Phase 2 / 3" likha hai woh abhi **nahi bana**; uska shape yahan isliye
  likha hai ki dono taraf ek hi naam se banayein.

| # | Hissa | Website par aaj (29 Nov 2026) | Phase |
| --- | --- | --- | --- |
| 1 | Analysis: 4 level (AITS, chapter-wise, Student Choice, Misfire) | Preview par bana, dono switch **Off**, deploy nahi | 1 |
| 2 | Tags ka darwaza (`/api/question-tags/<set_id>`) | Nahi bana (404) | 2 |
| 3 | Student Choice: Random sawaal + "zyada" | Preview par bana, switch **Off**, deploy nahi. App ke saath saajha run baaki | bana; run Phase 2 |
| 4 | Chapter-wise: level | Preview par bana (hissa 1 ke saath) | 1 |
| 5 | Chapter-wise: ek hi naam, topic / subtopic ke tag | Nahi bana | 2 |
| 6 | 2027 Jan Attempt: paper upload, list (website ka apna darwaza) | Preview par bana, deploy nahi | bana |
| 7 | 2027 Jan Attempt: level sheet, uska switch | Nahi bana | 2 (sabse pehle) |
| 8 | 2027 Jan Attempt: app ke shape ki list (`/api/shift-papers`), `test_kind` "shift", rank | Nahi bana | 3 |
| 9 | Matched ki supply (`/api/matched`), Matched paper, pictures ke khule link, rehearsal shift | Nahi bana (404) | 3 |
| 10 | Badle hue 150 Chemistry sawaal: suraksha niyam | Preview par bana (hissa 1 ke saath) | 1 |
| 11 | Badle hue 150: purana version / nayi sheet | Nahi bana | 2 |
| 12 | Super Admin "Final check": checklist | Is file mein (hissa 9) | 1; apni screen Phase 3 |

Live jeelive.ai par inme se **kuch bhi nahi** gaya hai. Deploy sirf Owner ke "deploy" likhne par.

---

## 1. What is withdrawn, and what stays

| | |
| --- | --- |
| Withdrawn | The seven bands (`easy_to_medium`, `medium_to_hard`, `hard_to_extremely_hard` …) in every field and every tag. Please delete them from the app's plan. |
| New | Four levels, from the same Difficulty /100 of the question's card. The number itself is **never sent** to a student. |
| Unchanged | The scoring formula, every question's score, the Excel format, every paper, attempt, score and rank. |

| Level | Key | Difficulty /100 | Colour on the website |
| --- | --- | --- | --- |
| Easy | `easy` | 0–37 | green |
| Medium | `medium` | 38–50 | amber |
| Hard | `hard` | 51–59 | orange |
| Extremely hard | `extremely_hard` | 60–100 | dark red |

The owner's Excel today (Source A, 3,750 AITS questions, counted from the workbook): Easy 1,290 · Medium 1,980 · Hard 391 ·
Extremely hard 89.

---

## 2. Analysis: the level (Phase 1)

Door, unchanged: `GET /api/attempts/<id>/analysis?mode=personal|comparative&compare=…&score_version=…`. No new door.

### 2.1 Where a question's level comes from

The level follows the **question's home**, not the paper it sits in.

| Home of the question | Level | Owner's switch |
| --- | --- | --- |
| AITS (All India) paper, JEE Main | the question's card | "AITS", Off as it starts |
| JEE Main chapter-wise test | the same card, through the website's join ("Jod") | "Chapter-wise", Off as it starts |
| Student Choice paper, Misfire Mock | each question keeps its home's level: a chapter-wise question follows the "Chapter-wise" switch | no switch of its own |
| 2027 Jan Attempt paper | students' results (as today) until the owner's level sheet is applied | Phase 2 |
| PYQ, BITSAT | students' results, three names, exactly as today | none |

With a switch **Off**, the answer for that home is byte for byte what it is today.

With a switch **On**, for every question of that home:

- a card is joined (the printed address "AITS Mock NN / Qxx" is the same and three locks open: subject, MCQ / numerical,
  printed key) → the card's level;
- no card, a shut lock, or an address where the paper's question and the chapter-wise question differ → **"Medium"**.
  Students get no mark and no extra line for it; the reason is listed for the owner only;
- the level never comes from students' results, and never waits for other students: it is there for the first student.

### 2.2 The old fields: they never change shape (old phones)

| Field | Value with a switch On |
| --- | --- |
| `questions[].difficulty` | `easy` (Easy), `moderate` (Medium), `tough` (Hard **and** Extremely hard). Never `unrated` for a card-level question |
| `difficulty.all`, `difficulty.by_subject[].levels` | the four old keys `easy`, `moderate`, `tough`, `unrated`, counted by that fold |
| `compare.by_difficulty[].level` | one of the old keys |
| `copy.levels` | "Easy", "Moderate", "Tough", "Not rated" (unchanged) |
| `questions[].difficulty_source` | `"card"` for every question of a home whose switch is On. The answer never says which of them had no card joined (those are sent as Medium, like any other Medium) |
| `difficulty.sources` | `{"card": N}`: N counts only the questions with a joined card, so it can be smaller than the paper. This is the number for "N sawaal: sawaal ke card se" |
| `copy.level_sources.card` | `"card se"` (an old phone prints "N sawaal card se") |
| `difficulty.unlock` | `null` (nothing waits for students). Not null only on a mixed paper that still has a students'-result question not rated |
| `difficulty.leak` | Easy questions wrong or skipped, as today |
| `difficulty.tough_solved` | ids of Hard and Extremely hard questions the student got right |
| Score Potential, "agle 3 kaam", verdict | worked out on the three old names, so the website and old phones say the same thing |

### 2.3 The new fields: beside the old ones, only when a card level is in the paper

```json
{
  "questions": [ { "id": "…", "difficulty": "tough", "difficulty_source": "card", "band": "extremely_hard" } ],
  "difficulty": {
    "all": { "easy": {}, "moderate": {}, "tough": {}, "unrated": {} },
    "bands": {
      "order": ["easy", "medium", "hard", "extremely_hard"],
      "all": { "easy": { "count": 6, "correct": 4, "incorrect": 1, "skipped": 1, "attempted": 5, "accuracy": 80.0 },
               "medium": { "count": 7, "correct": 3, "incorrect": 2, "skipped": 2, "attempted": 5, "accuracy": 60.0 },
               "hard": { "count": 2, "correct": 1, "incorrect": 1, "skipped": 0, "attempted": 2, "accuracy": 50.0 },
               "extremely_hard": { "count": 1, "correct": 0, "incorrect": 0, "skipped": 1, "attempted": 0, "accuracy": null } },
      "by_subject": [ { "name": "Chemistry", "levels": { "easy": { "count": 6, "correct": 4, "incorrect": 1, "skipped": 1 } } } ]
    }
  },
  "copy": { "bands": { "easy": "Easy", "medium": "Medium", "hard": "Hard", "extremely_hard": "Extremely hard" } },
  "compare": { "by_difficulty": [], "by_band": [ { "band": "easy", "you": 80.0, "them": 91.7 } ] }
}
```

| Field | Rule |
| --- | --- |
| `questions[].band` | `easy`, `medium`, `hard`, `extremely_hard`, or `null` (see the mixed paper below) |
| `difficulty.bands.order` | the rows to draw, in this order. **Draw from `order`,** not from a fixed list |
| `difficulty.bands.all` | every key of `order`, each with `count`, `correct`, `incorrect`, `skipped`, `attempted`, `accuracy` (`null` when nothing was attempted). The counts add up to the paper's questions |
| `difficulty.bands.by_subject[]` | `name`, and `levels` with every key of `order` (`count`, `correct`, `incorrect`, `skipped`) |
| `copy.bands` | a name for every key of `order` |
| `compare.by_band[]` | comparative mode only: `band`, `you`, `them` (accuracy, `null` when unknown), for the bands the paper has |
| absent `difficulty.bands` | the paper has no card level (PYQ, BITSAT, any paper while its switch is Off): **draw the three rows as today** |

**Mixed paper** (a Misfire Mock that also carries PYQ questions): a PYQ question keeps its students'-result level and is
shown in the four-level table as Moderate = `medium`, Tough = `hard`. A PYQ question not rated yet has `band: null`; only
then `order` gets a fifth key `unrated` (name "Not rated").

**Never sent:** `difficulty_score`, the six input scores, any number of the card.

### 2.4 What the new build draws

| Screen | Read |
| --- | --- |
| Difficulty: table and bars | `difficulty.bands.order` → rows; a row's name `copy.bands[key]`; a cell's questions are those with `questions[].band` equal to the key (`null` → `unrated`) |
| Difficulty, a subject open | `difficulty.bands.by_subject[]` |
| "Level kahan se aaya" | `difficulty.sources.card` → "N sawaal: sawaal ke card se". Nothing for the rest |
| Leak | as today (`difficulty.leak`) |
| "Hard aur Extremely hard sawaal jo aapne nikale" | `difficulty.tough_solved` (the same ids; only the heading is new) |
| Qs by Qs, the line over a solution | `copy.bands[questions[].band]` |
| Comparative → "Difficulty par Accuracy" | `compare.by_band[]` when it is there, else `compare.by_difficulty[]` |
| A paper without `difficulty.bands` | everything as today |

### 2.5 The switches, as the app meets them

- Turning a switch On or Off changes what **old results** show too: the saved analysis is built again on its next read.
  Scores, ranks, attempts and papers are not touched.
- A new Excel, an owner's edit of a card, or a new join does the same.
- `analysis_version` and `rules_version` do not change.
- While class statistics made before this change are being made again, `compare.by_band[].them` and
  `compare.by_difficulty[].them` can be `null` for a short while on a card-level paper. Draw "—".

### 2.6 Checks for the app side (TEST accounts, the website's preview)

1. A chapter-wise test's result with the "Chapter-wise" switch Off: no `difficulty.bands`, no `questions[].band`.
2. The same result with the switch On: `difficulty.bands.order` has four keys; the counts of `bands.all` add up to the
   paper; every `questions[].difficulty` is still one of the four old keys; the counts of `difficulty.all` add up too.
3. `mode=comparative`: `compare.by_band` is there; `compare.by_difficulty[].level` is still an old key.
4. A Student Choice paper made from that chapter: the same levels on the same questions.
5. A PYQ paper's result: nothing changed.

---

## 3. The tags door (Phase 2, not built)

The contract of the app's note (Part 7) is accepted as written: `GET /api/question-tags/<set_id>`, no sign-in, 404 = no
tags yet, `updated_at`, `questions[] { question_id, tags, notes, matched }`, `cards[]`.

| Tag | From | Note |
| --- | --- | --- |
| `band` | the four-level name ("Easy" … "Extremely hard") | for phones that cannot draw 4 rows yet: a chip and a table. Seven names are never sent |
| `topic`, `subtopic` | the card's primary topic and subtopic | |
| `concept` | the card's decisive concept (up to 40 characters) | |
| `type` | the card's question style | |
| `source` | "AITS Day 12 · Q 7" | never for an All India day that has not been held |
| `notes` | up to 3: Trap, Shortcut, Decisive step | |
| not sent | every score, the card's own checks, AI readings made only for pairing | |

- Tags that students read come only from the owner's Excel / level sheet or the owner's edit. The AI's reading stays
  inside Matched.
- Order of work: a TEST paper first, the app side told, then students. The door starts **Off**.
- The owner's switch "Tags students ko" will sit on the same Super Admin page as the level switches.

---

## 4. Student Choice (built on preview, switches Off)

Nothing new since the website's reply "Student Choice Random sawaal + Chapter Weightage are built (29 Nov 2026)". In one
table:

| Door | What |
| --- | --- |
| A `GET /api/choice/bank?exam=jee-main` | `pick`, `random`, `misfire`; `shuffle: true` and `shuffle_more: true` only while their switches are On (else the keys are absent) |
| B `GET /api/choice/chapters/<id>/questions` | a chapter's questions without options, keys or solutions. Never carries a tag or a level |
| C `POST /api/choice/papers` | `mode`: `pick`, `random`, `shuffle` (`counts`, `chapters`, optional `more`). Answer `{ "set_id": … }` |

- The level of a made paper's question is its chapter-wise question's level (part 2). Nothing is copied into the paper:
  a paper made last week shows today's level.
- **First shared run (Phase 2):** on the website's preview, after the owner turns "Random sawaal" and "Chapter weightage"
  On there. Please check: new questions first on a second paper, "zyada" gives at least half, the 422 sentences,
  `test_kind` "choice", the minutes.

---

## 5. Chapter-wise tests

| | Today | Phase |
| --- | --- | --- |
| Level | part 2, behind the "Chapter-wise" switch | 1 |
| Chapter's name in the analysis and the result | **Phase 2.** One name, without the number: "Redox Reactions". Today a chapter test's analysis has no chapter row, a Student Choice paper says "Redox Reactions" and a Misfire Mock "08 Redox Reactions" | 2 |
| Topic, subtopic | the tags door | 2 |
| The test's own title in lists | stays as it is | — |
| Whole-test time by the 2.4 / 1.6 / 3.2 ratio | already as the owner set it on the website; not part of this guide | — |

---

## 6. Matched: what the website will give (Phase 3, not built)

Accepted as the app wrote it (book Part 2 and the note of 29 Nov):

- Shift id `2027-01-21-s1` (India's date, `-s`, shift 1 to 9); the **same id** in Matched, in the 2027 Jan Attempt list
  and in a pointer.
- `GET /api/matched` → `{ card: "auto", shifts: [ { id, updated_at } ] }`; `GET /api/matched/<shift>` →
  `{ id, asked, updated_at, paper_id, items: [ { n, subject, chapter, jee, ours: [ … source, tag, question_id ] } ] }`. No sign-in.
- `updated_at`: the same number in the list and in the shift, moved on every edit.
- `question_id` = the question's id inside the shift's Matched paper.
- The Matched paper: an ordinary paper, +4 / −1, open to every signed-in student, `test_kind` exactly **"matched"** on
  the paper's page, the attempt, the result and My Tests. Never counted by the Dream College meter.
- A pointer on a question ("JEE Main mein aaya"): through the tags door, `matched: [ { shift, n, tag } ]`.
- Pictures of a shift: https links that open without sign-in and never expire (a public place of their own; today's
  signed links will not be used).
- A shift is never deleted, only taken back. Home's card switch stays `auto`.
- A question of an All India day that has not been held is never shown to students in Matched, in a chip or in a
  pointer; only after that day's result.
- Before the first real shift: one rehearsal shift with the card off; the app side is told; it is taken back after the check.

---

## 7. 2027 Jan Attempt

### 7.1 What exists on the website's preview today (not deployed)

| | |
| --- | --- |
| Owner's place | Super Admin › Master › JEE Main › 2027 Jan Attempt: upload → Draft → Fix → Live; date, shift, memory-based / NTA on each row |
| Website's own doors | `GET /api/attempt-papers/jan-2027/status` → `{ live, count }` (no sign-in); `GET /api/attempt-papers/jan-2027` (signed in) → `{ section, items: [ { id, title, date, shift, origin, count, minutes, correct, wrong, attempt, attempt_count, latest_result_id } ], total, server_now }` |
| `origin` | `"memory"` or `"nta"` |
| The paper's kind today | `test_kind` **"pyq"** |

### 7.2 Differences from the app's note, told now

| App asks | Website today | Website's plan |
| --- | --- | --- |
| `GET /api/shift-papers`, answers without sign-in | another path and shape (7.1) | Phase 3: this path and the app's shape, beside the website's own doors |
| `shift: "2027-01-21-s1"` | `date` + `shift` as two fields | Phase 3: the id is made from them |
| `source: "memory" / "official"` | `origin: "memory" / "nta"` | Phase 3: the app's words at the app's door |
| `test_kind: "shift"` | `"pyq"` | Phase 3 |
| part paper's time 3.2 / 2.4 / 1.6 minutes a question, rounded up; a complete paper 180 | set by the owner on the paper | Phase 3 |
| rank: first attempt only, `GET /api/attempts/<id>/leaderboard` | the existing door | Phase 3: checked for these papers, added if it is missing |
| `tile: "on" / "off"` | not there | Phase 3 |
| more questions or NTA = a new paper; the old one leaves the list, nothing is deleted | already so | — |

### 7.3 The level of a real paper (Phase 2, the first thing built there)

- The owner uploads a **level sheet** on the paper's own row (the same Excel format; a row is known by its question
  number; a dry run first).
- Level from the six scores as for AITS; if they are missing and "Difficulty /100" is there, that number.
- Sheet applied and the "2027 Jan Attempt" switch On → part 2's fields, four levels; a question without a row or with a
  shut lock is Medium.
- No sheet → students' results, three names, as today.
- NTA's paper is a new paper with its own sheet.
- The app needs nothing new: the same analysis answer.

---

## 8. The 150 changed Chemistry questions (50 mocks × 3)

| | |
| --- | --- |
| What changed | 3 Chemistry questions in each of the 50 AITS mocks, at the same printed numbers. The other 72 are letter for letter the same |
| Old chapter-wise tests | not touched: their questions, attempts and results stay |
| **Phase 1 safety rule (built)** | where the AITS paper's question and the chapter-wise question at one printed address differ, **no card is joined to either**. Both show "Medium". An old tag can never land on a new question |
| Phase 2 | the new questions come as small chapter tests named "… · Diagram Set" (new `set_id`s, in the chapter-wise list and in Student Choice's chapter list as lines of their own); a 150-row sheet gives their level and tags; the old questions keep their old score as "purana version" |
| For the app | nothing to build. A new chapter test is one more row in the lists the app already reads. In the analysis, old and new questions of a chapter are counted in one chapter row (Phase 2, with the one-name rule) |

---

## 9. Super Admin: the final check, in order (Phase 1 checklist)

1. Matched › Upload: Engine Pack, Source A, Source B → each dry run → "Lagao". Cards = 3,750.
2. Matched's first page: the four level counts (today's Excel: 1,290 / 1,980 / 391 / 89; "baaki" 0).
3. Matched › Issues › "Level A vs B": the questions where A and B are 2 or more levels apart.
4. Master › JEE Main › All India Test Series: "Jod banao" → "taaza". The "Aap dekhiye" list is the review list.
5. Level aur Tags: the strip on top (Excel, Jod), then each row's counts: how many questions get the card's level, how many
   will be "Medium" and why.
6. Level aur Tags: "Chapter-wise" On → open one chapter test's result → Difficulty shows four rows. Then "AITS".
7. After the new AITS PDFs are uploaded: "Jod banao" again. The 150 addresses appear in "Aap dekhiye": that is right.
8. One TEST paper end to end with a TEST account; the app side is told.
9. After every JEE Main shift (Phase 2 on): upload → Fix → Live → "Level sheet" → dry run → "Lagao".
10. "deploy", in the owner's own word, only after the steps above look right on preview.

---

## 10. Not checked, plainly

- The app against these fields: no shared run yet. A real phone: not checked.
- The website's preview has no AITS paper and no imported Excel today; the level was checked on throw-away test
  databases with the owner's real workbooks. The owner's import and "Jod banao" on preview is the first check on real data.
- Parts 3, 6, 7.2, 7.3 and the Phase 2 rows of part 8 are **contracts, not code**.
