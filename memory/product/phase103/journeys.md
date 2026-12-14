# Phase 103 (essentials) journeys · launch safety

- id: JRN-526
  steps: Run the three inherited suites (iter105, iter135, exam_pack_check), then read DECISIONS.md › Phase 103.
  expected: Each suite is green or retired. Every retired test has a written reason, and the JeeLive behaviour it guarded is still proven by a named green suite.
- id: JRN-527
  steps: Sign in as a TEST student and call every owner-only route. Then call them again with no session.
  expected: Every owner route answers 403 to the student and 401 with no session. 0 routes leak data. The owner still gets 200 on the same routes.
- id: JRN-528
  steps: Read SECURITY_REVIEW_P103.md and the privacy note.
  expected: Owner doors, uploads, storage, feed and relays are each reviewed, with each finding marked fixed (with its test) or recorded with a reason. The privacy note lists each personal field, its collection and how long it is kept.
- id: JRN-529
  steps: Run the backup drill on a seeded disposable TEST DB.
  expected: Export → restore into a second disposable DB gives identical counts and content hashes for every collection. A deliberately corrupted restore makes the drill fail and name the collection. The preview DB is never touched.
- id: JRN-530
  steps: Seed a disposable DB with TEST fixtures plus a few non-TEST documents, then run the TEST cleanup command.
  expected: All TEST fixtures are gone and every non-TEST document remains. A run that would hit a non-TEST document stops before writing and prints its ids.
- id: JRN-531
  steps: Start the backend in production mode against an empty disposable DB.
  expected: No TEST student, paper, series or guide is created. The landing and sign-in pages load with calm empty states.
- id: JRN-532
  steps: Read the switch list, then open the preview as a student.
  expected: Every switch shows its decided default, and the preview matches it: Rapid Fire hidden, Play Store badge hidden, NEET series "coming soon", Witcircle feed / relay off, Redis / CDN in fallback, Student Choice tile visible.
- id: JRN-533
  steps: Run the full student journey (sign in, start a NEET paper, answer, submit, see the 720 result, PDF, share picture, board), then scan the logs.
  expected: The journey passes exactly as before. 0 PIN / key / signature / full phone matches in the logs.
- id: JRN-534
  steps: Open the main student screens and owner screens at 390 and 1440.
  expected: 0 console errors on landing, sign-in, home, player, result, leaderboard, Student Choice, Super Admin home and the live-day control room.
- id: JRN-535
  steps: Read the dependency audit and the production config checklist.
  expected: Vulnerable packages are listed with severity, and any upgrade is proven behaviour-safe. Env variables are names only (no values). Storage root, CORS and domains (neetlive.ai, www) are listed.
- id: JRN-536
  steps: The owner reads the Hinglish deploy guide.
  expected: Plain steps for saving to GitHub, pressing Deploy and the first read-only check (health, sign-in page, Super Admin sign-in), with no unexplained technical word. (human)
- id: JRN-537
  steps: Run the deployment health check.
  expected: Deploy-ready with 0 blocking items. Any owner-side item (DNS, keys) is listed as non-blocking.
- id: JRN-539
  steps: List the Mongo databases, run the disposable-DB cleanup command, then list them again.
  expected: 0 leftover `tejas_isolated_*` DBs remain (except those held by a running suite). The preview DB and every other non-isolated DB are untouched (same names, same counts).
- id: JRN-538
  steps: Full regression (guards, e1_tests, all Phase 93–101 suites, journey P92, A/B speed, yarn build).
  expected: All green, including the formerly inherited suites. Speed ≤ +5 %. Response bodies, scores, words and testids are unchanged.
