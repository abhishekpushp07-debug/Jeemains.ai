# Part 4 — NEET Rank: the brief

**JEELIVE has no NEET Rank tool.** JEELIVE's app is JEE only today. Its NEET Rapid Fire cards are kept as a preserved archive ({{NEET_CARDS}} cards: Physics, Chemistry and Biology, in the feed and the package, marked `"exam": "NEET"`), but its server answers "This exam is archived in this app" to NEET play. So the new app builds NEET Rank itself, **from official data only**, with the same screens as JEE's tools. This part says what to build and where each field must come from. It gives **no NEET numbers**, because JEELIVE has none to give, and nothing may be invented.

## 4.1 The rule for every number

1. Every number on a NEET Rank screen has **one named source**: the body that published it, the document's title, the year and the round, and the date it was read. The data file keeps them (`source` on every table, as JEELIVE's Rank files do).
2. **Official sources only for seats, cut-offs, fees and the exam's pattern**: NTA for the exam and its result; the Medical Counselling Committee (MCC) for All India Quota and the deemed, central and other institutes it counsels; each state's own counselling authority for that state's quota.
3. Where no official table exists (as with WBJEE's marks → rank), public analyses may be shown **side by side, each named**, never blended into one number and never called official.
4. A year whose official data is not out yet is not shown as that year. Last year's data is labelled as last year's.
5. The NEET pattern (number of questions, marks, marking) is checked on NTA's information bulletin **of the year built**, not copied from an older year.

## 4.2 The tools, mapped to NEET

| JEE tool | NEET tool | Fields and the source each needs |
| --- | --- | --- |
| Rank World (marks → rank, percentile) | NEET marks → All India Rank and percentile; category rank where published | Marks, AIR, percentile, category: **NTA's NEET (UG) result for the year**. If NTA does not publish a full marks → rank table, the tool shows named analyses side by side (4.1.3) |
| Percentile chart | Percentile → AIR, with the seats in reach | Qualifying percentiles and cut-off marks by category: **NTA's result notice** |
| College World (score → seats in reach) | AIR / state rank → MBBS and BDS seats in reach, Safe / Likely / Borderline by the same rule as JEE (Part 3.2) | Per seat: institute, course, quota, category, PwD, round, opening and closing rank. **MCC's round-wise allotment results** (All India Quota, deemed, central and other MCC quotas); **each state authority's results** for its own quota (one source per state) |
| Cut off (college or course, every round) | The same, every round including the later rounds each counselling body holds | Same as above, every round of the year |
| Target marks | The marks the closing rank needed, per round | Closing rank (as above) and the marks → rank mapping (Rank World's source) |
| College compare | 2–3 institutes side by side: course, seats, fee, closing rank | Seats: **the seat matrix the counselling body publishes for the round**. Fee: **the fee the counselling body or the institute publishes for the year** |
| Dream college | Up to 5 dream institutes and how far the student's mock scores are | The student's own list, in the new app only |
| PDFs and the Rank Card | The same, for NEET lists | The same data as the screen |

## 4.3 The data file the new app keeps

One file per year, like JEELIVE's `jee_main_2026.json.gz`. Suggested tables (names are the new team's to choose):

- `sources`: one row per document: `id`, `publisher` (NTA, MCC, a state authority), `title`, `year`, `round`, `url`, `read_on`.
- `marks_rank`: `marks`, `air_low`, `air_high`, `percentile`, `category`, `source_id` (or one set per analysis, each with its own `source_id`).
- `institutes`: `id`, `name`, `state`, `type` (government, deemed, central, private…), `source_id`.
- `seats`: `institute_id`, `course`, `quota`, `category`, `pwd`, `round`, `seats`, `opening_rank`, `closing_rank`, `rank_kind` (AIR or state rank), `source_id`.
- `fees`: `institute_id`, `course`, `year`, `fee`, `per` (year or course), `source_id`.

A field with no source is left empty and the screen says so. It is never guessed.

## 4.4 Done when

- Every number on every NEET Rank screen traces to a row of `sources`.
- Two people check one table each against its official document, row by row, and sign it off.
- The same screens and words as the JEE tools, at 390 × 844 and 340 × 720, with "NEET" where JEE's say "JEE Main".
- The year and round of the data show on every list, as JEELIVE's do.
- JEELIVE's owner sees the tool on the new app's staging before it reaches students.
