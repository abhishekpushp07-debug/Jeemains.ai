# Phase 60 report: figure + content engine, pilot on Laws of Motion

Status (16 Dec 2026, final, after fix 2): **120 cards live on 38 figures (3.16 cards per figure), 23 cards on 5 free figures =
19.2 % free share** (Q-567 downgraded by the CTO to a tracked number: quality beats free share). Pilot ledger **$4.6382 of
$4.65**. Final `judge_set` audit: **37 / 38 figures pass the bar, 1 contested rejection, 27 loose-fit flags on 12 figures** (below).
Independent retest: root runs it next.

## Fix 2 (CTO: replace ALL rejected figures, quality beats free share; cap $4.30 → $4.65)
Engine: `engine/fix60b.py` (`audit` | `apply`), new `figures.judge_set`. It judges one live figure, free or AI, against `BAR`
plus JEE physics: arrow directions, the points where forces act, weight through the centre, true force pairs. It also checks
the figure against **every card that shows it** and returns misfit cards. Labels are shown to the judge, because AI images are
text-free by design. Order per card set: a clean chapter figure (shared, $0 image) → Commons pool under the bar plus `judge_set`
→ AI, text-free, with NCERT labels drawn by the app. A partial fit is kept for the fitting cards, and misfit cards go to a
rehome step (the closest clean figure, judged per card).

The **builder's own physics review** looked at every generated image before publishing (`BUILDER_REJECT`). It blocked 3 with
wrong arrows: tension drawn downward on a hanging block, and the normal force drawn into the ramp twice. It also caught a live
physics error the judge had passed: the old vertical-circle figure drew the tension at the top pointing **up**, away from the centre.

| removed figure | why | cards now on |
|---|---|---|
| Friction_diagram.svg | F_A/F_W/F_fr notation | air-hockey photo (motion persists) |
| Friction_relative_to_normal_force.png | Fn/Fr, "W=mg" text | air hockey, spring balance (AI), hanging mass, collision, gun, **banked road (AI)** |
| Inclined_plane_with_forces.svg | F_H/F_G notation | collision, free-body (AI), Galileo incline, Lami (AI) |
| Free_body_diagram.svg | caption text | **smooth incline (AI)**, **rough incline (AI)**, friction block (AI) |
| Free_body_diagram_mod.png | extra force, weight off-centre | smooth / rough incline (AI) |
| Free_body_diagram.png | W/F notation, no friction | free-body, smooth / rough incline, **pull at angle θ (AI)**, hanging mass |
| Máquina_de_Atwood_23.svg | wrong tension-pair setup | **table + pulley (AI)** |
| Torque_at_angle.png (s07-10) | formula text "F·cosθ" | **couple on a rod (AI)** |
| Free Body Diagram (Angle of Repose).png (fix 1's swap) | "mg sinθ" text | smooth incline (AI), free-body |
| old AI vertical circle | tension up at the top (physics error) | **vertical circle (AI, new)** |
| old AI sliding block (eaeefd…) | the friction arrow reads as forward | air hockey, free-body, friction block |

There are 16 new AI figures: smooth incline, rough incline, vertical circle, table + pulley, banked road, conical pendulum,
couple, pull at angle, spring balance, sideways-pulled load, coasting spacecraft, perfectly inelastic carts, Newton's cradle,
2-D collision, walking and apple–Earth. All are text-free and use **NCERT notation in the app labels**. Existing
labels were normalised: F_belt → F, F12 → F₁₂, m1 → m₁, T1 → T₁, -ma → −ma, at most 4 per figure. Live label set: F, F₁…F₃,
F₁₂, F₂₁, N, f, mg, T, T₁, T₂, kx, m, m₁, m₂, a, v, v₁, v₂, u, h, t, Δp, dm/dt, α, θ, −F, −f, −ma.

**Fix 2 spend: $1.0515** (23 images at $0.04 = $0.92, including retries, plus 222 vision calls = $0.1315). Commons pool picks
this pass: 0, because no pool file passed the strict bar for these setups.

Report bug fixed in `run.py`: published / free share / figures were counted on draft groups. They are now counted on the
live cards after overrides. Published was reported as 122; it is now 120, because the importer refuses s04-06 (a duplicate of
s02-12) and s05-08 (formula too wide). Those 2 were never live.

**Final audit (`runs/fix60b-final-audit.json`), 38 live figures:**
- **37 pass the bar.**
- **1 contested rejection: the walking figure (s05-07).** The judge says the "arrows are misleading". Builder review says the
  figure is correct: both arrows sit at the pushing back foot, the ground is pushed backward and friction on the foot points
  forward. It is published on the builder's review and flagged here. A regenerate costs $0.04, and the cap was spent.
- **27 loose-fit flags on 12 figures.** The figures themselves pass. Examples:
  - Aristotle / impetus cards on the air-hockey photo
  - mass-vs-weight cards on the spring balance
  - s03-06 coin-and-card. No figure fits it; its AI image did not fit under the cap.
  - s09-03 / s09-11 on the vertical circle

  **The per-figure judge is not stable:** the same card gets a different verdict depending on which other cards are listed
  with it. For example, lom-05 / s06-02 / s03-04 / s06-12 passed on the collision figure as their own set but were flagged
  when judged together with the 1-D collision cards.

  Recommendation (Phase 61):
  - judge **per card** (120 × ~$0.0006 ≈ $0.07, deterministic per card)
  - make ~8 more setup figures (coin-and-card, mass vs weight, Aristotle push…), Commons first
  - estimate ≈ $0.40

## Fix after iteration_82 (9 pass / 1 fail; physics review 0 errors). Fix cap +$0.40 → $3.90
1. **NCERT reference shown**: on the card face in the meta row ("NCERT 4.2" beside n/N, testID `witcard-ncert`, full text as its
   accessibility label) and in the Power sheet ("Source: NCERT Physics XI, 4.2", `power-ncert`). Fit rerun: **0 / 480**
   (120 × 340/390 × light/navy; the check now also fails a missing or cut NCERT tag).
2. **Weak free figures replaced** (`engine/fix60.py`; per card set; order: a figure the chapter already has → the seeded Commons
   pool → AI text-free with app-drawn labels):
   | set (cards) | was | now |
   |---|---|---|
   | box on a table (s03-05, s03-12, s08-09) | grid-paper sketch | AI (labels mg, N) |
   | friction on a floor (lom-07, s08-04, s08-11, s04-09) | grid-paper sketch / Freebodydiagram.jpg | chapter AI figure |
   | two blocks pushed (s08-12) | grid-paper sketch | AI (F, m₁, m₂) |
   | lift (lom-08, s05-12) | grid-paper sketch / slide capture | the chapter's lift figure (AI) |
   | rocket (s04-10) | slide capture | the chapter's rocket figure (AI) |
   | free body diagram, 2nd law (lom-02, s04-01/03/04/05/12) | slide capture | AI (F, a, m) |
   | hanging mass, equilibrium (s07-01/05/09/12) | Torque_at_angle.png | the chapter's equilibrium figure (AI) |
   | incline (s04-02, s04-11) | Rownia.svg (F_H notation) | Commons "Free Body Diagram (Angle of Repose)" (passed the bar) |
   Torque_at_angle.png stays only on s07-10, as asked (note: the tightened bar also rejects it: "formula text").
   Fix spend: $0.1857 (audit + picks + 3 AI images); pilot ledger now **$3.5865 of $3.90**. Re-run: 0 fetches, 1 cached-miss AI call.
3. **Tightened vision bar** (`figures.BAR`, used by every pick and by the new `figures.judge` audit): rejects hand-drawn /
   grid-paper sketches, slide / screenshot / page captures, baked-in sentence text (single-letter labels fine), non-English
   notation, watermarks / blur, wrong physics, and a depicted setup that is not the idea's setup (lift needs a lift, rocket a rocket …).
   **Audit of all 16 free figures: 6 pass, 10 fail.** The 3 named ones fail as expected (grid-paper sketch; slide capture;
   formula text). **7 other rejections (still live, not replaced, awaiting a decision):**
   | file | cards | reason given |
   |---|---|---|
   | Friction_relative_to_normal_force_(diagram).png | 8 | labels Fn, Fr and equation text W=mg |
   | Free_body_diagram.png | 6 | friction vector missing, normal force direction |
   | Inclined_plane_with_forces.svg | 5 | non-English notation F_H |
   | Free_body_diagram.svg | 3 | baked-in caption text |
   | Friction_diagram.svg | 2 | notation F_A, F_W, F_fr |
   | Free_body_diagram_mod.png | 2 | "weight not drawn through the centre" (looks like a nitpick) |
   | Máquina_de_Atwood_23.svg | 1 | "wrong tension pair focus" |
   Passing: Air hockey puck photo, Rownia.svg (passes but swapped, a clean alternative existed), Atwood_machine.svg,
   Atwood-machine.svg, Collision_with_mass_and_velocity.svg, block-and-spring diagram.
4. **NCERT tags**: s02-06 (pseudo force) → NCERT Physics XI, 4.11 (solving problems in mechanics; NCERT has no separate
   pseudo-force section); s02-11 (equilibrium) → 4.8.
5. **Cost lever for Phase 61 (CTO decision, not built)**: **more figure sharing + Commons-first** (target 5 cards per figure;
   seed the chapter's Commons categories before drafting and pick figure ideas from what exists; ≈ 40 % AI ideas) → **$63
   projected for 15,000 cards**. Backup only: a cheaper image model (~$0.02 an image, $63 alone).

**Free share after the fix: 47 / 120 cards = 39 % (14 of 33 figures) — below the 50 % Must again**, because the tightened bar
moved 26 cards off weak free figures and no clean free figure passed for most of those setups. If the 7 other rejections are
also replaced (27 cards, plus s07-10 on Torque_at_angle), free share would fall to 19 / 120 = 16 % for about $0.03 vision + up to 7 AI images ($0.32, over
the $3.90 cap). Decision needed: replace them (raises the cap again) or accept some as false positives.

## Re-pass (CTO decision: cap $3.50, global $100 figure cap unchanged)
- `engine/repass.py`: a free pool of **322 Commons files** with an allowed licence, seeded through **api.wikimedia.org only**
  (`incategory:"…"` searches for the 12 categories: Free body diagrams, Inclined planes, Atwood machines, Pulleys, Friction,
  Centripetal force, Circular motion, Collisions, Momentum, Newton's laws of motion, Springs (mechanical), Tension (physics)),
  plus rule-built "<topic> diagram" searches from the physics topic map. Each file's licence and author come from its
  robots-allowed /wiki/File: page. OpenStax /apps/archive stays off; there is no Google finder without a key.
- Every idea whose figure was AI was re-tried against the pool with **the same vision bar** (same prompt, same model). First
  ranking by plain word overlap gave the same generic files to every idea (6 replaced, 15 kept AI); an IDF ranking with
  stop-words replaced 2 more; then stage 2 (step 1 of the order: a free figure the chapter already has, same vision bar) 3 more.
  An AI figure was replaced only where a free one passed; nothing else was swapped.
- The ideas that had no figure of their own after the cap hit in pass 1 went through the fixed pipeline (cache reuse → Commons →
  … → AI).
- **Result: 32 figures (16 free, 16 AI) on 120 cards, 3.75 cards per figure; free cards 68 / 120 = 56.7 %.**
  The re-pass cost $0.4083 (vision $0.088, 8 images drawn $0.32).
- Free figures: PD, CC0, CC BY 2.0, CC BY-SA 3.0, CC BY-SA 4.0; every one has an author and a live source page (HTTP 200).
  WebP max 41 KB (avg 15 KB), max 1080 px. Re-run: 0 source fetches, 0 AI calls.
- Other chapters byte-identical, the 10 original ids kept, /api/openapi.json 200 (re-checked).

## Q-565, two ways
- **(a) Raw ledger, everything the pilot spent on figures** (including the wasted first pass: 37 images drawn, 16 in use):
  images $1.48 + vision $0.1622 = $1.6422 / 120 cards × 15,000 = **$205.28** ✗.
- **(b) Steady state for the next chapters, fixed pipeline** (no one-time pilot waste). Assumptions, all measured on the pilot:
  3.75 cards per figure (32 ideas per 120 cards, so 4,000 ideas for 15,000 cards); 50 % of ideas end AI (16 / 32); vision
  $0.00103 a call (157 calls, $0.1622); about 3 vision picks per idea (chapter reuse, the seeded pool, search); an AI idea also
  costs $0.04 for the image, a $0.001 no-text check and about 10 % redraws ($0.004).
  Free idea $0.0031, AI idea $0.0482 → $0.0257 an idea × 4,000 = **$102.6** ✗ (Must ≤ $100, over by $2.6).
- **Levers (not built), with numbers:**
  | lever | assumption | 15,000 cards |
  |---|---|---|
  | more figure sharing | 5 cards per figure (3,000 ideas) | $77 |
  | Commons-first from the start (category seeding per chapter before drafting, ideas chosen from what exists) | 40 % AI ideas | $84 |
  | lower-tier image model | $0.02 an image | $63 |
  | sharing + Commons-first | 3,000 ideas, 40 % AI | $63 |
  The engine's global $100 figure cap stops any rollout cleanly before $100 in any case.

## What was built
- **Engine** `backend/features/witcards/engine/`:
  - `core.py`: the harvest cache `wc_harvest`; polite fetching (robots.txt, 1 request/s per host, named User-Agent); refusals `wc_refusals`; the spend ledger `wc_spend`; the pilot cap and the global $100 figure cap; figure storage under `witcards/figures/`.
  - `text.py`: Claude Haiku 5.5 drafts 12 cards per subtopic from the NCERT outline plus OpenStax notes, in its own words, with an NCERT section on every card. GPT 5.5 checks them (low reasoning effort after subtopic 6). A flagged card is fixed once and re-checked, otherwise dropped.
  - `figures.py`: sources in the decided order: Commons, then OpenStax, NROER, NASA, the Google finder, and AI last. The cheap vision pick (gemini-2.5-flash) only picks or rejects. Allowed licences: PD, CC0, CC BY, CC BY-SA only. Figures are stored as WebP ≤ 80 KB, ≤ 1080 px.
  - `run.py`: the CLI; publishes only complete cards; writes a JSON report to `phase60/runs/`; tidies plain-text symbols (mu_k → μₖ and the like).
  - CLI: `cd /app/backend && python -m features.witcards.engine.run <chapter> --cap 3 [--dry]`.
- **Serving**:
  - `GET /api/witcards/fig/{key}`: immutable WebP with a 1-year cache.
  - The chapter payload resolves v2 `figure.key` to `figure.url`.
  - The importer accepts the figure fields `source` and `labels`, and enforces the licence rule and the label limits (≤ 4 × ≤ 12 chars).
- **App**:
  - `CardFace` shows the stored figure on a white plate, with a credit line ("Wikimedia Commons · CC BY-SA 4.0" or "AI figure").
  - AI figures get app-drawn label chips (F, mg, N …).
  - The formula sits under the figure.
  - The figure prefetches 2 ahead (expo-image, memory-disk cache).
  - The Power sheet has a "Figure: … · Figure credits" link.
  - New screen `app/cards/credits/[id].tsx`: every free figure with author, licence, card count and a link to its own source page; AI figures are counted.
  - `data.tsx` makes figure URLs absolute. `fit.ts` adds an 18 pt title step for the longest titles at 340.

## Pilot result: jee-phy-11-laws-of-motion
- **Cards**: 129 drafted, 7 dropped (5 by the checker; 2 for the trap being too long) and 2 refused by the importer (a duplicate; a formula too wide). **120 published, every one with a figure**, including the 10 original cards: same ids, same text, all ⭐ marks kept, now with figures.
- **Figures (before the re-pass)**: 30 distinct ones: 9 free (Commons: PD 2, CC0 1, CC BY 2.0 1, CC BY-SA 3.0/4.0 5) on 24 cards, and 21 AI on 96 cards.
  - Every figure is ≤ 33 KB (average 14 KB) and ≤ 1080 px.
  - The builder turned down one Commons pick in review (an off-syllabus pion-decay diagram); its cards took the next closest figure.
- **Spend ledger**: text $0.789 + check $0.970 + images $1.160 + vision $0.074 = **$2.9925** of the $3 cap.
  - The run stopped with "Spend cap reached …; no AI after that, the remaining ideas reuse the chapter's closest figure". No half-written card was published.
- **Re-run**: 0 source fetches, 0 AI calls (38 cached fetches, 71 cached AI answers), $0 (REQ-1263 ✓).
- **Refused sites, recorded and skipped, never bypassed**:
  - **commons.wikimedia.org `/w/api.php` and `/api/rest_v1`**: disallowed by robots.txt. Search goes through api.wikimedia.org (allowed); file pages `/wiki/File:` are allowed.
  - **openstax.org `/apps/archive/…`**: the figure files are disallowed by robots.txt, so there are no OpenStax figures. The OpenStax book text pages (allowed) were used as drafting notes.
  - **nroer.gov.in**: connect timeout.
  - **Google finder**: skipped, because no Custom Search key is configured (it would only ever be a finder).
  - **NASA images API**: reachable, but nothing was picked for these ideas.

## Why free share is low, and what was learnt
1. In pass 1, Haiku's Commons queries were too specific ("air hockey table puck frictionless diagram"), so 0 hits for most ideas. OpenStax figures are robots-blocked. So 20+ ideas went to AI ($0.96).
2. The fix landed mid-pilot:
   - shorter-query fallbacks plus a physics topic map;
   - a relaxed vision pick ("fits the topic"; still no watermark, foreign text or wrong physics);
   - step (1) reuse of a figure the chapter already has;
   - after a cap hit: no more AI, and the remaining ideas reuse the closest chapter figure.
   The re-pass found Commons figures for 10 ideas. By then the ledger was at the cap, so the 21 AI ideas could not be retried.
3. **Proposed for the next chapter, before any rollout**:
   - Seed Commons from curated categories (Free body diagrams, Inclined planes, Atwood machines, Centripetal force, Friction, Collisions, Newton's laws) instead of free-text search.
   - Generate queries by rule from the idea's physics topic.
   - Allow one vision pick per candidate list.
   Expected: ≥ 50 % free share. Ongoing per-card figure cost ≈ 0.5 × $0.045 / 3 cards ≈ $0.008, which projects to about $110 at the current 3–4 cards per figure. Sharing more (5 cards per figure) brings it to about $65.
   **This needs about $0.30 more on the pilot (vision only), above the $3 cap: an owner decision.**

## Q results
| Q | Must | Result |
|---|---|---|
| Q-565 projected 15,000 cards (figures + vision) | ≤ $100 | (a) raw **$205.28 ✗**; (b) steady state **$102.6 ✗** (over by $2.6; levers above reach $63–84) |
| Q-566 pilot total | ≤ $3 → $3.50 (CTO) (Plan ≤ $1.5) | **$3.4008 ✓** against the raised cap (✗ against the original $3; Plan ✗) |
| Q-567 free share of cards | ≥ 50 % | **56.7 % ✓** (68 / 120; 16 of 32 figures free) |
| Q-568 figure fit, 30 random cards | ≤ 2 bad | pending the independent tester |
| Q-569 physics on 30 random cards | 0 wrong | pending the independent tester (GPT 5.5 checked every card; 5 dropped) |
| Q-570 licence + dead links | 0 | **0 ✓**: script over all 16 free figures (licence allowed, credit present, source page HTTP 200, figure served ≤ 80 KB); the 10 links to open are the tester's |
| Q-571 swipe → next figure shown (production export, 4× CPU, 30 swipes) | ≤ 400 ms | **p95 81 ms ✓** (p50 69, max 88) |
| Q-572 fit, 120 cards × 340/390 × light/navy | 0 | **0 ✓** (480 checks; 3 long titles at 340 were cut until the 18 pt title step was added, then rerun) |
| Q-573 marks lost / changes outside the pilot | 0 | **0 ✓**: the other 3 chapter payloads are byte-identical, other-card hashes and counts unchanged, 7 accounts' Laws of Motion stars intact, the 10 original ids and text unchanged, /api/openapi.json 200 |
| Q-574 owner score | ≥ 85 | pending the owner |

- **Swipe** (Phase 59 gate, on the pilot): settle p50 239 / p95 247 ms; dropped frames p95 0, max 1; heap +0.65 MB after 100 swipes; a11y 0 bad (the Power sheet credits link included).

## Files
- `proof/before.json`, `proof/after_diff.json` (Q-573); `proof/q570.json`; `proof/perf60.py` + `perf60.json` (Q-571 and the Phase 59 gates); `proof/fit60_a.json`, `proof/fit60_b.json` (Q-572); `runs/*.json` (per run: rows, groups, figure decisions, refusals, licence rejects).
- Per-card table (source, licence, $ = the figure's $ split over its cards plus the text $ split evenly): `cards_table.md`.
- Tests: `tests/test_phase60_engine.py` (licence rule, banned sites, WebP ≤ 80 KB / 1080 px, cap stops before the call, figure-route key guard, openapi). `test_phase4` and `e1_tests/test_tscheck_wc_content.py` now expect ≥ 120 Laws of Motion cards; `test_phase59_witcards_v2` uses Integrals for its v1-shape check.
