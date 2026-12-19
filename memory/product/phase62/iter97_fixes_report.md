# Iteration 97: fixes from root's pilot re-review (second round)

1. **Stories stall.** Reproduced with the tester's script: one 6 s stall per topic, on card 2–4.
   - Measured cause: while the cube turns, the incoming face is a 3D-rotated element. Its tap target's box reads x=155, w=271, so its right edge is at 426 px, past the 390 px screen. A tap at 0.9 × width landed outside the viewport, on nothing.
   - Fix: a flat, full-screen, always-mounted tap layer takes taps only while a turn runs, with the same semantics (left 30 % back, else next). The tap testID moves to it during the turn and back to the card afterwards.
   - Also: a retired card id in a deep link (`?card=`) now opens its live alias card.
   - Tester script (390×844), updated for the retired ids: deep = Card 9 / 17 · Topic 1 / 7; 122 taps across all 7 topics; 0 stalls; median 39 ms, p95 78 ms, max 130 ms.
2. **Card face.** It is now ONE key-fact panel: the key term large, one amber chip with the card's key number, contrast, formula or shortcut, and a subject glyph (leaf, flask, atom or Σ).
   - Gates: an old two-box face, a chip that repeats the term, or a chip that is not a whole short phrase all fail.
   - 1,154 key-fact faces are live, all re-rendered at $0.
   - Samples: `iter97_cardface_samples.jpg` (hr-001 The Scrotum: "2-2.5°C lower than the body"; chem11-coeapip-001: "65 years"; math11-p-004 Sure Event: "P(S) = 1").
3. **HR duplicates.** 160, 161 and 162 are retired as aliases of 007, 008 and 009. HR now has 130 live cards.
   - The planning gate and the post-draft dedup now catch the "same structure, a different facet" type. They match the same title entity, or the new title's entity being the older card's gist subject (vasa efferentia), together with shared wording ≥ 0.25.
4. **Callouts.**
   - Gate: a highlighted label must have a drawn leader line to its part's anchor, within 160 px. Flow and phase-bar labels drawn inside the part itself are exempt.
   - femalerep: every label now has a leader line, and myometrium and endometrium are moved.
   - Callouts on diagrams without part anchors were replaced by key-fact faces. 4 callouts remain live.
   - Sample: `iter97_hr148_isthmus.jpg`.
5. **Numbers.**
   - Gate now uses the card's own section text only. Figure and table numbers, page heads and 'Reprint' are stripped. On the card side only digits count as numbers ('half', 'two' are words). A number from another section counts only with the same unit ("23 chromosomes").
   - Example labels: an example number must be NCERT's or come from the card's formula, otherwise the example is labelled. 'Illustrative:' and 'Illustrative only:' are normalised; WitCardView now matches any 'Illustrative' prefix.
   - Biology examples' numbers are fact claims, so they were rewritten from NCERT instead of being labelled.
   - Rewrite pass: $0.881 of the $0.90 cap. 557 cards were fixed across the two runs (Biology 353 in the second run). Each rewrite went through the verifier and all gates; 21 were rejected after verify.
   - **HR remaining: 0.** 15 HR examples with hypothetical numbers were dropped.
   - Still flagged app-wide (the cap ran out): Biology 17, Chemistry 70, Maths 46, Physics 207.
   - Unicode formulas the rewrite had turned into ASCII were restored on 17 cards.
6. **Asked in.** A link now stands only if every significant word of the card's title entity appears in the question's stem or its correct answer. 64 links were dropped, including mboi-054. 98 links remain, on 80 cards.
7. **/api/health/content.** files_ok was false because my iteration-96 syllabus edit (adding 2.7 to `neet.json`) did not re-hash `data/bundle/files.json`. It is re-hashed now, and `content_build/refresh_files.py` does this after any intended edit. files_ok is true.

Also:
- **Lane supervision.** Every lane (`lane.py`, repass, bio_repass, depth_pilot, numfix, pyqlink, reface97, postgate) refuses to start unless its parent process is the watchdog (exit 3, nothing spent). The watchdog does not retry exit 3.
- **postgate lane.** A new supervised lane runs content_audit --fix and numgate --fix whenever the live corpus changes.
