# Phase 21 · NEET UG is the built-in exam (G3 "The exam", part 1 of 12)

Phase version: phase-21
Context: `../overview.md`; pockets: `../plan/G03.md` › Phase 21; fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/05_JEE_TO_NEET.md` (every JEE fact → NEET answer) and `07_GATES.md` §G3. G0–G2 closed (orchestrator e2e: G1 8/8, G2 9/9). NEET UG 2026 facts (bulletin, checked 9 Dec 2026): 180 compulsory MCQs (Physics 45, Chemistry 45, Botany 45, Zoology 45), 180 minutes, +4 / −1 / 0, maximum 720, one paper. Owner decisions: Score 650, chapter minutes P1.4 / C1.0 / B0.8 / Z0.8, High Chance ≤ 180 (45 a subject).

## Overall goal
The server's built-in exam catalogue seeds **NEET UG only** (`neet-ug`, short "NEET", subjects Physics, Chemistry, Botany, Zoology), with its rules (180 questions, +4, −1). JEE Main, BITSAT and COMEDK are no longer seeded and no longer reachable by students. Their code stays (hide, don't delete). Records already seeded in this preview DB get hidden, never deleted. Section kinds for NEET UG: PYQ, Mock Tests, Chapter-wise, All India series (aits), NEET 2027 paper. Section wording is Phase 22; the 4-subject / 180 machinery is Phases 23–24.

Decisions:
- `structure.py`: add NEET UG to BUILTIN and `EXAM_RULES['NEET UG'] = (180, 4, -1)`; remove JEE Main / BITSAT / COMEDK from the **seed list only** (constants stay for code that reads them). MACHINE where it's made configurable (e.g. `BUILTIN_EXAMS` from configuration with JeeLive's default); NeetLive's value LOCAL.
- Existing JEE / BITSAT / COMEDK exam records in this DB: set to the existing hidden / Off state the code already supports (find it; don't invent a new state if one exists). Attempts and papers untouched (there are none real).
- Student routes: `/exams` → `/exams/neet-ug`; direct JEE / BITSAT / COMEDK hub URLs → `/exams/neet-ug` (no 404 dead end).
- Super Admin Master shows one exam card: NEET UG with `.exam-color-neet-ug`.
- Route contracts: the count stays 522 + the Phase 20 owner brand route(s). No route removed.

## Functional requirements
- REQ-197 [event] When the server starts on an empty database, it shall seed exactly one built-in exam, NEET UG (Physics, Chemistry, Botany, Zoology).
- REQ-198 [always] Two restarts shall leave exactly one NEET UG record (idempotent seed).
- REQ-199 [always] `EXAM_RULES` for NEET UG shall be 180 questions, +4, −1.
- REQ-200 [always] Previously seeded JEE Main / BITSAT / COMEDK records shall be hidden from students and from the Super Admin exam list, and their data kept.
- REQ-201 [event] When a student opens `/exams`, the system shall go to `/exams/neet-ug`; a direct JEE / BITSAT / COMEDK hub URL shall also land on `/exams/neet-ug`.
- REQ-202 [always] The student catalogue API shall list only NEET UG.
- REQ-203 [always] Super Admin Master shall show one exam card, NEET UG, in its exam colour, with section kinds PYQ, Mock Tests, Chapter-wise, All India series, NEET 2027 paper.
- REQ-204 [always] Isolated suites: fresh DB seeds NEET only; hidden JEE records keep their data; structure, catalogue and db_audit suites adapted to NEET and green.

## Journeys
- id: JRN-177
  steps: Start the backend on a fresh isolated DB, restart it twice; list exams.
  expected: Exactly one exam: NEET UG with Physics, Chemistry, Botany, Zoology; rules 180 / +4 / −1.
- id: JRN-178
  steps: On the preview DB list all exam records incl. hidden.
  expected: JEE Main / BITSAT / COMEDK present, hidden, data intact; NEET UG visible.
- id: JRN-179
  steps: As a TEST student open /exams, then /exams/jee-main (and the BITSAT / COMEDK hub URLs).
  expected: Each lands on /exams/neet-ug.
- id: JRN-180
  steps: Call the student catalogue API.
  expected: Only NEET UG.
- id: JRN-181
  steps: As owner open Super Admin Master.
  expected: One exam card NEET UG in its colour, with the five section kinds.
- id: JRN-182
  steps: Run the adapted isolated suites; routes count; speed median of 3.
  expected: Green; routes unchanged in number; speed ≤ +5 %.
