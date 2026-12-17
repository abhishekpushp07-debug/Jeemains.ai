# Phase 104 journeys · launch and handover

- id: JRN-573
  steps: Read LAUNCH_CHECKLIST.md.
  expected: Every launch step has an owner, a status and evidence. Domain, deploy and save are marked done. The redeploy for Phases 105 / 102 / 103b is marked as the owner's next step.
- id: JRN-574
  steps: Read the prod_check104 script, then run it against https://neetlive.ai.
  expected: The script sends only GET requests to public routes. It reports health and version for neetlive.ai and www, TLS, canonical, sitemap, robots, the IndexNow file state, the public switch states, 0 TEST fixtures visible, and whether production runs the 103b code. Anything not yet true is named with its next step.
- id: JRN-575
  steps: The owner reads the redeploy addendum and the owner production checklist.
  expected: Plain Hinglish steps: save → redeploy → run or ask for the check, then first owner sign-in, first real paper, first student test, live-day room, Search Console, and connect day when the keys come. (human)
- id: JRN-576
  steps: Read HANDOVER.md.
  expected: It covers what exists and where, how to run every check, every switch with its default, every owner task, open items with their owners, and how to resume. It cross-checks with 0 missing items.
- id: JRN-577
  steps: Read the final capacity statement and the final changelog.
  expected: Measured and estimate are labelled: ≈2,000 full-flow students on the pod, 0 lost answers, 0 score differences, and 10M is a design target with its gap list. The changelog covers Phases 91–105 in plain words.
- id: JRN-578
  steps: Run the final smoke test on the preview.
  expected: Sign-in → paper (180 Q, 4 subjects) → submit → result /720 → leaderboard, then Student Choice. As owner: Super Admin home, content check, handbook, live-day room, Witcircle and Wit Card cards. All pass with 0 console errors.
- id: JRN-579
  steps: Run the full regression (guards, e1_tests, all iso suites, Witcircle byte-diff, yarn build) and read G12.
  expected: All green. G12 is recorded closed with evidence links, and the resume notes say the project is closed.
