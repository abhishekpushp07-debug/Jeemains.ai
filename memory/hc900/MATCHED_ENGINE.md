# Matched engine, Phase 1 (plan_ek_sawaal_ek_card.md) — record, 2026-12-08. PREVIEW ONLY (owner publishes; deploy only on `deploy`).

## What is built (eight pockets, each with its own isolated test; all AI in tests are stand-ins, no paid call made)
1. Exam packs: tejas/exam_pack.py (+ JEE Main pack, fake TEST pack). Generic engine names no exam. tests/exam_pack_check.py 27/27.
2. Free database cards: tejas/card_fields.py, tejas/yaad_fill.py ("Card banao": old readings + owner sheets, provenance,
   owner edit > sheet > AI, no money). tests/yaad_fill_iso1208.py 40/40.
3. Owner card viewer: features/admin/matched/YaadCards.js, YaadCardList.js, YaadCardView.js, yaadSay.js. tests/ui_yaad_cards1208.py 22/22.
4. Owner-controlled database reading: tejas/yaad_padhai.py + YaadPadhai.js (estimate first, guards, stop, retry, review, daily-limit
   pause/resume). Starting it sets tejas_yaad_settings.reader='db'; from then the old drain reader (bank_match) no longer reads cards.
   tests/yaad_padhai_iso1208.py 31/31. NOT DONE: the real 100-card sample (owner presses it; paid), owner review of 10–20, full run.
5. Paper cards downstream of PDF processing: tejas/matched_intake.py. tests/paper_cards_iso1208.py 9/9 (+ PDF regressions 21/21, 45/45, 105/105).
6. Full-database matching (owner only): tejas/bank_match.py — exam wall (cards stamped exam by yaad_sync), picture cards use their
   read words, per-paper "Sirf ek AI se bhejo" (paper.one_ai). tests/bank_engine_iso1208.py 12/12.
7. "Naya Matched students ko" (tejas_yaad_settings.auto_publish, default Off): bank_api.auto_round (end of each drain + 15-min
   upkeep). Only the standing paper per shift (NTA before memory), only all five checks green, no write when nothing changed, failing
   check keeps the old student page + paper.auto_note. Removal: one match (no refill), "Saare hatao" (card '*'), "Poora paper hatao"
   (paper.student_hidden), each with undo; owner-only "Ruke sawaal chhod kar bhejo" (publish skip_stuck). Auto docs carry auto=True;
   a manual publication is never taken back by auto. tests/bank_publish_iso1208.py 20/20.
8. Student page: shift JSON + list carry origin ('memory'/'nta') and sections counts (additive fields; the app may ignore them);
   Matched.js shows "Memory-based paper" / "Asli paper (NTA)" + section counts. tests/ui_bank_pub1208.py 31/31 (340/390/laptop).

## Evidence
Testing agent iteration_344: backend 100%, frontend 100%, all suites above + bank327 29, bank_list1d1 23, bank_resume1b3 11,
abhyaas1c4 32, abhyaas_adv_t1_1e 18, yaad_night1b4 19, yaad_cost1c1 17, yaad_limit1c2 26. Cosmetic notes: owner toasts stack under the
sticky header (pre-existing), student tab pills touch the empty card (pre-existing).

## Added 2026-12-08: "Hataye hue" (removed matches log)
Matched › Poora database › "Hataye hue dekho": one owner screen (features/admin/matched/BankRemoved.js) listing every whole paper,
whole question and match taken off and not put back, newest first, each with "Wapas lo" (existing doors: bank remove on=False, bank
hide on=False). Read-only GET /api/admin/matched/bank-removed (tejas/bank_removed.py, owner only, newest 500). Tests:
tests/bank_removed_iso1208.py 12/12, tests/ui_bank_removed1208.py 20/20 (340/390/laptop); bank_publish 20, bank327 29, bank_list1d1 23.

## Added 2026-12-09: plan.md Phase 2 and Phase 3
- Phase 2: card Badlo (owner > sheet > AI > site), card Excel out/in (check, then Lagao), per-upload "AI se padhwayein" estimate,
  "Sirf mera hal dikhao" (one_solution.py, Off), "AI wale level aur tags students ko" (card_student.py, Off; the gate for any future
  student surface; none reads card fields today).
- Phase 3: packs neet-ug.json / bitsat.json (same tag, score, level and grading rules as JEE Main today); own database tejas_exam_cards
  (exam_cards.py; JEE stays in tejas_yaad_cards, untouched); a non-JEE paper never sees an old card with no exam (bank_match.pool);
  "Ek sawaal, do bhasha" (card_join.py, tejas_yaad_joins: the copy keeps everything, its places move, yaad_sync.joined() keeps it on
  every Card banao, Alag karo undoes). Owner screens: Matched › Exams, card view "Ek sawaal, do bhasha".
- Not built: NEET/BITSAT AI reading and matching (cards wait); NEET Live site/app is another product.
- Evidence: exam_cards_iso1209 52/52, ui_exam_join1209 38/38 (340/390/laptop), card_phase2 25/25, ui_card_phase2 35/35,
  one_solution 31/31, card_student 18/18, exam_pack_check 27/27, yaad_fill 40/40, bank_engine 12/12; testing agent iteration 345.


## Open (owner)
- Paid sample of 100 cards with the chosen models; owner reviews 10–20; then the full run toward 20 Dec (a target, not measured).
- Turning "Naya Matched students ko" On on live is the owner's choice after publish.
- App contract: origin + sections are new optional fields on GET /api/matched/{sid} and /api/matched (no app change needed).
- Older: Mock 5/7 retry, Rapid Fire app acceptance, manual-solution suite errors, report PDF attribution render check.
