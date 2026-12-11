# Phase 36 · Chapter-wise books for 4 subjects (G4 "Content in", part 4 of 10)

Phase version: phase-36
Context: `../overview.md`; pockets: `../plan/G04.md` › Phase 36 (B–X) plus side pockets S1–S2; fixed A / Y / Z: `../plan/README.md`.

What Phase 35 delivered:
- Draft → preview → publish with picture proof (all 5 pictures checked in storage).
- Status menu with Scheduled / Off / Library.
- Key sudhaaro picker with a versioned re-grade, and rank and class stats following the corrected score.
- Student notes for changed keys.
- The publish / re-grade hold is lifted on NeetLive as a switchable site setting.
- Health `storage_root_ok`.
- Independent tests: iterations 393 and 394, 0 critical. Routes are 493 / 536.
- Speed: start and submit were +6–7% over Phase 34 with no change on those paths. Re-measure here.
- Picture first byte: 133 ms cold, 172 ms warm. Pictures aren't cached.

## Overall goal
Chapter-wise TEST books for Botany, Zoology, Physics and Chemistry go through ChapterSplit:
- split into chapters
- rename each to one of the 82 chapter names
- pick the subject per chapter
- mark the starts

Chapter tests are then created under Chapter-wise Tests, with Phase 28 minutes (P 1.4 / C 1.0 / B 0.8 / Z 0.8), and move from Draft to Live. An unknown chapter is held, and there's a fix flow for a wrong chapter. Chapter tests can go to the Library.

The Chapter-wise switch is Off by default: students see nothing new until the owner turns it On. It's tested On in TEST only. `chapter_books` records are written, the organiser worker is sealed, and the time per split is measured.

Side pockets:
- **S1 · Picture caching.** Question pictures are content-addressed (hashed), so they can safely carry long-lived immutable cache headers (e.g. `Cache-Control: public, max-age=31536000, immutable`), sent only for hash-named, non-private picture responses. A revision changes the name, so no stale picture is ever served. Never cache private originals or owner-only files. Measure first-byte before and after (cold and warm), and the browser's repeat-load count on a 180-question paper. This is a direct step toward the 10M-concurrent goal: picture bytes must be cacheable by browsers and any future CDN.
- **S2 · Speed re-check.** Re-measure start / submit with a median of 5. If they're still over +5%, profile those paths and root-cause it honestly (machine load vs code), recording the method.

Decisions:
- Same rules as before: re-run every guard (the G3 check, the fixture, reader / cutter / publish / scoring suites, Key sudhaaro), routes ≥ 493 / 536 with none removed, TEST data only, isolated databases, and the Hinglish labels unchanged.
- The owner's real chapter-wise book goes in `PENDING_OWNER.md` (non-blocking).

## Functional requirements
- REQ-317 [event] When the owner splits a chapter-wise TEST book, ChapterSplit shall allow splitting, renaming to the 82 names, picking a subject per chapter and marking starts.
- REQ-318 [event] When a split is saved, chapter tests shall be created under Chapter-wise Tests with the Phase 28 minutes, and `chapter_books` records written.
- REQ-319 [always] An unknown chapter shall be held. The fix flow shall correct a wrong chapter.
- REQ-320 [always] Chapter tests shall move Draft → Live and to the Library like mocks.
- REQ-321 [always] The Chapter-wise switch shall be Off by default (students see nothing new). With it On (TEST), students shall see the chapter list, start, submit and get a result.
- REQ-322 [always] The organiser worker shall be sealed (asserted). Time per split shall be measured.
- REQ-323 [always] Hash-named public pictures shall be served with immutable long-cache headers. Private / owner files shall never be cached. Before / after first-byte and repeat-load shall be measured.
- REQ-324 [always] The speed re-check shall be within +5%, or root-caused with its method recorded. Guards green. Routes ≥ 493 / 536.

## Journeys
- id: JRN-292
  steps: Generate chapter-wise TEST books for each of the four subjects; split each in ChapterSplit (rename, pick subject, mark starts) as owner at laptop.
  expected: Chapters are saved with the right names and subjects. Time per split is recorded.
- id: JRN-293
  steps: Include one unknown chapter name and one wrong chapter; use the fix flow.
  expected: The unknown chapter is held with a reason. The wrong chapter is fixed and re-saved.
- id: JRN-294
  steps: Open Chapter-wise Tests in Master; move one test Draft → Live, and another to the Library.
  expected: The tests exist with minutes 1.4 / 1.0 / 0.8 / 0.8 a question. The states work.
- id: JRN-295
  steps: With the Chapter-wise switch Off, a TEST student opens the hub.
  expected: Nothing new is visible.
- id: JRN-296
  steps: Switch On (TEST); the TEST student opens the chapter list at 390 px and laptop, then starts and submits one chapter test.
  expected: The chapter list is grouped by subject. The timer matches the minutes. The score is correct. No sideways scroll, no page errors.
- id: JRN-297
  steps: Assert the organiser worker is sealed; check the `chapter_books` records.
  expected: Network, files and secrets are refused. The records are present.
- id: JRN-298
  steps: Fetch a question picture twice and a private original once; load a 180-question paper twice in a browser.
  expected: The picture carries immutable cache headers and the original has none. The second load re-fetches no pictures. Before / after timings are recorded.
- id: JRN-299
  steps: Run every guard; count routes; run the start / submit speed median of 5.
  expected: Green. Routes ≥ 493 / 536. Speed ≤ +5%, or root-caused.
