# Phase 139: NEET Match — syllabus-and-correctness tile check, restore in-syllabus sets, p-Block, all chapters playable

Version: phase-139 v2 (31 Dec 2026). Builds on Phase 136 ([requirement](../phase136/requirement.md), [evidence](../phase136/evidence.md)).

**Policy correction (owner, 31 Dec):** "NCERT mein na likha ho lekin syllabus mein ho toh rakhne mein kya problem?"
- The owner is right. The app's own NEET-plus rule (overview, 20 Dec 2026) already allows verifiable beyond-NCERT content inside the **NMC NEET 2026 syllabus**, when it carries a **"Beyond NCERT" tag and a source line**. That covers:
  1. NMC topics dropped from the rationalised NCERT, grounded in the pre-2023 editions;
  2. NCERT Exemplar facts;
  3. facts from real NEET past papers.
- The "NCERT-only" rule used for Match in Phase 136 contradicted that and is **retired** for NEET Match.
- The scope is now the official NMC NEET-UG 2026 syllabus. NCERT is the preferred source, and nothing is accepted that is wrong, outside the syllabus, obscure trivia, a worked example or vague.
- p-Block (groups 13–18) is simply in-syllabus content from the pre-2023 NCERT. It is no longer an "exception".

Reviews so far: iteration_147 (2/40) and iteration_148 (3/40) failed, mostly on correct facts that are beyond NCERT. Under the corrected policy those count as fails only if they are **untagged**, out of syllabus, wrong or obscure.

Owner's budget decisions (31 Dec):
- up to $5 for the automatic check;
- $25 more for writing (Physics first);
- "saare chapter best banne chahiye": every chapter should become playable and excellent.

Start: 587 live NEET sets, 52/82 playable (Physics 5, Chemistry 16, Botany 17, Zoology 14), portal OFF. All spend is on the Emergent LLM key only.

## Functional requirements
- REQ-13901 [always] The system shall run an automatic tile check through the Emergent key, booked to `neet-match-ncert-check` with a hard cap of $5. For every live anchor and tile it returns one class:
  - (a) **NCERT**: stated in the rationalised NCERT, with the section;
  - (b) **Beyond NCERT, in syllabus**: correct, inside the NMC NEET 2026 syllabus topic of the chapter, and from a standard source (pre-2023 NCERT, Exemplar, NEET past paper, standard textbook), with the source;
  - (c) **Drop**: wrong, outside the syllabus, obscure trivia, worked example or vague;
  - (d) **Unsure**.
- REQ-13902 [always] The system shall get the NMC NEET-UG 2026 syllabus from the official source and map each NEET chapter to its syllabus topics before the check.
- REQ-13903 [always] The system shall calibrate the check first: known wrong / out-of-syllabus items and known worked-example or vague items are seeded "drop"; known NCERT tiles are controls; known beyond-NCERT in-syllabus tiles (for example "tocopherols", "Omne vivum ex vivo", the PYQ sets) are seeded "beyond". Bar: ≥ 90 % of drops caught, ≤ 15 % of good tiles wrongly dropped, ≥ 80 % of beyond items labelled beyond (estimate).
- REQ-13904 [event] When the check returns "drop" or "unsure", the builder shall confirm by hand ($0): drop the tile, or quarantine the set if fewer than 2 good tiles remain. It never deletes.
- REQ-13905 [always] The system shall tag every set containing a "Beyond NCERT, in syllabus" tile as Beyond NCERT, with a source line, and show a small "Beyond NCERT" chip on that set in the board (existing static style, like Stories' tag) (interpreted).
- REQ-13906 [always] The system shall re-check the sets quarantined under the retired NCERT-only rules and restore every one that is correct, in syllabus, and passes all other guards, tagged Beyond NCERT:
  - the 5 Beyond-NCERT PYQ sets;
  - the 15 "removed from rationalised NCERT" sets (What is Living, p-Block);
  - lab-manual sets whose topic is in the syllabus.
  Sets that are truly out of syllabus stay quarantined.
- REQ-13907 [always] The system shall update the import guard: new sets need class (a) or (b) tiles only, and (b) gets the tag automatically. The writer may use Beyond-NCERT cards that are in syllabus.
- REQ-13908 [always] The system shall write more p-Block Elements sets (in syllabus, pre-2023 NCERT, tagged) until the chapter has ≥ 10 live sets.
- REQ-13909 [always] The system shall report whether the app's JEE / BITSAT content covers p-Block groups 13–18 (Wit Cards, Rapid Fire, Match), with counts. Read-only.
- REQ-13910 [always] The system shall run writing round 4 on `neet-match-emergent-r4` with a hard cap of $25: Opus 5.5 writer, Haiku 5.5 first pass, Sonnet 5.5 strict, plus the tile check. It goes Physics first, then the remaining Chemistry and Zoology chapters, aiming at every chapter with ≥ 10 live sets.
- REQ-13911 [always] Before spending on Physics, the system shall diagnose why Physics yields few live sets, adapt the writer prompt, and prove it with a ≤ $2 pilot.
- REQ-13912 [event] When the check and the hand confirmation are done, a fresh independent 40-set review is run on a new sample. If ≤ 1/40 fail under the corrected policy, the system shall turn NEET Match ON in preview: playable chapters can start, and the rest show "Coming soon".
- REQ-13913 [unwanted] If the Emergent key reports a low balance, then the system shall pause with "Universal Key balance low", keep its checkpoints and book $0.
- REQ-13914 [always] The system shall keep JEE Match, BITSAT and all other features unchanged. It ships one revertible release per step, with integrity118 + bundlecheck118 + goldens 86/86 passing.
- REQ-13915 [always] (owner, 31 Dec: "Physics bhi banwa do, phir publish karenge") The system shall run writing round 5 for the 16 NEET Physics chapters still at 0 live sets, on a new bucket `neet-match-emergent-r5` with a hard cap of $20. It uses the same pipeline and hand review as round 4, and aims at every Physics chapter with ≥ 10 live sets.
- REQ-13916 [always] (owner, 31 Dec: "JEE Mains ke Physics NEET mein kaam nahi aayega?") Before writing new Physics sets, the system shall reuse published JEE Physics Match sets that map to the same NCERT chapter. Reused sets keep their JEE source card as provenance, pass the NMC NEET 2026 syllabus scope, the $0 guards, the chapter-wide two-fit check, the v2 tile check and a hand review, and are imported as NEET copies. The JEE sets stay unchanged. Round 5 writes only for the chapters still under 10 sets, within the same $20 cap.

## Quality requirements
```
Q-13901  Tag: Content.Correctness
         Scale: sampled live NEET sets with a failure (wrong pair, two-fit, fragment, obscure trivia, worked example, out of syllabus, beyond-NCERT fact without a tag)
         Meter: fresh independent 40-set review
         Must: ≤ 1 / 40
         Plan: 0 / 40
Q-13902  Tag: Check.Calibration
         Scale: drops caught / good tiles wrongly dropped / beyond items labelled beyond
         Meter: calibration run
         Must: ≥ 90 % / ≤ 15 % / ≥ 80 % (estimate)
         Plan: 100 % / ≤ 10 % / ≥ 90 %
Q-13903  Tag: Budget
         Scale: USD per bucket
         Meter: ledger
         Must: ncert-check ≤ $5; r4 ≤ $25; OpenAI / Anthropic $0
         Plan: ncert-check ≤ $4
Q-13904  Tag: Coverage.All
         Scale: NEET chapters with ≥ 9 live sets
         Meter: coverage.md
         Must: ≥ 70 / 82 (estimate)
         Plan: 82 / 82
Q-13905  Tag: Coverage.pBlock
         Scale: live sets in neet-chem-12-p-block-elements
         Meter: coverage.md
         Must: ≥ 9
         Plan: ≥ 12
```
