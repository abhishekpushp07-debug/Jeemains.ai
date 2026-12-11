# Phase 35 · Draft → preview → publish → proof → Live, plus key correction and lifting the hold (G4 "Content in", part 3 of 10)

Phase version: phase-35
Context: `../overview.md`; pockets: `../plan/G04.md` › Phase 35 (B–X) plus the side pockets K1–K4 below; fixed A / Y / Z: `../plan/README.md`.

What earlier phases delivered:
- Phase 33: the reader reads 10 synthetic NEET variants.
- Phase 34: cutter v4, with 5 pictures a question (PNG + WebP, deduplicated), precise held reasons, the Fix list and FixMock at laptop and 390 px. 180-question paper: 1,260 pictures, about 11 s to build. Independent test: iteration 392, 0 defects.
- Storage now refuses every request unless `STORAGE_ROOT` is exactly `neetlive`.
- The studio publish / re-grade hold is still ON (set in Phase 25, lifted here).
- Routes are 492 / 534.

## Overall goal
A cut NEET book becomes a Draft mock under NEET UG › Mock Tests. The owner can:
- open a "Phone preview link"
- use "Student ki tarah dekho" to take it like a student (no ledger kept)
- publish it (`book_publish`): picture proof checks every picture exists in NeetLive storage, and a missing picture holds Live

The status menu runs Draft / Live / Scheduled / Off / Library:
- **Scheduled** goes Live at its time.
- **Off** hides the paper from students and keeps its data.
- **Library** takes it away and keeps the scores.

Students see the Live paper at 390 px and on laptop, with every picture loading. A revision bump invalidates caches. The duplicate warning works across mocks, and "Sab chuno" bulk actions work.

Side pockets K1–K4 (the key-correction picker, which lifts the hold, decided in Phase 25):
- **K1:** a Super Admin key-correction picker per question, with NEET wording. Choices: correct key (A to D), `multiple_accepted` (pick the keys), `bonus_all` (recommended for a dropped question), and `dropped` (still warns that the maximum shrinks 720 → 716).
- **K2:** saving a correction creates a new ledger version beside the old one (Phase 25 logic) and re-grades affected attempts, with class stats and series rank following the corrected score.
- **K3:** students whose score changed see a short NEET-worded note on their result naming the questions that changed. No "AI".
- **K4:** lift the studio publish / re-grade hold only once K1–K3 and the publish proof pass their tests. Lifting it is a MACHINE / LOCAL setting, so it can be switched back on instantly. Record it in `DECISIONS.md`.

Decisions:
- **Measurements:** publish time, and picture first-byte time on preview (cold and warm).
- **Storage root on production:** add a non-secret signal. Signed-out health reports `storage_root_ok: true/false` only, never the value, so a read-only production probe can confirm the live `STORAGE_ROOT` after deploy without anyone printing a secret. Record it for the next P-PROD check.
- Same rules as before: re-run every guard (the G3 check, the fixture, reader_neet_iso33, the Phase 34 cutter suite and the Phase 25 scoring suites), routes ≥ 492 / 534 with none removed, speed ≤ +5%, TEST data only, isolated databases. The owner's Hinglish labels stay unchanged.

## Functional requirements
- REQ-309 [event] When a cut NEET book is ready, it shall become a Draft mock under NEET UG › Mock Tests.
- REQ-310 [event] When the owner uses "Phone preview link" or "Student ki tarah dekho", the Draft shall open like a student paper, with no ledger kept.
- REQ-311 [event] When the owner publishes, the paper shall be built and every picture proven in NeetLive storage. A missing picture shall hold Live, with a reason.
- REQ-312 [always] The status menu shall run Draft / Live / Scheduled / Off / Library with the stated behaviour (Scheduled auto-Live, Off hides and keeps data, Library removes and keeps scores).
- REQ-313 [always] A Live paper shall show to students at 390 px and on laptop with every picture loaded. A revision bump shall invalidate caches.
- REQ-314 [always] The duplicate warning across mocks and the "Sab chuno" bulk actions shall work. Publish time and picture first-byte time shall be measured.
- REQ-315 [event] When the owner saves a key correction in the picker, a new ledger version shall be stored beside the old one, affected attempts shall be re-graded, class stats and rank shall follow, and affected students shall see a short note.
- REQ-316 [always] The publish / re-grade hold shall be lifted only after K1–K3 and the publish proof pass, and shall be switchable back. Health shall expose `storage_root_ok` without the value. Guards green. Routes ≥ 492 / 534. Speed ≤ +5%.

## Journeys
- id: JRN-284
  steps: Cut the base TEST NEET book; open NEET UG › Mock Tests in Master.
  expected: A Draft mock appears.
- id: JRN-285
  steps: As owner, open "Phone preview link" and "Student ki tarah dekho"; answer a few questions and submit.
  expected: It plays like a student paper, and no ledger or attempt is stored.
- id: JRN-286
  steps: Publish; then on a copy remove one picture from storage and publish again.
  expected: The first publish succeeds with all pictures proven. The copy is held with a reason naming the missing picture.
- id: JRN-287
  steps: Move the TEST mock through Scheduled (a near time), Live, Off and Library, with a TEST student attempt in between.
  expected: It goes Live at its time. Off hides it and keeps the data. Library removes it and keeps the scores.
- id: JRN-288
  steps: As a TEST student, open the Live mock at 390 px and on laptop; count the loaded pictures; bump the revision and reload.
  expected: Every picture loads (count = expected), no sideways scroll, no page errors, and the new revision shows.
- id: JRN-289
  steps: Publish a second TEST mock sharing questions; use "Sab chuno" on several mocks.
  expected: The duplicate warning shows, and the bulk actions apply to all selected mocks.
- id: JRN-290
  steps: As owner, open the key-correction picker on a submitted TEST mock; set one question to `bonus_all` and another to `multiple_accepted`; save.
  expected: A new ledger version sits beside the old one. Scores, class stats and rank follow. The TEST student sees a note naming the changed questions. `dropped` still warns 720 → 716.
- id: JRN-291
  steps: Confirm the hold is lifted only after the tests pass; switch it back on and off; call signed-out health; run every guard; count routes; run the speed median of 3 plus publish and first-byte times.
  expected: The hold switch works both ways. Health shows `storage_root_ok` with no value. Green. Routes ≥ 492 / 534. Speed ≤ +5%. Times recorded.
