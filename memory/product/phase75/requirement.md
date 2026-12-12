# Phase 75 · Matched I: the NEET pack, Yaad cards, the paid-reading guard (covers old Phases 75–77) · G8 part 1 of 3

Phase version: phase-75
Context: `../overview.md` › "Lean re-plan" and "Witcircle model"; checklist: `../plan/G08_G09_G10.md` › Phases 75, 76 and 77. Use their pocket lists pocket by pocket. This is a FULL-DEPTH phase, because Matched is genuine NEET work and it spends money.

G7 is closed:
- Builder iteration 406, plus the Phase 74 proof.
- Orchestrator gate `/app/e1_test_reports/iteration_9.json`: 11 of 11 passed, 0 bugs.
- Routes are 501 / 545. Route counts need `TEJAS_SUITE_SITE=neet`.

Known carried facts:
- 21 numerical rows in `LEDGER_P26.csv` were deferred to Matched for NEET: `matched_ai.py`, `matched_cards.py` and others.
- `matched_iso246` has been red since Phase 37, because its fixture `/root/matched/pack.zip` is missing.
- The NEET pack `exam_packs/neet-ug.json` has 82 chapters (Phase 27) and NMC units (Phase 29).

## Overall goal
1. **The NEET pack is the main exam for Matched:**
   - `exam_pack.py` loads `neet-ug.json` as main, and the JEE Main / BITSAT packs aren't seeded on NeetLive.
   - The Exams tab shows "NEET UG pack v1" (P · C · B · Z, MCQ, single paper, 82 chapters).
   - NEET has its own card database (`tejas_exam_cards`) with the 10-tag / 21-score card fields and level bands from the pack.
   - "Card banao" uses no AI and no money. Reading stays paused until the owner starts it.
   - Website tests are counted per exam, and the Matched top summary is shown.
   - Every pack fact comes from the pack only. Assert that no NEET fact is hard-coded.
2. **Yaad cards:**
   - one card per question across every section (series, PYQ, High Chance, Chapter-wise, Score 650, Mocks)
   - "Card banao (bina paisa)", "Card ke khaane" and the sources of tag / level / chapter
   - the card list, edit and undo
   - Card Excel out and in (a Unicode round-trip, plain reasons for a bad file)
   - "Ek sawaal, do bhasha" joins with undo, "Taaza karo", filters and search
   - "Do Excel, alag chapter" and "Sheet (CSV) utaaro"
   - card build time per 1,000 cards measured
3. **The paid-reading guard (non-negotiable, money):**
   - "Padhai chalao" waits for the owner's press, with cost and time shown first.
   - It starts with "100 ka namoona padho" (a sample), which the owner reviews before a full run.
   - A daily limit, and a stop after 3 unusable answers.
   - The real cost is counted afterwards.
   - Models are exactly as the code names them, with no swap.
   - Matched's AI calls are counted separately from students'.
   - A low Universal Key balance gives the owner a plain message ("Profile → Manage plan → Universal Key → Add Balance").
   - Every press is audited. Pause / undo works, and a crash mid-read resumes with no double spend.
   - A price-per-card display.
   - The switches "Doosra AI checker (Claude)", "Kam wale mock ki extra jaanch" and "AI apne aap padhe" are all **Off**.
   - **In tests the AI is a stub, and the spend counter must stay 0.**

## NEET specifics
- MCQ only: close the 21 deferred numerical rows (`answer_format` is always MCQ for NEET; numerical card fields hidden or explained). JeeLive stays byte-identical, proven by its Matched suites where they can run.
- Four subjects everywhere, with Botany / Zoology tags from the 82-chapter map and the NMC units.

## Carried items
- **`matched_iso246`:** replace its missing `pack.zip` fixture with a synthetic NEET TEST pack made by a test-only maker, so the suite runs on NeetLive (or a NeetLive twin of it does). Explain whatever JeeLive-only part remains. The aim is to retire this long-standing red honestly.
- **Home Student Choice tile (G7 note):** hide the Home "STUDENT CHOICE apna paper banao" tile while Student Choice is closed, as other closed products are hidden. Small, isolated and test-backed.

## How to run it
Split into three parts, each with a clean save point and gate note:
- **75a:** the pack and cards database, plus the `matched_iso246` fixture.
- **75b:** Yaad cards.
- **75c:** the paid-reading guard, the Home tile, walks, guards, and the independent test.

The preview gets no real AI read, and every Matched AI switch stays Off. Write the Witcircle contract notes (card and tag shapes) in `APP_CONTRACT_NOTES.md`. The owner's tags workbooks and sample review go in `PENDING_OWNER.md`.

Same rules as before:
- guards via `p62_guards.sh`
- routes ≥ 501 / 545 with none removed
- speed ≤ +5% (interleaved)
- Hinglish labels unchanged
- the preview compiling at every step
- TEST data only, isolated databases

## Functional requirements
- REQ-392 [always] Matched shall use the NEET pack as main (v1, 82 chapters, MCQ, single paper) with its own card database, and no hard-coded NEET facts.
- REQ-393 [always] Yaad cards shall support every listed action across all sections, with Unicode Excel round-trips and undo.
- REQ-394 [always] Paid reading shall never start without the owner's press, the cost shown first, a reviewed sample, limits, the 3-bad stop, audit, crash-safe resume with no double spend, and all automatic switches Off. In tests the spend shall stay 0.
- REQ-395 [always] The 21 deferred numerical rows shall be closed for NEET, with JeeLive unchanged.
- REQ-396 [always] `matched_iso246` (or its NeetLive twin) shall run green on a synthetic NEET pack, or its remaining JeeLive-only part shall be explained.
- REQ-397 [always] The Home Student Choice tile shall hide while Choice is closed.
- REQ-398 [always] Walks at laptop and 390 px, light and dark, shall be clean. Contract notes written. Guards green. Routes ≥ 501 / 545. Speed ≤ +5%.

## Journeys
- id: JRN-368
  steps: As owner on an isolated DB, open Matched › Exams; check the pack; press "Card banao".
  expected: "NEET UG pack v1" with P / C / B / Z and 82 chapters. Cards are built with no AI and no spend. The top summary shows the levels.
- id: JRN-369
  steps: Build cards across mocks, PYQ, HC, Chapter-wise, Score 650 and the series; edit one, undo; Excel out, edit with Hindi text, Excel in; feed a bad Excel; join "Ek sawaal, do bhasha", then undo.
  expected: One card per question. Edit and undo work. The round-trip keeps the Unicode. A bad Excel gets plain reasons. The join and its undo work. Build time per 1,000 recorded.
- id: JRN-370
  steps: Press "Padhai chalao" (stub): check the cost first; run "100 ka namoona"; review; run the full read; crash it mid-way, then resume; simulate a low key balance; give 3 bad answers.
  expected: Cost and time are shown before anything runs. The sample comes first. Resume has no double spend. The low-balance message is shown plainly. The read stops after 3 bad answers. Every press is audited. The real spend counter is 0.
- id: JRN-371
  steps: Check the three automatic switches and the models used.
  expected: All Off, with the models exactly as named in the code.
- id: JRN-372
  steps: Inspect NEET cards for numerical fields; run the JeeLive Matched suites that can run.
  expected: MCQ only, with no numerical field on NEET. The JeeLive results are unchanged.
- id: JRN-373
  steps: Run `matched_iso246` (or its twin) on the synthetic NEET pack; with Student Choice closed, open Home as a TEST student.
  expected: Green, or the remainder explained. The Student Choice tile is hidden.
- id: JRN-374
  steps: Walk Matched › Exams / Yaad / Cards / the paid-reading block at laptop and 390 px, light and dark; run the guards; count routes; run the speed comparison.
  expected: Clean. Green. Routes ≥ 501 / 545. Speed ≤ +5%.
