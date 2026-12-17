# Phase 61 report: engine v2, screens locked, Laws of Motion gold chapter

Resume point: **stopped after the bake-off (Pocket B), waiting for root's model choice.** Next steps: Pocket C kit polish plus a
uniqueness script, then Pocket E (full regeneration of Laws of Motion).

## Pocket A: screens (done, 17 Dec)
- `/cards/[id]` is restored byte-for-byte to git `25762e7c` (the pre-Phase-59 viewer, still unreachable from the UI). The chapter
  page opens `/chapter-stories/[id]`, and its code is unchanged since `25762e7c`.
- **Important** now has its own static route, `app/cards/important.tsx`, registered in `_layout`. It uses the Phase 59 Deck,
  CardFace, Balloon and Power sheet, and shows only the subject's starred cards.
  - **Face:** title + **gist**, sized by `fitCard`. The face never cuts the core.
  - **More:** the Power sheet shows the full core under "More" when the card has a gist. A v1/v2 card with no gist keeps the
    Phase 59 sentence fit.
- **Chapter Stories** (`ChapterViewer` + `WitCardView bare`) changed in only two ways:
  - The card's own `figure` is shown inside the existing pearl plate (`story.plate` / `plateRim`), at its own aspect, with a
    credit line. AI figures also get their code labels.
  - `example` appears as a "WORKED EXAMPLE" band in the existing Labelled style (sky hue). `ncert` stays the original caption.
- `data.tsx`: witcard.v3 type fields `gist` and `aliases`, and figure fields `kind: "kit"`, `w` and `h`.
- Proof: a screenshot of `/chapter-stories/jee-phy-11-laws-of-motion` shows the figure in the plate and the example band, and
  `/cards/important?subject=physics` renders. TypeScript and ESLint are clean.

## Pocket D: budget buckets (done)
- `core.py` sets `BUCKETS` to pilot 4.64, p61 4.00, physics 18, chemistry 16, maths 14, biology 30 and reserve 13.36, with a
  `GLOBAL_CAP` of $100.
- Every new ledger row carries its `bucket`. Pre-Phase-61 rows were back-filled to `pilot`.
- `Run(chapter, cap, bucket)` stops with "Spend cap reached" when the bucket is full, or when the global total plus the estimate
  would pass $100. The per-run chapter cap is still applied too, which gives a tiny test cap for JRN-732.
- **Ledger at the stop point:**

  | | spent |
  |---|---|
  | pilot | $4.6847 |
  | p61 | $0.6854 |
  | **total** | **$5.3701** |

  The pilot figure ($4.6382 Laws of Motion plus $0.0465 for a Phase 60 `smoke-test` chapter) is $0.045 over the $4.64 bucket.
  That was spent before buckets existed, so it is recorded here rather than hidden.

## Pocket B: content engine v2 + bake-off (stop point)
- **Grounding:** `ncert.nic.in` fails TLS verification (`CERTIFICATE_VERIFY_FAILED: unable to get local issuer certificate`, a
  missing intermediate). It was recorded in `wc_refusals` and **not bypassed**.
- The fallback is the OpenStax University Physics Vol 1 text pages (CC BY 4.0; robots.txt allows our UA, and only GPTBot is
  disallowed on /books/): 9,000 characters of notes.
- `engine/text2.py`:
  - schema v3 brief and the Figure Kit spec documentation for the drafter;
  - `copied_run` rejects any card sharing a 12-word run with its source (REQ-1273);
  - `problems()` checks the schema (core 60–120 words, gist ≤ 160 characters, required fields, the figure spec validates).
- `engine/kit.py`, **Figure Kit v1**, drawn by code and rendered SVG → PNG (cairosvg) → WebP on the pearl plate, $0:
  - **Geometry is computed by code:** weight from the centre and straight down, N perpendicular to the surface, friction
    along the slope, tension along the string, parallel arrows drawn side by side, and a viewBox that grows so nothing is cut.
  - **Families:** mechanics (floor, incline, table, pulley, hanging, conical, springs), circle, collision, vectors, graph
    (safe function eval, shaded area, bars, points), molecule (RDKit, SMILES validated, REQ-1278), energy levels, reaction
    profile, flow, cycle, compare, tree, timeline and Venn.
  - **Still to add** for Phases 62–64: circuits, ray optics, fields and waves, 3-D axes.
- **Bake-off:** [bakeoff.md](bakeoff.md). The same 10 ideas across sections 4.4–4.11, one call per model, with the figures
  rendered in `bakeoff/`.

  | model | $ / card | median core | script flags |
  |---|---|---|---|
  | Claude Haiku 5.5 | $0.0109 | 106 words | 1 (core 131 words) |
  | Gemini 3 Flash | $0.0029 | 84 words | 1 (step-function curve refused) |
  | Claude Sonnet 5.5 | $0.0227 | 103 words | 3 (gist > 160 ×3, one 12-word OpenStax run) |

- **Cost fit (drafting only):** only **Gemini 3 Flash** fits every subject cap. Physics would cost $9.74 of $18, Biology $12.99
  of $30. Haiku would need about $37 for Physics alone, and Sonnet about $76.
- **Waste:** a failed Haiku call ($0.0849, max_tokens with no text) and a re-keyed Sonnet re-run ($0.2349, builder error), both in p61.

## Round-1 review (root, iteration_84) → decisions
Reviewer averages: Sonnet 9.15 (0 errors), Haiku 8.35 (1), Gemini 7.6 (1; depth 6–7). Screens A passed. NCERT trust bundle approved.

## NCERT grounding (done)
`engine/certs/ncert_trust.pem` = certifi + **ISRG Root YE cross-signed by ISRG Root X2** (from the issuer's AIA URL
http://ye.i.lencr.org/, sha256 0F:C0:90:1C:…:85:F0); `core._verify()` uses it for ncert.nic.in only (full verification, no
verify=False). keph104.pdf (22 pages) fetched once and cached; `text2.ncert_sections()` → sections 4.1–4.11 (56,088 chars,
summary/exercises cut). NCERT is primary grounding, OpenStax the fallback; the 12-word copy check runs against the NCERT text.

## Figure Kit fixes (root's list, `tests/test_phase61_kit.py`, 7 pass, $0)
string tension follows the string segment to the pulley for any body (table block); piecewise / domain-limited curves
(comparisons, min/max); labels and notes are nudged to the nearest spot with no text and no arrow under them; any non-Latin
glyph renders in DejaVu Sans (T₁ + T₂ + mg = 0); components (label with sin/cos, or kind "component") are dashed and thin;
third-law cards (title/gist) must show the pair on two bodies (`card_figure_problems`); LaTeX-ish labels (F_{AB}, m_1, \theta,
\Delta p) become glyphs and real lowered/raised tspans.

## Bake-off round 2 (bakeoff2.md; round cap $0.60, spent $0.2679)
| drafter → checker | $/card draft+check | flags | median core | script problems |
|---|---|---|---|---|
| Gemini 3 Flash (+3 Sonnet exemplars, depth rules) → Claude Haiku 5.5 | **$0.0068** | 2 (rewritten) | 100 | 0 |
| Claude Haiku 5.5 (10/call, compact JSON, max_tokens 32k) → Gemini 3 Flash | **$0.0161** | 0 | 125 | 8 (core > 120 words) |
Prompt caching is not passed through by the Universal Key proxy (cache_read = 0 on identical 5k-token calls with cache_control).
Haiku writes 2.4k output tokens / card even in compact JSON. Gemini checker run 1 echoed the template ("<= 20 words") and run 2
returned 0 flags on the same Haiku cards: the Gemini checker is unstable. Measured production levers on the Gemini path
(per-batch NCERT sections, flags-only checker reply) ⇒ ≈ $0.0045 / card. Proposed rebalance: physics 19, chemistry 15, maths 16,
biology 30, reserve 11.36 (pilot 4.64, p61 4.00). Ledger: p61 $0.9533, total $5.638.

## Round-2 review (iteration_85) → decisions
Gemini 3 Flash → Haiku 8.46 (0 errors; depth gap on cards 3/5/7); Haiku 9.14 but ≈ $247 projected. Path (a) chosen; prompt rules
(i)–(v) added (core ends with a limit / when-it-fails / exam condition; formula = real LaTeX equation; example ends "Check:";
traps true under NCERT's signed convention; insight adds something new). Buckets rebalanced: physics 19, chemistry 15,
maths 16, biology 30, reserve 11.36.

## Figure Kit fixes before the gold run (`tests/test_phase61_kit.py`, 17 pass)
arrows start at the body's edge (never over 'm'); a normal at the contact starts at the top edge; opposing pairs are clamped
short of each other and run on their own lines; box text auto-fits (font shrinks to 10, whole words); zero quantities get no
arrow ("at rest"); recoil = gun + bullet at rest, then flying apart (drawn apart by code); every body in a free-body figure
has its forces, nothing is clipped (bodies feed the view box); forced piecewise friction graph (static rises to f_s,max, drops to
the flat kinetic level); mixed sub/superscript runs placed from the left edge (cairosvg); drawing cropped to its content.
New code-drawn families: `pair` (third-law pair, directions by code) and `atwood`; vectors `chain` (head-to-tail).

## Pocket C + E: the gold chapter (`engine/gold.py`, `phase61/gold.json`)
- Plan (1 Gemini call, NCERT text) → 16 batches by section (6–10 cards, only that section's NCERT text) → Haiku checks
  (flags + field rewrites) → script rules (schema v3, core 85–125 words, Check line, formula is an equation, LaTeX compiles
  ≤ 64ex, 12-word copy vs NCERT, figure rules) → one re-draft of failing cards, else dropped → Kit render → **every figure
  judged alone with its own card** (`figures.judge_kit`) → up to 3 re-specs (last one may use pair / atwood) → still failing:
  the card's own concept figure (flow) → ids → import → retired cards hidden.
- **Live: 118 cards** (2 dropped: "Why Action-Reaction Pairs Never Cancel" stayed 58 words after its re-draft; a duplicate
  "Rocket Propulsion and Variable Mass"). 10 original ids kept (lom-01…10); 108 new `wc-phy11-lom-v3-NNN`.
- **Stars carry:** all 110 retired pilot ids are hidden (never deleted) and each is an alias of exactly one live card
  (`tests/test_phase61_data.py`); the app resolves aliases in `useMarks` (a toggle moves the mark onto the new id). Proof: a
  guest with ⭐ on lom-01, s03-05, s08-09, v3-001 sees those 4 cards in Important.

| Q | measured |
|---|---|
| Q-575 / Q-576 reviewer score, physics errors | for the independent reviewer (gold chapter) |
| Q-577 depth | core median 105 words (85–125 enforced); worked example 118 / 118, each with a Check line; formula 106 / 118 (all compile); trap 115 / 118; NCERT tag 118 / 118; 12-word copies from NCERT 0 |
| Q-578 unique figures | 118 / 118 keys unique app-wide (script); 0 Commons, 0 AI (Kit covered physics) |
| Q-579 figure fits its card (judged alone) | **98 / 118 pass**; 20 cards carry their own concept figure (flow of the card's key steps) after 4 judged attempts |
| Q-580 $ / card | ledger for the chapter $2.5788 / 118 = $0.0219 incl. re-runs while tuning; one clean run's calls ≈ **$0.0133 / card** (draft 0.0034, check ≈ 0.0035, re-draft + re-check ≈ 0.003, figure QA + re-specs ≈ 0.0028) |
| Q-581 budget | p61 $3.5322 of $4.00; total $8.2168 of $100; pilot bucket $4.6847 of $4.64 (pre-bucket) |
| Q-582 untouched | 0 hidden cards outside Laws of Motion; other chapters' payloads unchanged; /api/openapi.json 200 |
| Q-583 stories locked | ChapterViewer unchanged since 25762e7c; WitCardView adds only the figure in the plate + WORKED EXAMPLE band |
| Q-584 fit | Important face: 0 of 236 cut (118 cards × 340 / 390); fit adds a 13 px step and a 5th line for a gist |

**Projection at the measured $0.0133 / card (text + figure QA):** physics 3,360 → $44.7 (cap 19), chemistry 2,520 → $33.5 (15),
maths 3,000 → $39.9 (16), biology 4,480 → $59.6 (30): **≈ $178 for all four, over the $100**. Levers (not built): checker on
text fields only (figure specs checked by script + vision) ≈ −0.0015; re-draft only the failing field ≈ −0.002; shorter
re-spec prompt ≈ −0.001 ⇒ ≈ $0.0088 / card ⇒ ≈ $118. Within $100 needs ≈ 100 cards / chapter (≈ $98) or a same-family
spot-check instead of a full Haiku check on low-risk batches.

## Fix pocket after gold review (iteration_86) — Laws of Motion only, p61 cap $4.50
1. **Named errors fixed** (`gold.OVERRIDES`, then verified like every card): v3-061 example → 50 N at 53° N of E, C = 50 N at 53° S of W, "fails if not coplanar" replaced by the concurrency/coplanar condition; lom-10 trap no longer self-contradictory; lom-09 example self-consistent (N = mg/cos15° ≈ 10,150 N, v = √(Rg tanθ) ≈ 16.2 m/s).
2. **VERIFY pass** (`engine/verify.py`, in the production pipeline): Gemini 3 Flash re-solves every example from its data only, flags contradictions / direction words / conditions; disagreement → Haiku arbitration (batched) with field rewrites → re-verify (batched) → else drop. LoM: 119 checked, 115 agreed, 4 disputed, 4 card errors confirmed and changed (Impulse shortcut "jerk"; third-law Check summing a pair; three-force shortcut sign; triangle-law shortcut excluding collinear), 0 dropped. Sensitivity: the 3 originals root named were all flagged (phase61/verify_sensitivity.json).
3. **NCERT tags by code** (`text2.ncert_tags`, heading_case): tag = card's section number + parsed NCERT heading; "Newton'S" fixed; test `test_every_ncert_tag_is_a_real_parsed_section` (all 118 match their own section).
4. **Figures**: Kit fixes + tests (25 pass): θ label at the arc's real mid-angle; every line incl. hatching and every body is a label obstacle (6 px margin); merged subscripts (F_air_push → F + "air push"); frame never crops a tall/narrow drawing (found + fixed: v3-100, v3-032 were cut). New code-drawn templates: walk, conical, spring, fluid, lami, coin_card, rocket, lean, rope, rolling, axes3d, double_incline, pair (exploded contact / stacked / attract with arrows on their own bodies, colour-matched). Flow figures: 2-5 steps ≤ 40 chars, never "…" (validated). **Live: 118 diagrams, 118 unique, 0 concept-flow; 114 pass the per-card judge; 4 live by builder over a judge rejection** (lom-04, v3-104 stacked contact pair; v3-046 attraction pair; lom-06 closed triangle — geometry unit-tested, the judge misreads them; root to rule). 3 compare tables (2.5 %).
5. **Stories stale-figure flash**: StoryFigure keyed by card id + figure url, expo-image `recyclingKey` + no placeholder (no other WitCardView change).
6. **Cost plan**: levers built (`--lean`: text-only Haiku check, field-only fix via `verify.fix_fields`, shorter re-spec = old spec's family doc only; max 2 re-spec rounds; missing verdicts re-verified as one batch) + **budget governor** (`engine/governor.py`: cards = max(floor 80, min(target 90/110, NCERT support, bucket ÷ chapters left ÷ $/card)), BudgetShort stop, `alloc` by NCERT text, `measured_per_card` re-plans every chapter; tests).
   - Clean $/card from this chapter's ledger by stage: draft .0034, Haiku check .0030 (text-only est .0024), redraft+recheck .0038 (field-fix est .0009), **verify .0035**, arbitration+re-verify .0010, vision .0009, re-spec .0015 (lean est .0013), plan .0002 → **≈ $0.0136/card lean incl. verify** (salted measure run not done: p61 had $0.09 left).
   - At $0.0136 the governor cannot hold the floor (P 49, C 52, M 47, B 68 cards/chapter inside the buckets). Reaching floor 80 everywhere needs ≈ $0.0098/card (drop the separate Haiku check — verify + arbitration replace it — and batch re-verify) **and** a rebalance P 22 / C 16.5 / M 19.6 / B 25.1: rollout $83.1 + spent $9.09 = $92.2, reserve $7.8 — decision for root.
   - Spend: p61 $4.4084 of $4.50; total $9.0931 of $100.

## Phase 62 batch 1, chapter 1: Units and Measurement (PAUSED for root)
- Live: 58 cards (planned 82; 22 dropped: 10 verify-disagree, 6+9 formula-not-an-equation, 5 missing figure; 1 import refusal "PYQ statistics"). Below the 70 floor (5 NCERT sections).
- Spend: chapter ledger $2.39 (estimate $0.75; root cap $2.45). Waste ≈ $1.17 (aborted re-plan/drafts + truncated verify, before the fixes). Clean ≈ $1.22 → ≈ $0.021/card: draft .0048, field-fix .0045, verify .0038 (medium), full Haiku check .0021 (quality governor tripped: 2 of 9 sampled cards flagged), arbitration .0018, figures .0015.
- Gates: failed rules (raw drafts) missing/unknown figure 24, formula-not-equation 9, FBD-mg 5, LaTeX title 2; verify 71 checked / 55 agreed / 16 disputed (3 card errors, 13 verifier errors) / 10 dropped; dupes 1; figure unresolved 5.
- Figure mix: compare 27, flow 18, tree 4, venn 3, vectors 3, mechanics 2, circle 1, graph 1 (text-structured figures dominate in this non-visual chapter).
- Draft sensitivity (thinking medium, 10 gold briefs, $0.047 + verify, total $0.12 — $0.02 over the $0.10 limit): gate pass 9/10 (gold ≈ 82 %), core median 107 words (gold 96), verify first pass 7/10 (3 figure/section flags, no numeric errors) → quality no worse, but no cheaper than default ($0.0047 vs ≈ $0.003/card), so drafting stays default.
- Waste guard live: stage checkpoints (<chapter>.json.drafts/verified.ckpt.json), plan frozen (phase62/plans.json), chapter cap = 1.3 × estimate, batch stops on a chapter that does not import.
