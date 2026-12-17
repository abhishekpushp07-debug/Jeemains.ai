# Phase 103b journeys · final quality sweep

- id: JRN-563
  steps: Read `memory/neetlive/PARITY_TABLE_P103.md`.
  expected: Every JeeLive tool and student screen has a NeetLive status (same / NEET-adapted / hidden with its switch / replaced) and evidence, with 0 rows "missing".
- id: JRN-564
  steps: A TEST student deletes the account, then tries to sign in with the old PIN. The owner then restores it with "Wapas lao", and the student signs in again.
  expected: After the delete, the personal data is removed or anonymised as the privacy note states and sign-in is refused. After the restore, the account works again and its results are intact.
- id: JRN-565
  steps: Run the accessibility scan on the student screens at 390 and tab through sign-in, the player and the result with the keyboard.
  expected: 0 critical issues and 0 serious ones (Plan). Focus is always visible, every icon button has a label, and tap targets are ≥ 44 px. Fixes are listed.
- id: JRN-566
  steps: Run the words scan on every rendered student screen.
  expected: 0 hits of JEE / IIT / JoSAA / BITSAT / Maths / shift / student-facing "AI", other than listed owner-approved terms.
- id: JRN-567
  steps: Walk every student and owner screen at 340, 390 and 1440, in light and in dark.
  expected: The NeetLive logo and colours appear everywhere and teal glass only in its decided places. Dark mode is readable. 0 console errors, 0 horizontal scroll, 0 broken layouts.
- id: JRN-568
  steps: Open `/xyz-unknown`, a removed paper URL, and an expired share link, then load a student screen with the API stopped or slowed.
  expected: Each shows a calm Hinglish state with a way back. No blank page and no raw error text.
- id: JRN-569
  steps: Run the speed A/B against the start-of-G11 baseline and compare the build weights with WEIGHT_P92.
  expected: The worst p50 is ≤ +5 % and the weight per route is ≤ P92.
- id: JRN-570
  steps: Run every JeeLive suite on this tree and on the 103e-closed tree.
  expected: The results are identical.
- id: JRN-571
  steps: The owner reads the merged PENDING_OWNER list.
  expected: One plain-Hinglish list covers only what the owner must do (keys, series dates, Search Console, IndexNow, infra accounts, production owner password), each with where and how. (human)
- id: JRN-572
  steps: Full regression (guards, e1_tests, every iso suite through Phase 105, Witcircle byte-diff, journey P92, yarn build).
  expected: All green. Scores, response bodies, routes and testids are unchanged.
