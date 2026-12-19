# Iteration 93: fixes and $0 gates (content_audit.py)

All 4,952 live cards in 68 chapters went through each gate. The counts below come from the first full pass, before any fix. Running `python -m features.witcards.engine.content_audit` now gives `AUDIT {} 68 4952`.

Paid spend: **$0.0114** from the reserve, out of the $1.00 cap. It went on 2 Sonnet example rewrites, which were then trimmed by hand to the 560-character limit. Everything else cost $0.

| # | Defect class / gate | Found | Fix |
|---|---|---|---|
| 1 | min-elements (timeline < 3 events, flow < 2, cycle < 3, tree < 2, compare < 2 cols, venn a/b); empty boxes don't count | 56 (+100 more caught in pass 3: boxes padded with an empty step by my first fix) | Rebuilt from the card's own content: a dated timeline if the text has 3+ dated events, otherwise a whole-phrase text box. wc-bio11-ctuol-v3-002 has no dated events, so it is now an honest text box. |
| 1b | dropped content (more steps than a family draws, timeline labels cut after 3 lines) | 1 | Rebuilt |
| 2 | line2d: the point lies on its own line (point-to-line distance 0) | 13 | 6 rebuilt with the new `dist2d` family from the example's two points (sl-003 and sl-004 were then switched to dist2d's section/mid-point mode), 6 kept their lines with the bogus point removed, and 1 became a text box. wc-math11-sl-v3-002 now shows P(0,0) to Q(3,3) with Δx = Δy = 3 and PQ = √18 = 3√2. sl-003 shows R(2,2) at ratio 2:1; sl-004 shows mid-point M(1.5,1.5). |
| 2b | garbled label (subscript operator that swallowed the next term, e.g. `x₁₊ₓ₂`) | 1 real (the first pattern also caught 6 valid formulas such as CₙH₂ₙ₊₂ and ν₊λ₊°; it was narrowed, and those 6 were rebuilt as whole-formula boxes) | A garbled formula is never shown |
| 3 | value-match, Maths + Biology kit families: every spec number must appear in the example, core, formula, title or gist (fractions like 5/10 = 0.5 and percentages accepted) | 180 | wc-math11-lad-v3-002 is now a number line with [0,2] and [1,2]. 2 drawings were restored from checkpoints. The rest came from preflight templates whose generic numbers (e.g. Venn 50/40/20) don't match the drafted example; they are now text boxes. Re-spec'ing them from the examples would need paid calls (about $0.004 each, about $0.70 total) and is not done. |
| 4 | kidney / nephron labels against NCERT | 2 kidney + 12 nephron figures | Kidney: "medulla: pyramids projecting into calyces"; calyces drawn (blue cups) and labelled "calyces → renal pelvis". Nephron: PCT "nutrients + 70-80 % ions, water back"; DCT "Na⁺, water (conditional); H⁺, K⁺ out"; limb labels moved off the tubule. All re-rendered, with 0 collisions. |
| 5 | example off-topic | wc-bio11-baeog-v3-076 | New example uses the NCERT point: the medullary chemosensitive area plus aortic and carotid receptors respond to CO₂/H⁺, and O₂'s role is quite insignificant. |
| 6 | G0 given a duration (new gate `g0_duration`, checks example, core and spec) | 2: ccacd-v3-020 and also ccacd-v3-019 | Both examples rewritten: G0 is quiescent, metabolically active, has no duration and sits outside the ~24 h cycle. Figure specs hold no G0 duration. |
| 7a | box starts with "Check:" | 594 | Rebuilt; `concept_figure` no longer emits a Check line |
| 7b | box is the card title cut mid-phrase | 349 | Rebuilt with the whole title or a whole clause of it (split at ":" / "–" / "(") |
| 7c | unbalanced bracket in a box | 24 | Rebuilt |
| 7d | box ends on a function word ("…mutual flux, the") | 175 (pass 2) | Rebuilt. Formulas ending in ")" or "²" are exempt. |
| 7e | overflow (real font metrics) | 0 | Boxes wrap; the step limit went from 40 to 60 characters because wrapping, not cutting, handles length |
| — | field length (also found: "exam" matched "example" in the exam-tag gate) | 2 | The gate was split into exam_tag and field_length; both examples are at most 560 characters |

The named cards were wc-math11-lad-v3-001, wc-math12-tdg-v3-045, wc-bio11-ncac-v3-022 and wc-bio11-epate-v3-001. All of them are now whole-phrase boxes with no Check line.

19 live cards have no figure. 9 come from this pass, where no honest whole-phrase box could be built; the other 10 were already that way.

Effect on text-box share: Maths 0.445, Biology 0.410, Chemistry 0.315, Physics 0.216. Maths went up mainly because of class 3.

## App
- 8a: `/chapter-stories/<ch>?card=<id>` without `?sub=` now opens the topic holding the card at that card. Checked with epate-v3-009: card 9/15, topic 1/8.
- 8b: on a cold load of /subject/biology, the exam preference was still unknown, so the screen requested the JEE syllabus. That request could finish after the NEET one and overwrite it, leaving Class 11 empty. Biology now always uses NEET, and a stale response is ignored (a cancel flag in the effect). A cold load shows all 19 Class 11 chapters.

## Root decisions (iteration 93, round 2)

1. **Redraws** (`redraw93.py`, $0.6884 of the $0.90 reserve cap): 529 Maths/Biology cards whose figure became a text box in iteration 93 were redrawn from their own example. 67 of these were known value-match casualties; the rest were also tried because the removal path had not recorded the old family. A redraw was kept only if it passed every code gate (including value-match) and the per-card vision judge. **93 were redrawn (Maths 48, Biology 45);** every other card keeps its whole-phrase text box. The most common rejection was the model offering a text family again (the idea is not visual). Vision-judge rejections included "shows meiosis instead of mitosis" and remaining value mismatches.
2. **Zero null figures**: the 9 truly empty cards now carry a whole-phrase box (title + gist) or, failing that, a title-only `cardface` box: 24 cardface boxes live. The other 10 of the "19" were the v1 Integrals cards, which show their own v1 code diagram (the v1 payload has no figure field by design); their iteration-93 boxes were removed again. The new audit gate `null_figure` (no figure and no v1 diagram) is part of content_audit and auto-fixes. Two more gates came from this work: `garbled label` (raw `^ _ { } \` / `intdx` residue in a box; `e^x` → `eˣ` via a Unicode script converter) and the bare-verb fragment check ("is measured in radians").
3. **Test isolation**: tests/conftest.py blocks every pymongo write to `<DB_NAME>.witcards` in the test process (raises `LiveWitcardsWrite`); `import_cards` also refuses the live DB under pytest. The Phase-4 import test now uses `<DB_NAME>_pytest` and drops it afterwards; a new test proves the guard. The 4 legacy LoM/Integrals cards it had reverted were cleaned earlier, and lom-01's NCERT tag was restored to a real section.
4. **The 13 older failures**: see the table in the root message (each is listed with its verdict).
5. Audit: `AUDIT {} 68 4952`. Text-box share: Physics 0.216, Chemistry 0.315, Maths 0.381, Biology 0.361, overall 0.294.
