# NEET UG Score 650 — question bank format (for the owner's content team)

The NEET Score 650 bank is made in the same layout as the Bloodline release JeeLive already reads, sized for NEET UG. A bank that follows this page is read, checked and cut by the machine with no change. A bank in another shape needs the reader changed first.

You get three files from Super Admin → Score 650 → "PDF aur Dry run" → "Format aur sample": this page as a PDF, a synthetic TEST bank PDF (2 mocks) and its DNA Excel template. Copy their shape exactly.

## Two files a series
1. The question bank PDF (one per series: Bloodline, Wing Fire).
2. The DNA Excel (.xlsx) for the same questions.

## Sizes
- A mock has 180 slots: Physics 45, Chemistry 45, Botany 45, Zoology 45, in that order.
- Every question is single-correct MCQ with four options A, B, C, D. No numericals.
- As many mocks as the bank has, numbered 01, 02, 03 … (the reader counts them from the PDF; there is no fixed 24).
- Marking is the NEET rule: +4 right, −1 wrong, 0 blank. A mock is 180 minutes.

## Question ID
- `BL-<mock 2 digits>-<position 3 digits>` for Bloodline, `WF-…` for Wing Fire. Example: `BL-01-001` … `BL-01-180`, `BL-02-001` …
- The same ID is used in the PDF and in the Excel. IDs are never reused.

## The bank PDF, in this order
1. A title page.
2. A PDF outline (bookmarks) with three entries: "Chapter and difficulty weightage", "Mock-order question locator", "Chapter directory".
3. From page 6: one mock map page per mock. It starts with `Mock 01 / 180 slots`, then a table: Chapter, the four difficulty bins `[40, 45)`, `[45, 50)`, `[50, 55)`, `[55, 60]`, Total, Num, Fig. One row per subject, then one row per chapter of that subject, then `Mock total`.
4. The question locator: one page per mock, starting `Mock 01 / Question locator`, then each Question ID followed by its PDF page number.
5. The questions. The first question page carries the word `QUESTIONS`. One question a page:
   - line 1: `Subject › Chapter` (the chapter name exactly as in the mock map),
   - line 2: `BL-01-001 Question 1 47.5/85 · Single-correct MCQ` (the difficulty out of 85 stays an /85 scale),
   - line 3: `Moderate · [45, 50) · Historical group share 2.5% · PW original …` (level · bin · …); the bin must be the one the /85 difficulty falls in,
   - the path `Chapter › Topic › Subtopic` (and `Secondary …` if any),
   - the question block: a drawn frame 3 inches tall (216 pt) across the page,
   - four option blocks A–D: drawn frames 1.2 inches tall (86.4 pt) each, the letter at the left, the option text after it.
6. The answer key. The first page carries `ANSWER KEY`, then each Question ID followed by its key letter.
7. The worked solutions. The first page carries `WORKED SOLUTIONS`. Each solution starts `BL-01-001 · Subject …` and has nine parts in this order: Concept, Given / required, Steps (numbered), Check, Answer (`Answer (B)`), Insight, Useful shortcut, Common mistakes, Exam route / attempt advice; then `Back to question`. The printed Answer must equal the key.

## The DNA Excel
- Tab `Question Tags`, one row per Question ID, these columns: Question ID, Subject, Mock, Question, Answer key, Answer format (`Single-correct MCQ`), Difficulty /85, Question PDF page, Historical archive chapter, Primary chapter, Primary topic, Primary subtopic, Route ID, Question style, Estimated seconds, Release status (`Released`), Credited figure (TRUE / FALSE), Supplied visual type.
- Tab `Search Evidence`: Question ID, Source stem transcription, Option A, Option B, Option C, Option D.
- Tab `Factor Profiles`: Question ID, F01 /85, F02 /85, F03 /85, F04 /85, F05 /85 (the skill scales stay /85).
- The key, the difficulty, the chapter and the PDF page must agree with the PDF. A question that disagrees is held with its reason, never Live.

## What the owner sees
Dry run first (nothing reaches students): every ID counted, 180 a mock, 45 a subject, MCQ only, mock map = questions, the DNA joined, and the original upload machine's own cut compared with every printed frame. Then Lagao, the crop job, Crop Pass, Recipe aur Samples, and Live — mock by mock or "sab ek saath".
