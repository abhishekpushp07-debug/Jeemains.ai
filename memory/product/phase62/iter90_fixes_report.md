# Phase 62: iteration-90 fixes (items 1 to 5)

Spend: $0.505 from reserve (tag check $0.421, duplicate-field rewrites $0.084). Everything else was code at $0. Reserve left: $5.34 (floor $4.38).
Tests: 104 passed (phase 61 and 62 suites, including 7 new tests in `tests/test_phase62_iter90_gates.py`). `/api/openapi.json` returns 200.

## App-wide gate scan after the fixes (all live cards)
| Gate | Hits |
|---|---|
| Editor leaks (whole field replaced by "no change", "unchanged", "N/A" or similar) | 0 |
| Raw LaTeX, superscripts outside the whitelist, hat-below glyphs, multi-letter Unicode subscripts, stand-in subscripts | 0 |
| Tag heading that belongs to a different section number | 0 |
| Duplicate trap, example, insight, shortcut or gist within a chapter | 0 |
| Figure gates (molecule, repel/attract, E vs B field, sig-fig value, text overflow) on every live figure whose spec could be recovered (240 of 1,395) | 0 |
| Family and text suspects (pair cards that say "repel", E or B field cards, skeletal molecules): 23 checked by eye | 0 left |

Limitation: older live figures did not store their spec. Only 240 of 1,395 could be matched exactly (by re-render hash) and re-gated by code. **From now on every Kit figure stores its `spec` in the figure metadata** (gold `_store_fig`, importer `FIGURE_KEYS`), so all future figures can be re-scanned.

## 1. Editor leaks
- Gate: `text2.bad_rewrite()` is used by both `apply_flags` and verify arbitration. It rejects rewrites that contain meta-text ("no change", "unchanged", "N/A", "keep as is", a fully bracketed note and similar) and rewrites shorter than 60 % of the original. The original is kept.
- Restored: the 11 named cards plus 12 more found by the scan, 23 in total. The originals came from the draft checkpoints and were run through texfix. Two of them (kt-v3-033 shortcut, kt-v3-036 example) had no original value, so those fields are back to empty.

## 2. Superscripts
- `SUP` whitelist: digits, + − = ( ) and n only. Anything else is written as `^x` or `^(…)`, e.g. 10¹⁴, (x²+R²)^(3/2), e^(iθ), PV^γ.
- Gate `bad_scripts()` runs inside `leaks()` and rejects:
  - any modifier-letter glyph outside the whitelist;
  - hat-below letters such as ḽ (vector hats must be k̂ î ĵ).
- Fixed: g-v3-018/019 (10¹⁴), mcam-v3-005 (2k̂), mcam-v3-028 ((x²+R²)^(3/2) = R³), ecaf-v3-060 (1/r³).
- Also fixed 6 other glyph cases: g^y, vf, e^(−kt), and PV^γ / TV^(γ−1) in t-v3-050/051.

## 3. Stand-in subscripts
- Multi-letter Unicode subscripts are now written as plain letters everywhere: Sla, Ssl, vrms, Fext, Imax.
- New stand-in detector:
  - checks the formula's long subscript (I_{enc}) against a one-letter glyph in the text (Iₑ);
  - uses a small list of word-linked stand-ins (Iₑ or qₑ in a card that says "enclosed").
- Fixed: mpof-v3-068/071/072, mcam-v3-037..043 (Ienc; formula of mcam-043 corrected to I_{enc}), and about 90 other cards with multi-letter subscripts.
- vₑ (escape speed) and Fₑ (electric force) are real notation, so they stay legal.

## 4. Figures
New module `figgate2.py`:
- **Molecule gate**: a curated table (cisplatin is cis, transplatin is trans, as a square-planar complex). Other named compounds are checked against PubChem PUG-REST (free, cached in `engine/data/pubchem_cache.json`); formula and InChIKey must match, including the stereo layer when PubChem has one.
- **pair gate**: card says repel / like poles → the figure must use kind `repel`, which is a new rendering.
- **field-type gate**: an E card never shows B loops and a B card never shows E lines. In magnetism chapters, Gauss's law means the magnetic one.
- **sigfig gate**: the number drawn must appear in the card.
- **Text overflow**: `_box` no longer drops lines past four. Text that does not fit its box is now a collision, and collisions are already gated.
- **Framing**: `Svg.add()` and `ellipse()` now widen the frame for raw `<ellipse>`, `<circle>` and `<rect>` shapes.
- Field lines now stop at the plate edge instead of being clamped into bent lines along the border.
- New templates:
  - `complex` (square-planar cis/trans);
  - `field` kind `sample` (dia/para streamlines);
  - pair kind `repel`.

Re-rendered and gate-clean:
- **Named by root:** sbc-v3-001 (cis-[Pt(NH₃)₂Cl₂]), mam-v3-004 (N–N repel), ecaf-v3-060 (radial E field), w-v3-003 / sbc-v3-013 (compare tables), epac-v3-014 (V vs r graph for a shell), sbc-v3-010 (flow that fits), sbc-v3-025 (123.45, 5 significant figures), g-v3-038 (full ellipse, perigee 1.2 RE / apogee 1.8 RE, Earth at the focus).
- **Found in my own suspect check:**
  - ecaf-v3-061: the line-charge E card showed B loops; now radial E.
  - mam-v3-056: the diamagnet card showed a point charge; now B lines expelled around the sample.
  - mam-v3-040: magnetic Gauss's law showed an E dipole; now closed B loops.
  - 8 E-field cards had clamped edge lines; re-rendered.

## 5. Content
- **Tag gate (verify step, `contentgate.retag`)**:
  - Code scores each card against every parsed NCERT section.
  - Suspects (tag below 50 % of the best section) go to one cheap model call with the chapter text. It names the section whose text states the idea, and the card is re-tagged.
  - A second code check makes sure a tag's heading is its own number's NCERT heading.
- **What it found**:
  - Waves: tags were systematically one section low ("14.6 Beats" for 14.7, and so on). 58 Waves tags are fixed; w-v3-060 (string tension) is now 14.4 Speed of a travelling wave.
  - 35 more cards were re-tagged in other chapters (list in `retag_90.json`).
- **o-v3-011 stays 13.2.** NCERT 13.2 says: "Any material medium can be pictured as a collection of a large number of coupled oscillators. The collective oscillations of the constituents of a medium manifest themselves as waves." The tag check confirms it.
- **mpof-v3-063** shortcut now says 3–4 molecular diameters (about 1 nm), matching the example (3–4 × 0.3 nm) and the core (~10⁻⁹ m).
- **In-chapter duplicate-field gate** (`contentgate.duplicate_fields`): exact match, or ≥75 % term overlap on the same field, catches litre vs liter. gold `publish` drops a new card that repeats a field of another card in the chapter.
  - App-wide it found 13. All were rewritten for their own card and the arithmetic checked by hand: sbc-v3-015, kt-v3-021/023, lom-v3-046, o-v3-015/042/055/056, t-v3-007, mam-v3-020/054, mcam-v3-043/061/063.
