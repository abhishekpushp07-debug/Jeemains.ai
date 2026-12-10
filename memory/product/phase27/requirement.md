# Phase 27 · The NEET syllabus, plus Level aur Tags for NEET (G3 "The exam", part 7 of 12)

Phase version: phase-27
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 27 (B–X); fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/05_JEE_TO_NEET.md` §3.

What Phase 26 delivered:
- NEET is single-correct MCQ (A to D) everywhere.
- The Score 650 engine checks NEET papers (180, 45 a subject).
- Independent test: iteration 381, 0 bugs.

Pack fact, checked: `backend/tejas/exam_packs/neet-ug.json` has 82 chapter families: Physics 29, Chemistry 21, Botany 17, Zoology 15. These include Experimental Skills and Principles Related to Practical Chemistry, which the NMC syllabus lists.

## Overall goal
`neet-ug.json` is the main syllabus pack. Its 82 chapters, each with Class 11 or 12, are served to every place that lists chapters:
- Chapter-wise
- Student Choice
- High Chance
- Matched cards
- analysis
- Super Admin Chapter split

Unknown chapter names in uploads are held with a reason. Common print spellings map through an alias table.

Also carried from Phase 23: **Level aur Tags opens for NEET**, so the owner can see and edit each chapter's class and levels for the four subjects. It no longer returns 404.

Decisions:
- **Counts:** the chapter counts are asserted in a test (29 / 21 / 17 / 15 = 82).
- **Removed chapters:** NCERT chapters removed from the syllabus (Transport in Plants, Mineral Nutrition, Digestion and Absorption) must be absent.
- **Class 11 / 12:** set per chapter in `chapter_name.CLASS`, following NCERT, and editable with the unchanged control in Level aur Tags.
- **Names that repeat across subjects:** "Biomolecules" is in both Chemistry and Zoology. Chapter identity and aliases are keyed by subject plus name, never by name alone.
- **Placement:** Experimental Skills sits in Physics and Principles Related to Practical Chemistry in Chemistry, both counted and listed last in their subject.
- **Shifts:** the pack's `"shifts": ["Single shift"]` must never surface as student-visible "shift" text. NEET has one paper.
- **Aliases:** an alias table for common print spellings (e.g. "Cell The Unit of Life", "Kinetic Theory of Gases", "Ray Optics"). Uploads with an unknown chapter are held with a reason naming the closest matches.
- **Records:** keep the bulletin note "CHECK THE YEAR'S BULLETIN" and a copy of the syllabus source in the code's memory (`memory/neetlive/SYLLABUS_SOURCE.md`), and record the pack version.
- Same rules as before: MACHINE / LOCAL split, hide don't delete, TEST data only, routes ≥ 483 / 525, speed ≤ +5%.

## Functional requirements
- REQ-245 [always] The system shall load `neet-ug.json` as the main pack with 82 chapters (P 29, C 21, B 17, Z 15). The removed NCERT chapters shall be absent.
- REQ-246 [always] Each NEET chapter shall have Class 11 or 12, which the owner can edit in Level aur Tags.
- REQ-247 [event] When the owner opens Level aur Tags for NEET, it shall load the four subjects and their chapters, without a 404.
- REQ-248 [always] Chapter-wise, Choice, High Chance, Matched, analysis and the Super Admin Chapter split shall list the NEET chapters, by subject, in the order P → C → B → Z.
- REQ-249 [event] When an upload uses an alias spelling, it shall map to the right chapter in the right subject. An unknown name shall be held with a reason.
- REQ-250 [always] A chapter name shared by two subjects (Biomolecules) shall stay distinct per subject.
- REQ-251 [always] No student screen shall show "shift" for NEET.
- REQ-252 [always] The syllabus source, the bulletin note and the pack version shall be recorded. Isolated suites shall be green. Routes ≥ 483 / 525. Speed ≤ +5%.

## Journeys
- id: JRN-223
  steps: Load the pack on an isolated DB and count chapters per subject; look up the three removed chapters.
  expected: 29 / 21 / 17 / 15 = 82. The removed chapters are absent.
- id: JRN-224
  steps: As owner, open Level aur Tags for NEET; change one chapter's class from 11 to 12 and reload.
  expected: The page opens with four subjects. The change persists.
- id: JRN-225
  steps: As a TEST student, open the Chapter-wise screen at 390 px and on laptop.
  expected: NEET chapters grouped P / C / B / Z, with no JEE chapters, no sideways scroll and no page errors.
- id: JRN-226
  steps: Fetch the chapter lists for Choice, High Chance, Matched and analysis.
  expected: The same 82 NEET chapters, by subject.
- id: JRN-227
  steps: As owner, upload a TEST file tagged "Kinetic Theory of Gases", "Biomolecules" (Zoology) and "Quantum Gravity".
  expected: The first maps to Kinetic Theory. Biomolecules maps to the Zoology chapter, not Chemistry. "Quantum Gravity" is held with a reason and suggestions.
- id: JRN-228
  steps: As owner, open the Super Admin Chapter split for a NEET paper.
  expected: NEET chapters offered per subject.
- id: JRN-229
  steps: Walk the NEET student screens and search for "shift".
  expected: Not found.
- id: JRN-230
  steps: Check the syllabus source file, bulletin note and pack version; run the suites, count routes, run the speed median of 3.
  expected: All present. Suites green. Routes ≥ 483 / 525. Speed ≤ +5%.
