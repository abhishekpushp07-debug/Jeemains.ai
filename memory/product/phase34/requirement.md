# Phase 34: Stories — JEELIVE's exact viewer + formula/fact content pipeline

Version: phase-34. Product rules: `../overview.md` (F-29, F-30, F-48; "Phase plan after Colleges" → Phase 34). Reference code: `/app/jeelive_reference/frontend/src/stories/` (Ring, StoriesRail, Viewer, SlideCard, JewelCard, SoonCard, StoryPage, parts, seen, taps, slides, config) and `backend/stories.py`; JEELIVE design notes `root/design_guidelines_stories.md`, `root/handoff/partner_book/parts/90_stories.md` (+ shots s01–s06).

## Scope
- 34a (backend): story content format `story.v1`, checker, importer (command line), LaTeX → SVG pre-render on our server (stored in Emergent Object Storage, light & dark variants), read API, and a ChatGPT prompt kit for the owner (`/app/content_kit/stories/`: README + prompt). A small checked sample: 10 slides for each JEE ring (Physics/Chemistry/Maths × 11/12) and each NEET ring (Physics/Chemistry/Botany/Zoology × 11/12).
- 34b (app): port JEELIVE's viewer **exactly** (rings with seen state, full-screen viewer, cube turn between stories, tap left/right, hold to pause, swipe down to close, progress bars, opens at the first unread slide, timings as in the reference). Home's existing rings (after the Dream ring) open their story; Home's look stays pixel-identical. Empty rings keep "soon".

## story.v1 (one file per ring)
`{format:"story.v1", exam:"JEE|NEET", subject, class:11|12, slides:[{id, kind:"formula|fact|concept", title, latex?, text, note?, chapter, source?}]}` — target 200 slides per ring (final content phase, owner via ChatGPT). Checker: valid LaTeX that renders, text ≤ 220 chars, title ≤ 60, chapter in our syllabus, no duplicates, no placeholder/AI text.

## Quality
- Q-310 Parity: no unexplained differences from JEELIVE's viewer (side-by-sides vs partner_book shots).
- Q-311 Formula crispness: every sample formula renders as SVG, readable at 340 in light and navy; 0 render failures.
- Q-312 Speed: ring tap → first slide ≤ 300 ms (Plan 150), next slide ≤ 100 ms, at CPU 4× production export.
- Q-313 Lightness: app JS ≤ +60 KB (Plan 40); no maths library in the app.
- Q-314 Isolation: Home pixel diff 0 outside ring states; earlier tests pass; Reduce Motion turns off the cube turn.
