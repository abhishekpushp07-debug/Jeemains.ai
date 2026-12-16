# Phase 43c: Journeys

- id: JRN-593
  steps: Run the release export.
  expected: The bundle has every published, non-test college (the 5 pilots included) with a manifest of counts and sha256. test-engineering, test-medical, test-max and test-v3 are not in it.

- id: JRN-594
  steps: Deploy dry-run: load the bundle into an empty scratch database, then load it again.
  expected: The first load gives counts equal to the manifest. The second load changes nothing and says "already applied".

- id: JRN-595
  steps: Load a bundle holding an older version of IIT Bombay into a scratch database that has the newer one. Then try a bundle with a wrong sha256.
  expected: IIT Bombay keeps the newer version. The tampered bundle is refused with a logged reason and nothing changes.

- id: JRN-596
  steps: Load a bundle in which one picture key is missing from storage, then open that college.
  expected: The loader reports the missing key. The tab shows the honest photo fallback, never a broken image.

- id: JRN-597
  steps: Run the server in production mode against the dry-run database and ask for test-engineering, test-max and the colleges index.
  expected: Each test college answers 404. The index has no test-marked rows. The 5 pilots open normally.

- id: JRN-598
  steps: On the production web export with a low-end Android profile (4× CPU, Fast 3G, 360×740), open IIT Bombay and AIIMS New Delhi and tap through 50 tabs.
  expected: Tap to next tab p95 ≤ 100 ms. Section swipes show at most 2 frames over 50 ms. The cover appears within 1.2 s on each of the 5 pilots.

- id: JRN-599
  steps: On the same profile, open the 5 pilots one after another and go back each time. Then fast-scroll Colleges home to the end.
  expected: Heap growth ≤ 15 MB. 0 frames over 50 ms at p95 during the scroll. Each photo request matches the screen width.

- id: JRN-600
  steps: Compare the Home first-load size before and after 43c.
  expected: Within 1 %. The Colleges code loads only when Colleges or a college is opened.

- id: JRN-601
  steps: Cause a college-route error (an unknown section key), then read the server error log.
  expected: One line with route, status, error and time, and no personal data. The user sees the existing friendly error, and the app doesn't crash.

- id: JRN-602
  steps: Follow batch_workflow.md to dry-run one 25-college batch end to end (no import).
  expected: Every command in the doc works as written. The numbers report and the ledger appear as described.

- id: JRN-603
  steps: Re-run the regression: the 5 pilots, Home, Colleges (both streams), search, Dream, Compare → College world / Cut off, Rapid Fire, Rank, Chapter Stories.
  expected: All work as before, with 0 page errors.

- id: JRN-604
  steps: Owner, after Deploy, on his own Android phone: open IIT Bombay and AIIMS New Delhi, swipe through every section, tap through tabs.
  expected: The owner says it is smooth, with no stuck screen and no header overlapping the tabs. (human)
