# Phase 103b · Final quality sweep (the deferred Phase 103 pockets)

Phase version: phase-103b
Context: production is live at https://neetlive.ai. A read-only check on 14 Dec 2026 found `/api/health` ok on neetlive.ai and www, TLS valid and the storage root ok. Phases 101, 103e, 105 and 102 are closed. This phase covers the Phase 103 pockets deferred by the owner's "safety first, then deploy" decision: `../plan/FINAL_12_PHASES.md` › Phase 103 rows A, E, G, H, I, K, Q, R, S, U, V, X (B, C, D, F, J, L–P were done in 103e). Product definition: `../overview.md`.

## Overall goal
Prove, screen by screen, that NeetLive matches JeeLive's parity and quality, without changing a single working behaviour. That covers:
- accessible;
- the right words;
- the right brand in light and dark;
- calm 404 / empty / error states;
- as fast and as light as at the start of G11;
- account deletion working;
- JeeLive untouched.

## Functional requirements
- REQ-643 [always] A parity table shall list every JeeLive tool and student screen against its NeetLive status (same / NEET-adapted / deliberately hidden with switch / replaced), with 0 rows "missing".
- REQ-644 [event] When a TEST student deletes their account, the system shall remove or anonymise their personal data as the privacy note states, sign them out, and stop them signing in with the old PIN.
- REQ-645 [event] When the owner restores the account within the allowed window, the system shall bring back the account as the existing "Wapas lao" flow does.
- REQ-646 [always] Student screens shall have the following, with each fix minimal and listed:
  - labels on every input and icon button;
  - text contrast ≥ 4.5:1 (≥ 3:1 for large text);
  - a visible keyboard focus;
  - tap targets ≥ 44 × 44 px at 390.
- REQ-647 [always] Student-visible text shall contain none of JEE, IIT, JoSAA, BITSAT, Maths, shift, or "AI" as a student-facing claim. Owner-only screens and the code are excluded. Each finding shall be fixed in place, or recorded with a reason when it is a deliberate owner-approved term.
- REQ-648 [always] Every screen shall use the NeetLive logo and colours, keep the teal glass limited to its decided places, and render correctly in light and dark mode.
- REQ-649 [event] When a student opens an unknown URL, a removed paper, an expired link, or a screen while the server is down or slow, the system shall show a calm Hinglish state with a way back, and never a blank page or raw error.
- REQ-650 [always] Every measured student path p50/p95 shall be no slower than +5 % against the start-of-G11 baseline, and every page's first-load weight shall be no heavier than the Phase 92 record.
- REQ-651 [always] A screen walk of every student and owner screen at 340 / 390 / 1440, in light and dark, shall show 0 console errors, 0 horizontal scroll and 0 broken layouts.
- REQ-652 [always] All JeeLive suites shall give the same results as on the 103e-closed tree (JeeLive unchanged).
- REQ-653 [always] PENDING_OWNER.md shall be merged into one plain-Hinglish list of what only the owner can do, each item with where and how:
  - Witcircle and Wit Card keys;
  - series dates;
  - Search Console;
  - IndexNow;
  - infra accounts for 10M;
  - the production owner password.
- REQ-654 [always] No fix in this phase shall change scores, response bodies, routes, testids or the meaning of any Hinglish copy. Only real defects are corrected, and each is listed with a before/after.

## Quality requirements
```
Q-85 Tag: Accessibility.StudentScreens
     Scale: axe-core serious/critical violations on student screens at 390
     Meter: axe scan in the screen walk
     Must: 0 critical
     Plan: 0 serious
Q-86 Tag: Words.Student
     Scale: forbidden-word hits on student-visible text (not owner-approved)
     Meter: word scan over rendered student screens + student copy files
     Must: 0
     Plan: 0
Q-87 Tag: Performance.SpeedFinal
     Scale: worst p50 change per student path vs the start-of-G11 baseline
     Meter: ab93 paired runs vs the recorded baseline
     Must: ≤ +5 %
     Plan: ≤ 0 %
Q-88 Tag: Performance.WeightFinal
     Scale: first-load JS+CSS gzip per route vs the WEIGHT_P92 record
     Meter: build stats
     Must: ≤ P92
     Plan: ≤ P92
Q-89 Tag: Quality.Walk
     Scale: console errors + horizontal scroll + broken layout across the walk (every screen × 3 widths × 2 themes)
     Meter: walk script (Playwright)
     Must: 0
     Plan: 0
Q-90 Tag: Regression.JeeLive
     Scale: JeeLive suite result differences vs the 103e-closed tree
     Meter: JeeLive suites run on both trees
     Must: 0
     Plan: 0
```
