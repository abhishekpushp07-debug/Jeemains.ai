# Phase 62 — iteration 89 fixes, batch 3, batch 4 (pipelined), Chemistry Kit + gold chapter

## Iteration 89 fixes (each a code gate; 101 tests pass)
1. Subscripts (texfix): per card, Unicode only if every subscript letter exists in Unicode, else plain (Ax, Ay, Az; vcm; FAB; x₀; μₛ).
   Bare / multi-letter subscripts (F_net, v_final -> Fnet, v(final)) are now leaks too. Drafter stand-ins (Aₑ/Aᵥ/Aₒ, v₀ᵧ) are caught
   (bad_subscripts) and repaired in the pipeline. Live re-scan: 186 cards fixed across all subjects, 0 left.
2. GEOMETRY gate (geomgate.py, in every figure check): vectors carry the card's "mag" (drawn to one scale) and the card's / computed
   angles; graph curves strict in every chapter, straight-line and "from a to b over t" data checked, F = −kx falls; template parameters
   = the card's numbers; body at rest drawn at rest; τ/α/ω/L never straight arrows; orbital-ellipse and circular-motion topic fit.
   Named figures: all 10 fixed (miasl-015 is the straight 2 → 10 m/s line; g-038 / g-052 hand-specified Kepler ellipses).
   figure.family is in the API (sync_family); direct data repairs now re-hash cards (else apps kept the cached old card via ETag 304).
3. Coverage report reads the parsed NCERT sections (+ numbering gaps); sections no subtopic owns are planned on their own.
   6.4 drafted (3 cards). Parser fixes: "11.7THERMODYNAMIC", mixed-case last heading (13.8), early SUMMARY box, 5-letter headings
   (14.7 BEATS), Chemistry small-caps headings.
4. g-036 U fixed (r = 2R, −3.1 × 10⁹ J) + verifier magnitude-plausibility rule; weap-027 -> alias of 025; soparm-001 -> 6.1; miasl-023.
5. Redraw (4 rounds + $0 fallback): WEP 8 % ✓, Gravitation 8 %, MISL 6 %; Rotational 18 %, Solids 22 %, MIP 19 %, CE 14 % (✗ ≤ 10 %).
   A live figure failing a gate never stays: it becomes the card's code-drawn concept figure.

## Batch 3 (all gates)            live  empty sections         text   $/card
Mechanical Properties of Fluids     81   —                      43 %   0.0091
Thermal Properties of Matter        68   — (10.2 topped up +4)  63 %   0.0089
Thermodynamics                      69   —                      58 %   0.0111
Kinetic Theory                      60   —                      43 %   0.0108
Oscillations                        62   —                      31 %   0.0077
Self-audit (30 random B2+B3 live figures, gates + judge, $0.003): 6 defects (4 off-idea pictures, 2 cut-off concept text) -> fixed
($0 concept rebuild; systemic: concept steps are now whole clauses, never cut mid-sentence - 205 live concept figures rebuilt).

## Batch 4 (2 lanes in parallel)   live  empty sections   text   $/card
Waves                               62   — (14.7 +6)      53 %   0.0106
Electric Charges and Fields         65   —                46 %   0.0088
Electrostatic Potential & Cap.      74   —                42 %   0.0092
Moving Charges and Magnetism        69   —                35 %   0.0088
Magnetism and Matter                64   —                56 %   0.0091
Concurrency: atomic ledger reservations (no double-pass of a cap), locked guard/report files, 502/429 backoff (5/15/45 s).

## Chemistry
Kit ($0, unit-tested): skeletal (RDKit, validated SMILES, wedges, resonance, condensed formula), scheme (curly arrows, atom balance),
energy profile, orbital boxes (aufbau/Hund, Cr/Cu), MO diagrams (bond order, magnetism), trend bars, unit cells (Z, packing),
titration curves (strong / weak, exact), galvanic cell (E°cell), colligative, apparatus (burette, electrolysis), particles,
composition (mass %, multiple proportions), limiting reagent, mole map.
Gold chapter Some Basic Concepts of Chemistry: 79 live, 10 original ids kept (stars kept), all parsed sections covered, $0.74
($0.0094/card), text 47 % (cap 25 %) - for review.

## Open issue (systemic): text share
Batch 3/4 visual chapters land at 31-63 % text. Cause: the strict geometry gate + per-card judge reject many drafted pictures
(round-1 judge pass 27-43 %) and concept ideas get flows; 4 redraw rounds bought B2 only 8-22 %. Physics has $6.90 for 10 chapters
(65 cards each at $0.0105) - not enough for many more redraw rounds. Reserve move allowance fully used ($1.50; reserve unspent $5.88).
Spend: physics $16.60 / 23.50, chemistry $0.74 / 16.50, global $26.71 / 100.
