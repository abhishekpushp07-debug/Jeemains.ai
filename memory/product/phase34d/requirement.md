# Phase 34d: Design Lab — chapter selection variants (owner picks), then polish sweep

Owner (12 Dec 2026): "Still your Wit Cards look monotonous. You need to think on that chapter selection part also. Maybe the background there should be different from the selection grid. Maybe for the lighter selection, we'd move towards a darker shade of something… You can also give me options to select from." Content work waits: the owner will supply colleges first, later one big detailed prompt (with examples) per content type, not chapter-wise.

## Pocket 1: Design Lab (hidden route, live screens unchanged)
A hidden route `/design-lab` (no link from any screen) shows the **subject / chapter selection screen** (Class 11/12 switch, section headers, chapter list or grid, subtopics, progress, favourites) in 4 variants, using real chapters, for **JEE Physics** and **NEET Biology**, each switchable light / navy, at phone width. Each variant also shows its matching **Wit Card** look (one real card), so the owner sees the whole feel.
- **A. Deep Jewel Header** — a rich, darker jewel-tone header panel in the subject hue (deep sapphire Physics, deep amethyst Chemistry, deep amber-bronze Maths, deep emerald Biology / Botany, deep rose-plum Zoology) holding title + Class switch + progress; chapters below as luminous pearl glass cards. Selection area clearly separated from the list.
- **B. Ink & Pearl** — the whole chapter page sits on a deep tinted field (dark teal-indigo gradient in light theme too, subject-tinted), chapters as bright, lucid pearl glass tiles that glow on it: light selection on a darker shade.
- **C. Gem Grid** — chapters as a 2-column grid of glass tiles, each with its own soft gem tint cycling through 5 calm hues, a small icon chip and progress ring; Class switch and filters on a frosted darker strip above.
- **D. Water Glass** — light pearl-aqua page; the selection panel is a deeper, water-like frosted teal glass sheet (refraction highlight, luminous rim), the list on lighter pearl; subject hue only in markers.
Rules for all: elegant, glassy, lucid, iPhone-like, crisp text (contrast ≥ 4.5:1, no text shadows in light, white text on dark fields), restrained motion, Reduce Motion respected, nothing cut at 340. Shots of every variant (JEE + NEET, light + navy, 390 + 340) in `phase34d/shots/`. Live screens, Home, Rapid Fire, Rank, Colleges untouched.

## Pocket 2: Polish sweep (known small defects)
1. Rank round tables at 340: very long JEE Advanced / JoSAA dual-degree branch names are cut → wrap (no ellipsis), inside Rank's look.
2. Rapid Fire arena "+" with 2.49 contrast → raise to ≥ 3:1 without changing the JEELIVE look visibly.
3. Flaky tests: `test_phase18` Cup Night clock window and `test_phase20_t1_public::test_parallel_same_rid_and_failed_rid_reuse` → make deterministic (frozen clock / proper sync), no product change.
4. Backend test phones: the 60000002xx range is used up by tester accounts → add a cleanup tool for `is_test` accounts older than 1 day and make tests pick free numbers.
Each fix isolated; backend suite green; earlier checks pass.
