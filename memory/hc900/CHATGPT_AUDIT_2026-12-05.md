# ChatGPT launch audit (owner's screenshot 850561.webp, 2026-12-05) — KEPT IN MEMORY, NOT INVESTIGATED YET

Owner (2026-12-05): "Abhi sirf Rapid Fire; lekin usko bhi memory me rakho." Nothing below was checked or changed. Treat every point
as a claim to verify read-only first; do not "fix" anything from it without the owner's go.

## What the screenshot said (Hindi, summarised faithfully)
- 9 Dec: capacity for 10 lakh concurrent Web + App users is NOT qualified. First launch gate: an answer saves, submit gives a
  receipt, the grade is right, solution and rank open on time. Capacity after that, on the same Web + App traffic mix.
- It read main@91adeae and App@d3d894: 1,201 files, 1,48,331 lines in selected ranges (not the whole repo).
- Three launch findings:
  1. **Matched shift papers and full mocks: answer-save mismatch.** In source, these papers' question-ID format does not match the
     common save / visit API. The existing test paper submits but does not check that the answer saved. If these modes are on at
     launch, need proof of an accepted save and a correct grade from both Web and the installed App.
  2. **AITS 9 Dec paper must be verified on the deployed release.** A 28 Nov repo note recorded zero ready papers on production.
     Needs the exact paper ID, approved key, readable crops and a current release-window manifest; AITS solution and rank fairness
     to be checked separately.
  3. **Web and App exam traffic reach one canonical backend.** App relay, login surge, answer saves, deadline submissions and
     result polling must be qualified together; older preview and Rapid Fire tests only prove their own small workloads.
- Its files (not in this repo): JLive_Deep_Launch_Audit_Plan_09Dec2026.pdf (55 pages, 100-point rubric, 11 cases),
  JLive_Master_Audit_Prompt_V2.txt, JLive_Pocket_Reading_Notes.txt (33 pockets), JLive_Source_Reading_Ledger.csv (9,151 paths).
- Its own limits: not every line read; all 26 phase scores "Unscored"; no app tests, live load or deployment changes made.

## When the owner says go (suggested order, read-only first)
1. Point 1 first (launch-critical): trace Matched shift + full-mock question IDs through save / visit / grade on a disposable DB.
2. Point 2: read-only production check of the 9 Dec AITS paper via the deployer tool (no writes).
3. Point 3: part of the capacity track already waiting on the hosting reply (see SPEED_PHASE1.md).
