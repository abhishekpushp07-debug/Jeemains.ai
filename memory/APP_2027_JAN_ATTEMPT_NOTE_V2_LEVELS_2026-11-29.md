# JEELIVE.AI: JEE Main · 2027 Jan Attempt — note for the website (29 Nov 2026, with the four levels)

(Copy and paste this whole file into the website project's chat. It is complete on its own.)

**In one line:** every shift of JEE Main January 2027 is its own mock in the app. The website gives one list door and
ordinary papers; the app draws the screen. **New in this copy (the owner's decision of 29 Nov): each paper's row also
says how many of its questions are Easy, Medium, Hard and Extremely hard**, for memory based and NTA official papers
alike, and the result of a shift paper carries levels and tags like every other paper (part F). Everything else is
the note of 29 Nov, unchanged (the same text, with pictures, is Part 8 of the hand-off book v6).

## 0. Status, plainly

| | |
| --- | --- |
| App's part | Built, on the app's preview only: the Home tile, the screen with its 12 cards, the Rank Card, and now the strip of levels on a card. **Not published; the store build is not made yet.** After that build, phones get no app update until July 2027, so please build exactly this and report any difference now: the app's server can take up other names and shapes, but no screen can change. |
| Website's part | The list door: **not built** (read on 29 Nov: `GET /api/shift-papers` answers 404). |
| Until the door exists | The screen shows the dates with "Paper shift ke baad aayega". Nothing breaks. The day the door answers in this shape, the papers appear by themselves, with no app update. A change on the website reaches students within about 5 minutes. |

## What a student sees (all from the app; nothing of it is the website's to draw)

- Home: a tile "JEE MAIN · 2027 JAN ATTEMPT", with a red "COMING SOON" ribbon until papers are out.
- A screen with 20–24 and 28 Jan 2027, two shifts a day (12 cards), and a countdown. A card shows the shift's paper
  (memory based, for example "62 / 75 sawaal", or NTA official), **the strip of levels ("18 Easy · 24 Medium · 13 Hard
  · 7 Ext. hard"), also before the student starts**, and the student's Start / Resume / Result + Re-attempt, the first
  attempt's score and its All India rank.
- The paper is an ordinary website paper (start screen, timer, submit, result unchanged). The result gets a Rank Card.
- From 1 March 2027 the same tile and screen carry "2027 APR ATTEMPT" (2–7 Apr 2027).

## A. One list door

Suggested `GET /api/shift-papers` (another path is fine: tell us). It answers **without sign-in**, and with the
student's sign-in it adds their own state. One row per shift that has a paper: only the paper students should take now.

| Field | What it is |
| --- | --- |
| `shift` | `"2027-01-21-s1"`: the exam day in India, `-s`, the shift number. **The same ids as Matched** |
| `set_id` | the paper's id |
| `source` | `"memory"` or `"official"` |
| `count`, `of` | questions in this paper, and in the real paper (62 and 75) |
| `minutes`, `maximum` | the paper's time and marks |
| **`levels`** | **new, optional: how many of this paper's questions are of each level** (see below) |
| `title` | optional |
| `note` | optional: one short line under this shift's card (up to 80 characters) |
| `updated_at` | unix seconds, changed on every change (also when `levels` changes) |
| `attempt` | (signed in) the newest attempt: `id`, `status`, `resumable`, `result_available`; or null. As in the PYQ list |
| `latest_result_id`, `attempt_count` | (signed in) as in the PYQ list |
| `first` | (signed in) the **first** finished attempt, the ranked one: `score`, `maximum`, `rank`, `n`. `rank` and `n` are null until the leaderboard is ready |
| `tile` | (top level, optional) `"on"` or `"off"`: the super admin's switch for Home's tile |
| `notice` | (top level, optional) one notice on top of the screen (up to 300 characters). Leave it out to take it back. A line written on the app's server wins over the website's |

```json
{ "tile": "on",
  "papers": [ { "shift": "2027-01-21-s1", "set_id": "…", "source": "memory", "count": 62, "of": 75,
                "minutes": 149, "maximum": 248,
                "levels": { "easy": 18, "medium": 24, "hard": 13, "extreme": 7 },
                "updated_at": 1800000000,
                "attempt": null, "latest_result_id": null, "attempt_count": 0, "first": null } ] }
```

Plain JSON or your usual envelope `{ "data": …, "error": null, "meta": { "api_version": … } }` are both fine.

### `levels`, exactly

- **The website counts; the app does not.** The app never opens the paper's questions or its tags to make this
  strip: it writes the four numbers of the row.
- Four keys: `easy`, `medium`, `hard`, `extreme`. Each a whole number from 0. (The app's server also reads
  `moderate` as medium, `tough` as hard and `extremely_hard` as extreme; please send the four. Any other key is
  left out.)
- **At least one number above 0, and together no more than the row's `count`.** A question that has no level yet is
  simply in none of the four, so the four may add up to less than `count`.
- A question without a card is Medium (your decision of 29 Nov), so it is counted under `medium`.
- **Left out, null, or anything that does not fit these rules: no strip on that card.** The card is otherwise as
  before. Nothing breaks.
- The numbers are the levels the paper's own analysis gives its questions (part F): a student who opens the result
  finds the same counts in Analysis → Difficulty.
- When the NTA official paper takes a shift's place (a new `set_id`), its row carries **its own** `levels`. The
  memory based paper's results and tags stay in My Tests, as before.
- The limits of the four levels are the website's. The app does not know them.

## B. The paper itself: an ordinary paper

- `test_kind` `"shift"`, wherever a paper's kind is sent (paper page, attempt, result, My Tests rows).
- `exam` "JEE Main". Title like "JEE Main 21 Jan 2027 · Shift 1 · Memory based".
- Marking +4 / −1 / 0. A complete paper gets 180 minutes; a part paper gets Maths 3.2, Physics 2.4, Chemistry 1.6
  minutes a question, rounded up (20 Physics + 21 Chemistry + 21 Maths = 149 minutes).
- Open to every signed-in student by its id. It need not be in any catalogue.

## C. Rules

- A published paper's questions never change. More questions, or the official paper, is a **new** paper (new
  `set_id`); the list names only the newest.
- A paper that left the list keeps its results, lets a running attempt finish, and refuses a new start with one
  sentence in `error.message` (shown to the student as written).
- A key correction re-scores the same paper.
- Nothing is deleted.

## D. Rank

- The existing leaderboard door (`GET /api/attempts/<id>/leaderboard`) answers for these papers in its existing shape.
- Only a student's first attempt is ranked.

## E. Not needed from the website

The exam dates, the Home tile's words, the expected JEE Main rank (the app's own estimate from 2026 data, for a whole
75-question paper only), and the words and colours of the strip of levels.

## F. Inside the result: levels and tags, as for every paper

A shift paper's result is an ordinary result. Nothing is special about it; this part only says that the shift papers
are **included**, memory based and NTA official:

- **Analysis:** each question's level in `questions[].level` (`easy`, `medium`, `hard`, `extreme`), with the three old
  keys beside it for the phones students hold today, and each question's chapter in `questions[].topic`. The full
  rule is Part 1 of "JEELIVE_Tags_Pipeline_Handoff.md".
- **Tags door** (`GET /api/question-tags/<set_id>`): chips, tables, notes, highlight cards and the JEE Main question a
  question matched, under the shift paper's own `set_id`. Part 7 of the same file.
- A shift paper is the real JEE Main paper, so its own questions need no pointer to themselves.

## First run

One test paper for 2027 Jan Attempt on live, with `levels` on its row, checked with TEST accounts before students see
it: the card and its strip, the paper, the result with its Rank Card, Analysis → Difficulty showing the same four
counts as the card. Please tell the app side when it is listed.

## Checked on our side (29 Nov 2026)

- The app's server (`backend/shift_papers.py`): 16 of 16 (`backend/tests/test_shift_papers.py`), among them: only
  whole numbers that fit are taken; the long names are read too; a name that is not a level is left out; a row
  without `levels`, or with a number that does not fit, has no strip and stays a paper.
- The card in the app's preview with sample papers (never on the students' server): 30 of 30 checks at 390 wide and
  29 of 29 at 320 wide (`tests/shift_levels_check.py`): the strip on memory based and NTA official cards, before and
  after an attempt; no strip without numbers; nothing cut at 320 wide. The screen's earlier checks again: 20 of 20 and
  82 of 82.
- **Not checked:** the website's door (it does not exist yet); a real shift paper's analysis with `level`; a real phone.
