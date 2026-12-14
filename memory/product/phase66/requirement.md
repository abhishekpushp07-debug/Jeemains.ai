# Phase 66 · High Chance and Score 650, full depth (covers old Phases 66–70) · G7 part 2 of 3

Phase version: phase-66
Context: `../overview.md` › "Lean re-plan" and "Witcircle model"; checklist: `../plan/G06_G07.md` › Phases 66–70. Use their pocket lists pocket by pocket. This is a full-depth phase.

What earlier phases delivered:
- **Phase 63:** the engines quick-check (`g7_engines_iso63` 40 / 40). It fixed the Solution button being refused on every NEET paper. Routes are 498 / 542.
- **Phase 29:** High Chance uses the NMC units (P 20 / C 20 / B 8 / Z 8), and 13 HC screens use the home exam.
- **Phases 23, 26 and 28:** High Chance caps at 180 / 45 a subject.
- **Score 650:**
  - Profile-driven rules: 180 questions, 45 a subject, MCQ only, no figure rule.
  - The Score 650 student screen works where content exists and shows a calm "mocks are being prepared" otherwise.
  - The OWNER Score 650 page is still "coming soon", because NEET release import wasn't built.
- **Matched for NEET** is deferred to G8.

Why full depth: High Chance and Score 650 are NeetLive's flagship practice products. Their admin is where NEET truly differs (four subjects, NEET banks), and the paid-AI reading guards protect money.

## Overall goal
1. **High Chance admin I and II, and High Chance for students** work completely on NEET:
   - four per-subject "khula" switches (all Off by default)
   - list uploads (whole PDF up to 100 MB, per subject, machine cut by PHY- / CHE- / BOT- / ZOO-)
   - the Tag Bank, Excel in / out with an undo
   - chapter gaps against the NMC units and "Theek karo"
   - weightage, fix, mining, and coverage per subject
   - students build a mock of up to 180 (45 a subject) from opened subjects. Scored +4 / −1 / 0 with no rank and no Dream meter. Same request gives the same paper, within daily limits.
2. **Score 650 admin** comes out of "coming soon":
   - two series tabs, named "Series 1" and "Series 2" until the owner names them
   - counts, and the "Series students ko dikhe" and "Fresh paper (weightage) chalu" switches (both Off)
   - the bank PDF plus DNA Excel, a dry run, the DNA join by Question ID, the double-cut check
   - original mocks at 180 questions / 180 min / +4 / −1, MCQ only
   - Crop Pass, recipe and samples, and Live
   - all proven with a synthetic TEST NEET bank
3. **Score 650 for students:**
   - the series list and original mocks
   - a fresh weightage paper whose hard rules are never relaxed
   - start → submit → result and analysis, tags, solutions
   - Misfire includes Score 650
   - the Home card named "Score 650"
   - "Score 200" never shown on student paths

## Money and safety rules (non-negotiable)
- **"AI se padho"** stays paid and owner-press only. The cost is shown first, a daily page limit applies, it stops after 3 bad answers, and every press is audited. In tests it is **MOCKED** with the TEST stub, with a test proving the cost display is accurate. No real spend in this phase.
- **No AI** in machine cutting or reading.

## Witcircle
For each of High Chance and Score 650, write the supply-shape note in `APP_CONTRACT_NOTES.md`: the student "doors", paper ids plus revisions, and pictures by hash URL. These feed G9.

## How to run it
Split into three parts, each with a clean save point and gate note:
- **66a:** High Chance admin I and II.
- **66b:** High Chance students and the Score 650 admin.
- **66c:** Score 650 students, walks at 340 px, 390 px and laptop in light and dark, guards, and the independent test.

Make synthetic TEST banks with the existing makers. The preview keeps every HC and Score 650 switch Off afterwards.

Same rules as before:
- guards via `p62_guards.sh` (including `g7_engines_iso63`)
- routes ≥ 498 / 542 with none removed
- speed ≤ +5% (interleaved)
- Hinglish labels unchanged
- the preview compiling at every step
- the two old `t200_*` suites that need missing JEE PDFs are replaced by NEET TEST fixtures, or explained

The owner's real HC list, Score 650 banks and series names go in `PENDING_OWNER.md` (non-blocking).

## Functional requirements
- REQ-383 [always] High Chance admin shall run every listed control for four subjects, with all switches Off by default and every paid-AI guard intact (mocked in tests).
- REQ-384 [always] High Chance students shall build mocks of up to 180 (45 a subject) from opened subjects only, with no rank or Dream, deterministic papers, daily limits and calm empty states.
- REQ-385 [always] The Score 650 admin shall be fully usable for NEET (not "coming soon"), proven with a TEST bank from dry run to Live.
- REQ-386 [always] Score 650 students shall get original and fresh weightage papers with hard rules never relaxed, correct scoring, solutions, and Misfire inclusion.
- REQ-387 [always] No "Score 200", "JEE" or "AI" on student paths. The owner screens use NEET words.
- REQ-388 [always] The contract notes shall be written. Suites, walks and guards green. Routes ≥ 498 / 542. Speed ≤ +5%.

## Journeys
- id: JRN-358
  steps: As owner, open High Chance admin; open only Botany; upload a TEST HC list PDF; machine-cut by labels; run "AI se padho" (stubbed) and check the cost shown first; apply a tags Excel, then undo it; run the gaps report and "Theek karo".
  expected: Each control works for 4 subjects. The cost is shown before the press. The stub spends nothing. Undo restores. The gaps use the NMC units.
- id: JRN-359
  steps: A TEST student opens High Chance, builds a 45-question Botany mock, repeats the same request, takes it and submits.
  expected: Only Botany is offered. The same paper comes back for the same request. Scored +4 / −1, with no rank and no Dream. Daily limits are respected.
- id: JRN-360
  steps: Close all HC subjects; the student reopens.
  expected: No HC box.
- id: JRN-361
  steps: As owner, open Score 650 admin; load the TEST bank PDF and DNA Excel; dry run; Crop Pass "sab ek saath"; samples; make two mocks Live; keep the switches Off; then turn on "Series students ko dikhe" on a TEST copy.
  expected: Not "coming soon". The dry run and the DNA join report correctly, and the double-cut check passes. The mocks are 180 / 180 min / +4 / −1. Hidden while Off, and shown once On.
- id: JRN-362
  steps: A TEST student takes a Score 650 original mock and a fresh weightage paper; checks the result, analysis and solutions; opens Misfire.
  expected: Correct scores, with the hard rules held (45 a subject, MCQ). Misfire includes Score 650 mistakes. The Home card reads "Score 650".
- id: JRN-363
  steps: Walk all HC and Score 650 student and owner screens at 340 px, 390 px and laptop, light and dark.
  expected: NEET words, no "Score 200" or "AI" for students, no sideways scroll, no console errors.
- id: JRN-364
  steps: Check the contract notes; run the suites and the guards; count routes; run the speed comparison.
  expected: Present. Green. Routes ≥ 498 / 542. Speed ≤ +5%.
