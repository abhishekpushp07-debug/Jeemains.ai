# JEELIVE.AI app → website team (v11, 6 Dec 2026): speed and 1 lakh students

Nothing here needs a reply before the app goes on; each ask makes the app faster for every student without the app ever
keeping something it should not.

## What we measured (preview, TEST account, 5 Dec)
- Every website read answers `Cache-Control: private, no-store` and needs a sign-in, so the app server never shares one
  student's copy with another. We keep it that way.
- Your floor from our server is ~100 ms per call (a 404 takes that); the heavy reads take 300-990 ms:
  `exam-navigation/jee-main/catalogue` 600-990 ms (13.7 KB), `attempts/{id}/results` 740-980 ms, `my/tests` ~430 ms.
- Home makes 9 of your reads when it opens; a result page 18-23.

## What the app now does by itself (preview)
- While Home sits idle it reads, in one background lane and only when it has no fresh copy: My Tests (Completed, page 1),
  the JEE Main page and the first chapter list. Taps to those screens went from 1.0-1.4 s to ~0.2-0.3 s. That is at most
  3 extra reads per student per 10 minutes, the same reads the student would make on the tap.

## Asks (each optional, any order)
1. **Public, cacheable copies of what is the same for everyone**: the exam list, a chapter/mock catalogue without the
   student's own Start/Resume/Result state, the PYQ list, the Matched index. With `Cache-Control: public, max-age=60` (or
   your choice) and an `ETag`, our server would read each once a minute for all students instead of once per student,
   and answer `If-None-Match` with 304. The student's own state can stay in its own small private read.
2. **One Home read**: the 7-9 Home reads (`my/misfire/summary`, series + streak, `my/tests` progress, test pass,
   `catalog/exams`, `my/tests` completed, PYQ) in one answer, each part as today. One trip instead of nine.
3. **`ETag` on big private reads** (`catalogue`, `results`), so a student who opens the same page again gets a 304.
4. **Your plan for 1 lakh at once**: your rate limits per student/address, and the read and write rates you have tested.
   Our app servers carry no state a student needs alone and can be added freely; your side sets the ceiling.
