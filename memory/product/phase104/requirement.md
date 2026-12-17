# Phase 104 · Launch and handover (G12 closed)

Phase version: phase-104
Context: production has been live at https://neetlive.ai since 14 Dec 2026, deployed from the Phase 103e-closed code. A read-only check found health ok on neetlive.ai and www, TLS valid and storage ok. Phases 105, 102 and 103b were built and closed on the preview afterwards, so they reach production only at the next redeploy. Plan rows: `../plan/FINAL_12_PHASES.md` › Phase 104. B, C and E were done by the owner (save, deploy, domain). Product definition: `../overview.md`.

## Overall goal
Bring production to the final closed code with one owner redeploy, and prove read-only that production is right. Then hand over everything, in plain words: what exists, every owner task and switch, every open item with its owner, how to resume work, and the final measured capacity. Finally, close G12 and the project.

## Functional requirements
- REQ-655 [always] A launch checklist (`memory/neetlive/LAUNCH_CHECKLIST.md`) shall list every launch step with its owner (owner / agent / platform / Witcircle), its status and its evidence.
- REQ-656 [always] A redeploy guide addendum shall tell the owner in plain Hinglish to save and redeploy so that Phases 105, 102 and 103b reach production, then run the read-only check script.
- REQ-657 [event] When the read-only production check script runs, the system shall use only GET requests to public routes (never a write, never a sign-in) and report:
  - health and version on neetlive.ai and www;
  - TLS validity;
  - the canonical host;
  - sitemap and robots on the real domain;
  - the IndexNow key file (if the owner has set the key);
  - the public switch states (Rapid Fire hidden, series "coming soon", feed 503 off);
  - 0 TEST fixtures visible in public catalogues;
  - a fingerprint showing whether production runs the Phase 103b code (e.g. the 404 page carries the new Hinglish copy, or the openapi path count via a public build marker).
- REQ-658 [unwanted] If any production check fails, then the script shall name the check and the plain next step (redeploy / owner setting / Emergent Support), and shall never try to fix production itself.
- REQ-659 [always] Owner-only production steps shall be given as a plain checklist the owner can tick:
  - first owner sign-in;
  - first real paper via the handbook and the content check;
  - first real student test;
  - live-day dashboard visible;
  - Search Console verification and sitemap submission;
  - the Witcircle / Wit Card connect day, only when their keys arrive.
- REQ-660 [always] The handover record (`memory/neetlive/HANDOVER.md`) shall cover:
  - what exists and where (code, docs, suites, tools);
  - how to run every check;
  - every owner switch with its default;
  - every owner task (handbook link);
  - open items with their owners (platform, Witcircle, Wit Card, owner);
  - how to resume work (resume notes, suites, fixtures, disposable-DB rules).
- REQ-661 [always] The final capacity statement shall separate measured from estimate:
  - the pod ceiling of about 2,000 full-flow students;
  - 0 lost answers and 0 score differences;
  - 10M as a design target with the infra gap list.
- REQ-662 [always] The final changelog shall summarise Phases 91–105 in plain words.
- REQ-663 [event] When the final smoke test runs on the preview, every critical student and owner journey shall pass:
  - sign-in → paper → submit → result /720 → leaderboard;
  - Student Choice;
  - Super Admin home, content check, handbook, live-day room, Witcircle / Wit Card cards.
- REQ-664 [always] G12 shall be recorded closed with evidence links, and the project marked closed in the resume notes.
- REQ-665 [always] This phase shall change no app behaviour. Only docs, read-only scripts and records are added.

## Quality requirements
```
Q-91 Tag: Safety.ProductionReadOnly
     Scale: non-GET requests or signed-in requests sent to production by any agent tool
     Meter: script code review + request log of the script
     Must: 0
     Plan: 0
Q-92 Tag: Launch.ProductionChecks
     Scale: failing read-only production checks after the owner's redeploy
     Meter: prod_check104 script
     Must: 0 (owner-side items listed separately)
     Plan: 0
Q-93 Tag: Handover.Completeness
     Scale: owner switches / owner tasks / open items / suites missing from HANDOVER.md
     Meter: cross-check against switch list, OWNER_TASKS_P102, PENDING_OWNER, REGRESSION_SET
     Must: 0
     Plan: 0
Q-94 Tag: Regression.Final
     Scale: failing suites in the final regression and smoke
     Meter: guards + e1_tests + smoke
     Must: 0
     Plan: 0
```
