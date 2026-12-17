# Phase 62 Batch 1 report (Physics: Units and Measurement, Motion in a Straight Line, Current Electricity)

Numbers come from `phase62/batch1_final.json` and the `wc_spend` ledger.

## Cards per chapter (live)
| Chapter | Live | NCERT sections (cards) | Sections with 0 cards |
|---|---|---|---|
| Units and Measurement | 63 | 1.1:4, 1.2:10, 1.3:26, 1.4:3, 1.5:5, 1.6:15 | none |
| Motion in a Straight Line | 63 | 2.1:8, 2.2:11, 2.3:16, 2.4:18, plus 10 tagged "JEE syllabus (beyond NCERT), Relative Velocity" | none |
| Current Electricity | 82 | 3.1:1, 3.2:3, 3.3:3, 3.4:9, 3.5:20, 3.6:3, 3.7:2, 3.8:6, 3.9:5, 3.10:7, 3.11:5, 3.12:6, 3.13:12 | none |

How the zero-card sections were fixed, at $0 where possible:
- Units: cards 001–004 hold 1.1 content and were re-tagged 1.1.
- Units: 1.5 got a 5-card top-up.
- Current Electricity: the steady-current card (ce-002) was re-tagged 3.1.

## Figure mix (text families = flow / compare / tree / venn / cycle / timeline)
| Chapter | Text share | Cap | Kit families |
|---|---|---|---|
| Units | 15/63 = 23.8 % | 25 % | sigfig 16, dims 16, rounding 4, magnitude 3, parallax 2, vernier 1, and others |
| Motion in a Straight Line | 3/63 = 4.8 % | 5 % | graph 42, mechanics 11, vectors 5, collision 2 |
| Current Electricity | 8/82 = 9.8 % | 5 % (not met) | graph 34, circuit 21, vectors 7, drift 6, mechanics 6 |

There are no Commons photos yet; every figure is drawn by the Kit.

The Current Electricity cards still on text figures are concept-only ideas: the SI ampere, the origin of free electrons, charge carriers in different media, and meter-bridge end errors. A meter-bridge template does not exist yet.

## Cost
Clean $/card is the production spend (`-v3` + figure passes) divided by live cards:
- Units: $0.0393. This includes the original over-cap run and its resumes.
- Motion in a Straight Line: $0.0168.
- Current Electricity: $0.0150. That is $0.0131 for the chapter run, plus $0.263 for re-figuring and $0.084 for the top-up.

Measured after (d), all top-ups on the final settings: $0.357 for 38 cards, about $0.0094/card.
- Current Electricity: $0.0056/card.
- Units: $0.0120/card.
- Motion in a Straight Line: $0.0118/card. This includes 10 cards first lost to a false dispute over the "beyond NCERT" label; the verifier note is now fixed.

Expected fresh-chapter rate on the current settings: about $0.0098/card.

## Projection at $0.0098/card (floor 60, target 80, reserve untouched)
| Subject | Chapters left | Bucket left | Cards per chapter |
|---|---|---|---|
| Physics | 25 | $16.46 | about 67 |
| Chemistry | 21 | $16.50 | 80 (target) |
| Maths | 25 | $19.60 | 80 (target) |
| Biology | 32 | $25.10 | 80 (target) |

The reserve of $7.66 is untouched.

Totals spent: Physics $5.54 of $22, global $14.66 of $100.

## Fixes this round
- **(d)** The Haiku spot check and full check now run without hidden thinking.
- **Arbitration** runs without thinking, in JSON-only batches of 3. A card with no verdict is retried, then dropped and counted as "unresolved".
- **Verify (medium)** returns verdict JSON only.
- **Draft prompt**
  - The chapter header is now per chapter; it used to say Laws of Motion for every chapter.
  - Exactly N numbered cards, with skipped ideas re-asked.
  - Core 100–120 words.
  - Figure required.
  - A formula that is not an equation is removed instead of dropping the card.
- **Gate pass**: first-pass gate pass went from 78 % to 96 % on the same 50 briefs.
- **Sections**
  - Section alignment is now order-preserving (fixes the off-by-one after the introduction).
  - Tags use the section number plus the subtopic name.
- **Figures**
  - Each chapter has its own picture families, offered to the drafter and to every re-spec.
  - A figure-mix gate re-specs text figures above the chapter's cap.
  - Re-specs run at low thinking.
  - Fixed a double-store bug that discarded good re-specs.
- **New Kit templates**
  - Circuits: parallel branches, junction rule, two-loop network.
  - Electron drift.
  - Measurement: sigfig, magnitude, vernier, screw gauge, parallax, meniscus, error bars, rounding, dims.
- **Waste guard**: the base is fixed at the first plan for chapters and top-ups, so a resume cannot re-arm it.
- **Hung calls**: a hung AI call times out at 240 s and is retried once.
- **Tests**: 54 Kit / data / rollout tests pass.
