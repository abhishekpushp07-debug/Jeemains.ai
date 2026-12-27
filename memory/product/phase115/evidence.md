# Phase 115 · RF NEET verification: evidence (27 Dec)

"NEET" and "NEET UG" are one exam (`wc.exam` = NEET). The whole $30 bucket (launch-rf-neet) went to RF NEET; **spent $21.80**.

| | |
|---|---|
| Calibration (REQ-11501) | A Biology set: 40 known-good verified + 40 seeded faults (wrong key, which also covers a wrong taxon or process statement as the key; two right options; explanation mismatch, which covers an NCERT mismatch). Text items with Flash: **40/40 caught, 4/40 good flagged**. Picture items, checked WITH their figure (the stored picture with its letter marks drawn as the app shows them): **40/40 caught, 4/40 good flagged**. A Pro probe of 120 Flash text passes flagged 4 real issues (2 out-of-syllabus, 1 wrong value, 1 other). The rest of the probe was picture questions read without their figure; those don't count. |
| Picture questions | 2,310 of the 3,207 pending NEET items are figure questions ("Which part is marked F?"). A text-only pass flagged 41 % of them as "ambiguous" (no figure), so those verdicts were thrown away and every picture item was re-checked with its image. |
| Result | **3,192 verdicts: 2,939 verified, 253 quarantined** (explanation mismatch, wrong value, wrong key, two right, notation). **15 held**: flagged, but quarantining them would take a chapter below 20 live, so they keep serving with the flag in the release log. Nothing deleted. |
| Minimum | Every chapter with ≥ 20 live NEET cards has ≥ 20 verified to serve. neet-chem-11-equilibrium has 19 of its own, but it also serves the JEE cards it shares, 594 verified. **42 NEET Physics/Chemistry chapters have fewer than 20 RF questions in total** (25 phy, 17 chem): that is a content gap, not a verification gap. They serve all they have. |
| Offline | Same verified-first phone deal as P114. |
| Release | `p115-rf-neet` (log + student notes in `phase110/releases/`), revertible with `content_build.quality revert p115-rf-neet`. |

| Independent test | Iteration 101: PASS. 32/32 of the listed tests, plus a new `tests/test_phase115_rf_neet_serving.py` (13/13). No quarantined card is ever dealt; verified-first holds; picture questions serve with their figure. Notes, not part of P115: the results screen's "credited" coins leave out the first-round bonus, and the Biology tab sits partly off-screen in the chapter sheet at 390 px. |
