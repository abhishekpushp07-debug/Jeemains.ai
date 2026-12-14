# Phase 34d report

## Pocket 1: Design Lab (hidden; live screens unchanged)
**Open it on a phone:** `https://witcards-jee--7dwx0gi8.preview.emergentagent.com/design-lab`. The path is **`/design-lab`**; no screen links to it.
- A bar at the bottom switches **A Jewel · B Ink & Pearl · C Gem Grid · D Water**, **JEE Physics / NEET Biology**, and **light / Royal Navy** (☾ / ☀).
- The look is a preview only: the app's own Look and exam don't change.
- Direct links also work: `/design-lab?v=B&exam=NEET&look=navy&cls=12`.
- Everything is real:
  - the syllabus chapters for each Class 11 / 12 switch, with Botany / Zoology sections for NEET;
  - each chapter's first subtopics, subtopic and Wit Card counts, seen progress rings and favourite stars;
  - and, under each variant, **its Wit Card**: the first real card of Laws of Motion or Cell: The Unit of Life.
- Rows and tiles open the real chapter page.

**The variants** (code: `src/designlab/`, tokens: `theme.ts` → `lab`)
- **A. Deep Jewel Header**
  - A rich jewel panel in the subject's hue (deep sapphire Physics, deep emerald Biology; amethyst, amber-bronze and rose-plum are ready for the other subjects).
  - The panel has a soft top gloss and a luminous rim, and holds the eyebrow, the title, a frosted Class switch with a pearl pill, and progress.
  - Chapters below are pearl glass cards.
  - The Wit Card wears a jewel strip on top.
- **B. Ink & Pearl**
  - The whole page sits on a deep, subject-tinted teal-indigo field, in the light theme too.
  - Chapters are bright, opaque pearl tiles with a top sheen and a soft drop shadow: a light selection on a darker shade.
  - In navy, the tiles are frosted light glass with white text.
  - The light card gets an opaque pearl backing so it stays crisp on the field.
- **C. Gem Grid**
  - A frosted darker strip holds the title, the Class switch and the filters (All · With Wit Cards · Favourites).
  - Chapters are a 2-column grid of glass tiles, each tinted by a different gem hue (sky, violet, amber, green, rose in turn), with an icon chip, a progress ring and counts.
  - The card is gem-tinted.
- **D. Water Glass**
  - A pearl-aqua page.
  - The selection panel is a deeper, water-like frosted teal sheet, with a diagonal refraction band, a luminous rim and a bright top edge.
  - The list is lighter pearl glass, with the subject's hue only in the markers and rings.
  - The card is teal-tinted.

**Rules checked**
- **Shots:** `phase34d/shots/` has 64 shots: 4 variants × JEE / NEET × light / navy × 390 / 340, each as the selection and as its Wit Card. There are also contact sheets `sheet_<V>_<width>[_card].jpg`.
- **Nothing cut:** 0 text elements are clipped in any of the 64. Every name wraps, with no ellipsis.
- **Contrast:** 0 fails in 788 texts.
  - Body text is ≥ 4.5:1 and large text ≥ 3:1. Deep fields carry white text only, and light pearl carries the theme's ink.
  - Two fixes got here: B's light card first showed the field through its glass (17 fails), so it got a pearl backing; D's water sheet was made a little deeper (4 fails on "Class 12").
- **Motion:** only the press scale, which follows Reduce Motion.
- **Live screens untouched.** Only two existing files changed:
  - `theme.ts` gained the `lab` tokens, added only.
  - `SubjectScreen.tsx` now exports its `useSeenByChapter`; that is the only change.
- **Home:** pixel diff **0** at 340 and 390, light and dark, against the same build without 34d.
  - A first baseline shot at 340 differed in faint blur noise. A second baseline matched exactly.
- **Size:** the lab is about 33 KB of source in its own route files. Its bundle size wasn't measured.

## Pocket 2: Polish sweep (each fix isolated)
1. **Rank: long branch names at 340.**
   - **Round tables** (`src/jl/rank/Rounds.tsx`): the branch name had a 4-line clamp in a fixed 62-pt row, so JoSAA dual-degree names were cut.
     - Now the name wraps in full. Its row grows to fit (text height + 16, never below 62), and the round cells and "2025" cell beside it grow to the same height.
     - Ordinary rows are unchanged at 62 pt.
   - The same clamps were lifted on branch names in TargetMarks (2 lines), CutoffList (3), XLists (3), XTools (3), CollegeBranches (2) and CompareColleges (4). All are flexible-height rows.
   - **Proof:** at 340×720, 7 college sheets (rank 9 000) showed 67 branch names with **0 cut**. The longest, a 5-year dual-degree MBA name, sits whole in a 112-pt row.
2. **Rapid Fire "+" (2.49:1).**
   - The white "+" on the top strip's coins / gems buttons and the lobby's add button sat on `arena.teal` #14B8A6.
   - Those two fills now use `arena.tealPlus` #10A293, the same teal a shade deeper, which gives **3.18:1**.
   - Nothing else uses it.
3. **Flaky tests** (test files only, no product change).
   - `test_phase18::test_cup_night_with_qa_clock`
     - **Cause:** it set the QA clock to 19:59, then waited 60 s of real time for 8 pm. Its "this run's night" lookup accepted any night seated in the last 120 s, so a rerun could match the previous run's night.
     - **Fix:** `qa_at(19, 59, 57)` writes the QA row to the second (8 pm in 3 s). The lookup now accepts only nights that start at this run's 8 pm. The product's < 10 s draw check is unchanged.
     - The test now takes 17 s instead of 75 s. **6/6** runs in a row pass.
   - `test_phase20_t1_public::test_parallel_same_rid_and_failed_rid_reuse`
     - **Cause:** its 5 "parallel" buys went through the preview ingress, which can drop one of them (502) when the suite is busy.
     - **Fix:** they now race on the app server itself, released together by a barrier so they truly overlap. A failure reports each status.
     - **8/8** runs pass.
4. **Test-phone cleanup.**
   - **New tool:** `python -m features.accounts.cleanup_tests [--days 1] [--apply]`. It is a dry run unless `--apply` is given.
     - It deletes only `is_test` accounts older than N days, and never the fixed TEST accounts: their phones come from the git-ignored file, and without it the tool refuses to run.
     - It removes only the records that belong to those accounts alone. Shared duels, cups and gangs are kept.
   - **Applied:** **1 403** old tester accounts and their own records were removed (sessions 1 623, Rapid Fire profiles 1 091, friends 971, …). A second dry run finds 0.
   - **Free numbers:** tests now pick from a wide 6001xxxxxx range through `tests/phones.py`, and every account a test makes there is marked `is_test` when the run ends.
     - The narrow ranges that filled up (600002/3/6/8xxxx and 60000002xx) are gone from `test_phase3`, `test_phase13`, `test_phase14_merge`, `test_phase25` and `e1_tests/test_tscheck_dream.py`.
   - **Test:** `tests/test_phase34d_cleanup.py` (scratch database) checks that only the old `is_test` account goes. A new test account, a real one and a fixed one all stay, and so do shared duels.
- **Also:** while chasing the Cup Night flake I saw object-storage connect timeouts in the backend log. The Stories SVG fetch now gives up after 15 s instead of 60, so a storage outage can't hold the server's thread pool. Formulas are also cached in memory once fetched.

**Backend suite (run alone):** 355 passed in 11 min 47 s (354 before, plus the cleanup test). The fixed TEST accounts are all still present.
