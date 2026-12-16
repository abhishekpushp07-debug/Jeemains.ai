# Phase 49: Journeys

- id: JRN-643
  steps: On the production web export with Lighthouse mobile, audit Colleges home, AIIMS New Delhi's college page and IIT Delhi's story, 3 runs each.
  expected: The median Performance score is at least 92 on each route.

- id: JRN-644
  steps: On a low-end profile (4× CPU, Fast 3G), open 5 colleges for the first time.
  expected: Cover + first section appear within 1 s each. The first photo appears within 1.2 s.

- id: JRN-645
  steps: Go back and open the same 5 colleges again. Then turn the internet off and open them once more.
  expected: Content within 300 ms and photos within 200 ms, from the phone's cache. Offline they still open with their photos.

- id: JRN-646
  steps: Swipe through every tab of 2 colleges.
  expected: The next tab's photos are already loaded when you arrive. There is no blank flash. Tab taps still meet the 43c budget (p95 ≤ 100 ms).

- id: JRN-647
  steps: Soak test: open 30 colleges one after another, swipe every section, go back each time.
  expected: 0 crashes, 0 red screens, 0 page errors. Heap growth ≤ 20 MB.

- id: JRN-648
  steps: Make one college's section data broken on purpose (in a scratch copy or a TEST- record), then open it.
  expected: A friendly error card shows for that section, and the rest of the college and the app keep working.

- id: JRN-649
  steps: Read the picture sizes and the API diff.
  expected: Image variants are within 8 / 40 / 90 KB at p95. No college's facts, sections or photo choice changed (only the encoded file sizes).

- id: JRN-650
  steps: Read the Fast mode note and open the app with it in Expo Go (owner, Android).
  expected: One clear line tells the owner how to open Fast mode. The Colleges section feels fast, with no crash. Owner score ≥ 85 / 100, target 92. (human)

- id: JRN-651
  steps: Re-run the regression: Home, Rapid Fire, Rank, Chapter Stories, Dream, Compare, the saved checks, the release double-load.
  expected: All work as before with 0 page errors. Restarts during the phase are listed with their reasons.
