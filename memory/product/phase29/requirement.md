# Phase 29 · High Chance syllabus units (G3 "The exam", part 9 of 12)

Phase version: phase-29
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 29 (B–X); fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/05_JEE_TO_NEET.md` (High Chance chapter gaps, `hc_syllabus.py`).

What Phase 28 delivered:
- One minutes source: P 1.4 / C 1.0 / B 0.8 / Z 0.8, with fixed papers at 180.
- Independent test: iteration 383. Its critical bug in the Score 650 builder was fixed, and a guard test was added. Routes are 485 / 527.

Source facts (checked by the builder against the NMC notice of 22 Dec 2025, the same source as `SYLLABUS_SOURCE.md`):
- The NMC NEET UG syllabus lists units for Physics and Chemistry.
- Biology units are shared, so each Biology unit is split into Botany and Zoology by the 82-chapter map from Phase 27.

## Overall goal
High Chance's chapter-gap machinery (`hc_syllabus.py`) uses the official NMC NEET UG units instead of JEE Main 2026 units. Each unit maps to the 82 chapters. Labels PHY- / CHE- / BOT- / ZOO- are recognised, and MAT- is never offered for NEET. These all work for the four subjects:
- the gap report
- per-subject gap counts
- the "Theek karo" fix flow
- the Tag Bank
- student coverage per unit

Hinglish labels stay unchanged.

Decisions:
- `hc_syllabus.py` reads its units from the profile / pack (MACHINE default JEE 2026 units; LOCAL NEET units in a NeetLive file).
- **Unit → chapter map:** every unit maps to at least one of the 82 chapters, and every chapter belongs to exactly one unit. Assert both in a test.
- **Records:** store a copy of the source next to the code's memory (`memory/neetlive/hc_syllabus_source/` plus a version line), along with the "CHECK THE YEAR'S BULLETIN" note.
- **Unknown units** are held with a reason.
- **App note:** High Chance uses 4 subjects; add it to `APP_CONTRACT_NOTES.md`.
- **Ledger:** `LEDGER_P29.csv`, closed at 0 open.
- Same rules as before. Watch the Score 650 guard test and every earlier guard: no regressions.

## Functional requirements
- REQ-261 [always] High Chance units for NEET shall be the NMC NEET UG units for Physics, Chemistry, Botany and Zoology, each mapped to the 82 chapters (full coverage, no chapter in two units).
- REQ-262 [always] Labels PHY-, CHE-, BOT- and ZOO- shall be recognised for NEET. MAT- shall not be offered.
- REQ-263 [event] When the owner runs the chapter-gap report on a TEST list, it shall show the gaps per NEET unit and the counts per subject.
- REQ-264 [event] When a TEST list contains an unknown unit, that unit shall be held with a reason.
- REQ-265 [event] When the owner uses "Theek karo" on a gap, the fix flow shall offer NEET units and chapters.
- REQ-266 [always] The Tag Bank shall show 4 subjects. Student coverage shall be shown per NEET unit.
- REQ-267 [always] The source copy, the bulletin note and the syllabus version shall be recorded, and the app note written.
- REQ-268 [always] The ledger shall be closed. The hc_* suites and all guards shall be green. Routes ≥ 485 / 527. Speed ≤ +5%.

## Journeys
- id: JRN-239
  steps: Load the NEET units on an isolated DB; check the unit → chapter map.
  expected: Units exist for all 4 subjects, every one of the 82 chapters is covered exactly once, and no unit is empty.
- id: JRN-240
  steps: As owner, open Super Admin High Chance gaps at 390 px and on laptop.
  expected: NEET units and per-subject gap counts. No MAT- and no JEE units. No sideways scroll, no page errors.
- id: JRN-241
  steps: Run the gap report on a TEST list with labels PHY-, CHE-, BOT- and ZOO-, plus one MAT- and one unknown unit.
  expected: The four NEET labels are recognised. The MAT- label and the unknown unit are held with reasons.
- id: JRN-242
  steps: As owner, use "Theek karo" on one gap and save.
  expected: NEET units and chapters are offered, and the fix is saved.
- id: JRN-243
  steps: As owner, open the Tag Bank.
  expected: 4 subjects.
- id: JRN-244
  steps: As a TEST student, open the High Chance coverage.
  expected: Coverage per NEET unit, with the Hinglish labels unchanged.
- id: JRN-245
  steps: Check the source copy, bulletin note, version and app note; check the ledger; run the suites, count routes, run the speed median of 3.
  expected: All present. 0 open. Suites and guards green. Routes ≥ 485 / 527. Speed ≤ +5%.
