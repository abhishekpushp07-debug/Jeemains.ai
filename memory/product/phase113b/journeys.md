# Phase 113b journeys: Light & Lightning

superseded: none.

- id: JRN-11351
  steps: Start the speed harness and a full suite, and at the same time probe the main public APIs 60 times.
  expected: p95 ≤ 300 ms and no request over 2 s.

- id: JRN-11352
  steps: Fetch the colleges index, catalog, syllabus and a state view twice, the second time with If-None-Match.
  expected: The first fetch is compressed (gzip/br). The second is 304 with 0 body bytes.

- id: JRN-11353
  steps: Open Home, the Physics subject, Colleges, Match setup, Rank, Quiz and Me, and pixel-compare them with Reduce Motion on, light and dark.
  expected: 0 differing pixels. Every icon and glyph is identical after the icon-font and font-subset change.

- id: JRN-11354
  steps: Build the production web export and the Android export.
  expected: The size table shows the web initial JS ≤ 560 KB br, bundled assets ≤ 2.0 MB, and the Android JS bundle and estimated download smaller than before.

- id: JRN-11355
  steps: Search the code for every removed dependency, and run the app (web + Expo Go).
  expected: No imports remain, the app starts clean, and there is no notification permission prompt.

- id: JRN-11356
  steps: Play a Match round with sounds on, an RF round, open a Formula story, and share a card.
  expected: Everything works and sounds play (recompressed). Goldens 86/86, and the Speed Score is not lower.
