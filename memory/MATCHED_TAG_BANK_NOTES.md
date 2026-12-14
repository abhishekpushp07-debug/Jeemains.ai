# Matched + Tag Bank — what the owner sent (28 Nov 2026), read by the agent

Files (fetch again with get_assets_tool; private links expire): JLive_Matched_Tag_Bank_Implementation_Book.pdf (27 pp, the requirements),
JLive_Matched_Pages_21_to_27.pdf (same pages 21–27), JEE_Main_2027_AITS_Super_Admin_Bank.xlsx (Source A, ChatGPT "GPT Tags"),
JEE_Main_2027_AITS_Question_Atlas.pdf (Source A cards, 3,758 pp, 70.8 MB), AITS_JEE_Main_2027_Tag_Cards.xlsx (Source B, Claude),
AITS_JEE_Main_2027_Tag_Cards.pdf (Source B cards, 3,799 pp), screenshots of the Claude and ChatGPT chats (difficulty formula).
Agent working copies: /root/matched (not kept across a new pod).

## Observed in the files
- Source A sheets: Overview, Question Tags (3,750 rows, 59 cols: AITS ID `AITS-M01-Q01`, Mock, Question, Subject, 3 chapter/topic/subtopic paths,
  Difficulty /100 + band, format, style, visual type, seconds, …, pages, printed answer, 21 "/100" ratings), Search Evidence (3,750: asks,
  givens, decisive concept, route, step, stem, options A–D, answer, worked solution …), Internal Candidates (11,250 = 3 per question;
  discovery only, never a match), Historical Chapters (104), Match Protocol, Score Guide.
- Source B: Cards (3,750 rows, 42 cols: Mock, Q, Subject, Type, Class, Style, Skill, 3 paths, tags 12–27, Concept gist, Answer key,
  Book, pages, two empty yellow Hit columns), Hit summary, Chapters (90), Legend.
- Difficulty = floor((25C + 24R + 21E + 10F + 10I + 10T + 50) / 100); bands 0–40 Easy, 41–55 Easy to medium, 56–65 Medium,
  66–75 Medium to hard, 76–80 Hard, 81–85 Hard to extremely hard, 86–100 Extremely hard. Fixture M01 Q01: C42 R40 E58 F26 I20 T38 → 41.
- Book defects to seed the issue list: Q45 of Mocks 01, 03, 05, 06, 07, 12 (B/D options cut); key concerns M30 Q57, M43 Q51.

## The book's rules (short)
- Phase 1 = owner-only import + review workspace under Super Admin → AITS → Matched Admin, zero AI calls, student pages and publishing Off.
  Import both workbooks (dry run, ready / paper waiting "Paper ka intezaar" / needs review / rejected), link by series + mock + printed Q,
  identity locks (subject, format, printed key), owner edits > Source A > Source B > AI, every value kept with its source, re-import safe,
  owner overrides survive, export of everything. Key changes only through the existing Fix workflow.
- Phase 2 = real-paper intake (memory-based, then NTA), 7 gates (G4 asked result, G5 setup, G6 decisive step cannot be outvoted), 10
  matching fields, 7/10 threshold (8/10 per run), two independent AI opinions, owner approval, publish snapshot. Verdicts A identical,
  B same template (both = strict hit), C method variant, D concept overlap, E unresolved / no match.
- Phase 3 = GET /api/matched, GET /api/matched/:shift, student web + app, practice (+4/−1/0, out of rank/class/Dream), switch 28 Jan 2027 00:00 IST.
- The book says Supabase Postgres tables; this website keeps data in MongoDB (Supabase holds files only) → same contract in MongoDB.

## Found in our preview (28 Nov)
- tejas_series has all-india-jee-2026-27 (50 days from 2026-12-09); 0 AITS sets, 0 tejas_question_records, 24 book mocks (one chapter book).
  So the AITS papers are not in preview: every row would wait for its paper.
- Earlier owner rule (ROADMAP): a match from an AITS day after the shift counts like any other. The book says keep it out of the pre-exam claim. Asked.
