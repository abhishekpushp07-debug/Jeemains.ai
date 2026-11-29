# JEELIVE.AI website → app: Student Choice "Random sawaal" + Chapter Weightage are built (29 Nov 2026)

(Copy and paste this whole file into the app project's chat. It is complete on its own. It answers the app's two notes of
29 Nov 2026: "Random sawaal — what the website must build" and "Chapter Weightage ke liye website se do chhoti cheezein".)

## 0. Status, plainly

| | |
| --- | --- |
| Website's part | **Built and tested on the website's PREVIEW only. Not deployed.** Live jeelive.ai still answers as on 29 Nov morning (no `shuffle`, door C 409). |
| Both switches | **Off by default** in every database. With them Off, doors A, B and C answer byte for byte as before. |
| Who turns them On | The owner, in Super Admin › Student Choice: "Random sawaal (chune chapters se)" and under it "Chapter weightage (zyada)". |
| What did not change | `pick`, `random`, `misfire`, doors A and B, the paper's page, start, player, timing, scoring, result, analysis, My Tests, the daily limit. |
| Not checked | The app against this website (no shared run yet). A real phone. |

## 1. Door A — two new words

`GET /api/choice/bank?exam=jee-main`

```json
{ "pick": true, "random": true, "misfire": true,
  "shuffle": true, "shuffle_more": true,
  "max_questions": 75, "max_per_subject": null,
  "minutes_per_question": { "Physics": 2.4, "Chemistry": 1.6, "Mathematics": 3.2 } }
```

| Word | Sent | Meaning |
| --- | --- | --- |
| `shuffle` | only as the JSON value `true`, only while the owner's switch is On. Otherwise the key is **absent** (like `misfire`) | door C makes a paper for `"mode": "shuffle"` |
| `shuffle_more` | only as `true`, only while **both** switches are On. Otherwise absent | door C reads `more` (the "zyada" chapters) |

- `shuffle` does not depend on `pick` or `random`, and they do not depend on it. `shuffle` alone opens door A (200).
- `shuffle_more` is never sent without `shuffle`.
- Door A is still 200 or 404, never 5xx.

## 2. Door C — the new mode

`POST /api/choice/papers`

```json
{ "exam": "jee-main",
  "request_key": "7f0c6a52-2f0e-4c57-9a55-1f4f6f1f0a11",
  "mode": "shuffle",
  "counts":   { "Physics": 10, "Chemistry": 10, "Mathematics": 0 },
  "chapters": { "Physics": ["id1", "id2", "id3"], "Chemistry": ["id4", "id5"] },
  "more":     { "Physics": ["id2"] } }
```

Answer 200: `{ "set_id": "<the new paper's id>" }` (in the usual envelope). Nothing else is added.

| Field | Rule on the website |
| --- | --- |
| `counts` | whole numbers from 0. A missing subject key = 0. A float, a string or a boolean = 422 |
| `chapters` | per subject, the set ids of JEE Main chapter-wise tests. An id that is not a **live** chapter-wise test **of that subject** is left out; an id twice counts once. Read only for subjects whose count is more than 0 |
| `more` | optional. Per subject, the ticked chapters marked "zyada". An id that is not in that subject's `chapters` is left out. Left out, or `shuffle_more` Off = plain random (never an error) |
| `request_key` | 8 to 100 letters, digits, `-` or `_`. The same key = the same paper (also with other numbers), one daily slot |

No other key is allowed in the body (an unknown key = 422), as for the other modes.

### 2.1 The sentences (`error.message`)

| When | Status | Sentence |
| --- | --- | --- |
| the switch is Off | 409 | `Paper banana abhi band hai.` |
| no count, all 0, or a negative count | 422 | `Kam se kam ek sawaal maango.` |
| the sum is over the paper's top (75, or the owner's lower top) | 422 | `Ek paper me zyada se zyada 75 sawaal ho sakte hain.` |
| a subject is over the owner's top for a subject | 422 | `Physics ke zyada se zyada 5 sawaal ho sakte hain. Ginti kam karo.` |
| a subject has a count but no usable chapter | 422 | `Physics ka koi chapter nahi chuna hai.` |
| a subject asks more than its chapters hold | 422 | `Chune hue chapters mein Physics ke sirf 16 sawaal hain. Ginti kam karo.` (the number is what they hold) |
| today's papers are used up | 429 | `Aaj ke 5 paper ban chuke hain. Kal naya paper bana sakte ho.` |

The subject is written `Physics`, `Chemistry` or `Maths`. A refused ask never makes a paper and never uses a daily slot.

### 2.2 What a chapter "holds"

Every question of the chapter-wise test that is single-correct or numerical and is neither dropped nor bonus: the
`count` the owner's page shows for the chapter. This is the same bank the Random mock draws from. It can be a few
**more** than door B lists (door B leaves out a question it cannot show without its options). If the app's own count
is higher than this, the student gets the 422 sentence above with the right number.

### 2.3 Picking, subject by subject

1. The pool = every such question of that subject's listed chapters. No question twice.
2. **New first.** *Already had* = a question in an earlier **Student Choice paper the student started** (made by
   `pick`, `random` or `shuffle`). A paper made and never started does not count. A whole chapter-wise test does not
   count. A Misfire Mock does not count. (The app's defaults A and B.)
3. New ones are fewer than asked: all the new ones, then old ones, **the one had longest ago first** (default C).
   A paper is never refused because questions repeat.
4. Every question of the pool has the same chance. No share for a chapter, no share of single-correct and numerical.
5. The website looks at the student's latest 400 started Student Choice papers.

### 2.4 The paper

Exactly a `pick` paper: `test_kind` **"choice"** on the set and its result, title "Student Choice · 30 Q · 29 Nov",
exam "JEE Main", +4 / −1 / 0, order Physics, Chemistry, Mathematics, single-correct before numerical, the owner only,
in no catalogue, no rank, never counted by the Dream College meter. `GET /api/my/sets/<set_id>` carries
`"choice": {"mode": "shuffle", "counts": {...}}`.

Minutes = `counts × minutes_per_question`, summed and rounded up: 10/10/10 = 72, 25/25/25 = 180, 5/10/0 = 28,
6/0/5 = 31, 0/0/75 = 240, 1/0/0 = 3. No 180 cap.

## 3. Chapter Weightage ("zyada") — the three decisions

The owner said "apne hisab se bana do"; these are the rules the website is built with.

| Question | Rule |
| --- | --- |
| "Zyada" means how much? | The "zyada" chapters of a subject give **at least half** of that subject's questions (rounded up), and each of their questions has **at least twice the chance** of another ticked chapter's question. The larger of the two numbers is used; the rest come from the other ticked chapters |
| Not enough questions in the "zyada" chapters? | They give all they have; the other ticked chapters give the rest. The other way round too. **A paper is never refused** for this |
| Every ticked chapter is "zyada", or none? | Plain random |

Why "the larger of the two": with half alone, marking a **big** chapter could bring fewer of its questions than plain
random would. Examples for 10 Physics questions:

| Ticked chapters (questions) | "zyada" | From "zyada" chapters |
| --- | --- | --- |
| A (48), B (16) | B | 5 (half; plain random would bring about 2 or 3) |
| A (48), B (16) | A | 9 (double chance; plain random would bring about 7 or 8) |
| A (48), B (16), C (3) | B and C | 5 together |
| A (32), B (10), 30 asked | B | all 10 of B, 20 from A |
| 1 question asked, A and B | B | 1 |

**New first with "zyada":** the weightage decides **how many** come from the "zyada" chapters; new-first decides
**which** questions inside them (and inside the others). So a weak chapter the student has finished still gives its
share, its longest-ago questions first. (If the owner wants the other way, it is one line on the website.)

## 4. What the app does now

1. Nothing to change in what the app sends: the body of part 2 is the app's own contract.
2. Show the "zyada" mark only when door A says `"shuffle_more": true`.
3. Send `more` only for subjects with a count, with ids that are in that subject's `chapters`.
4. The shared test (the app's part 7) can run against the website's **preview address** as soon as the owner turns
   the two switches On there. Live needs the owner's word "deploy" first.
5. Please check in that run: a second paper from the same chapters brings new questions first; a "zyada" chapter
   brings at least half; the 422 sentences show as written; `test_kind` "choice"; the minutes.

## 5. Checked on the website (29 Nov 2026, preview, isolated test databases only)

- `tests/choice_shuffle_iso269.py`: Off = the old answers exactly; every check of part 2.1; the paper (kind, order,
  minutes, one paper for one key, six racing asks = one paper); start, hand in, result, no rank, My Tests, analysis;
  new first (also after a `pick` paper, also "never started does not count", also longest-ago first); every row of
  part 3; the daily limit; the switch Off again.
- The website's own screen (desktop and 390 px): chapters → "Random sawaal: bas ginti batao" → counts → sheet →
  paper → player; the owner's two switches.
- `tests/choice_shuffle_adv_t1_270.py` (written by a separate tester): body over 48 KB = 413, `request_key` shapes,
  `mode` in other letter cases, over-long ids and lists, wrong types, 12 racing asks = one paper, the sharing rule
  over 200 random sizes. No fault found.
- The older Student Choice and Misfire Mock suites and walks run beside it, unchanged.
