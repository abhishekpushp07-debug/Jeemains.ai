# HANDOFF: read this first (for a forked / new orchestrator session) — 14 Dec 2026

> **SUPERSEDED for current state: read [HANDOVER.md](HANDOVER.md) (23 Dec 2026, fork point) first.** This file is kept as history: colleges pipeline, content lanes rules, Phases 43–94.

## 1. What this is
**Wit Cards** is an independent, premium JEE / NEET study app based on the mechanics of the owner's earlier JEELIVE app. It has its own FastAPI + MongoDB backend, accounts and data.
- **Stack:** Expo / React Native in **/app/frontend** (yes, the Expo app lives there); backend in /app/backend.
- **Builder agent:** `mobile_dev` (Expo). The tester is `e2e_tester`.
- **Preview:** https://witcards-jee--7dwx0gi8.preview.emergentagent.com (env_slug `witcards-jee--7dwx0gi8`, confirmed 15 Dec 2026). Production (deployed before Phase 36): https://rapid-rank.emergent.host.
- **Master scope:** /app/memory/product/overview.md. Each phase has its own phaseNN/requirement.md, journeys.md and report.md.
- **Next free ids (after the 43c docs):** REQ-1093, JRN-605, Q-434. Next independent test report: /app/e1_test_reports/iteration_57.json (never overwrite older ones).
- **Phase 43 status:** 43a CLOSED (iteration_54/55), 43b CLOSED (iteration_56), 43c CLOSED (iteration_57). Phase 44 CLOSED (eng 1–25, iteration_58/59). Phase 45 (eng 26–50) tested in iteration_60; Phase 46 (eng 51–75) tested in iteration_61; Phase 47 (eng 76–100) tested in iteration_62 (UoH photo → the vision check, Phase 48). Next independent report: iteration_63.json. Next free ids: REQ-1138, JRN-635, Q-470.
- **Status update (15 Dec 2026, night, root):**
  - Engineering 1–100 FROZEN by the owner (96 live).
  - Phase 48: medical 1–25 data.
  - Phase 49: speed, CLOSED iteration_63.
  - Phase 50: medical presentation + NEET Rank, CLOSED iteration_64.
  - Phase 51: medical richness, CLOSED iteration_71 (14/15; its 2 bugs fixed first in Phase 52). Q-495 15 % and Q-497 40 % accepted as source-limited.
  - Phases 52–54: medical 26–100, docs written; after Phase 54, STOP for the owner's review.
  - Next independent report: iteration_72.json. Next free ids: REQ-1211, JRN-684, Q-529.
- **Phase 43 split:** 43a free-facts engine (dry runs) → 43b 5-college pilot → 43c speed gate + production data path. Docs: phase43a/.

## 2. Standing owner rules (the "golden / diamond rules")
- **Authority and pace:** the CTO has full authority. Don't stop, and don't ask the owner except for money, credentials or a real conflict with an earlier owner rule.
- **Pockets:** work in small, isolated, perfect pockets and be very sensitive to what is already built.
- **The JEELIVE reference** (/app/jeelive_reference/) is reference only. Never serve, run, import, delete or publish it, and never put private upload URLs in code.
- **Content:** no invented facts and no fabricated numbers. Photos are free-licence only and credited. Be honest online: robots.txt, an honest User-Agent, and no working around refusals.
- **Lightweight:** keep the app light, fast and low-cost. Use AI only as a last resort.
- **Looks:** Rapid Fire and Rank keep the JEELIVE look. The approved light Home is not redesigned. Royal Navy dark uses white text only. Owner taste: elegant, glassy, "less colour, more glass".
- **No** payments, OTP/SMS or runtime AI.
- **Bugs:** for any owner-reported bug, first make sure whether it is in the preview or production.
- **Talking to the owner:** he is non-technical and writes Hinglish. Keep replies short and plain.

## 3. Done and independently tested (most recent first)
- **48 (built 16 Dec 2026; waits for its independent test):** the VISION CHECK (the one AI use: Gemini 2.5 Flash, yes/no
  label, cached, ledgered, $0.05 cap, outage-safe; `research/vision.py`) over every live photo of eng 1–100 + AIIMS + MMC,
  rejects withdrawn, re-pick; total vision $0.0727. Medical 1–25 LIVE IN PREVIEW: 18 imported; held CMC, SGPGI, Sree
  Chitra, IPGMER (type / site), PGIMER, KMC, KIIT (too thin). Release r-97f8bbb7a90923b9. Q-462 0 · Q-463 0 · Q-464 min 6
  (VMMC 5, no item) · Q-465 18 · Q-466 $0.0013 · Q-468 60 → 62 · Q-469 0.
- **47 (built 16 Dec 2026; waits for its independent test):** photo fix first — POSITIVE rule (`commons.weak()`: a named
  campus subject in the title / own category; plants, people, events, boards, too-dark < 85 rejected); 1–75 + AIIMS + MMC
  re-picked outage-safe: 150 → 104 photos. Engineering 76–100 LIVE IN PREVIEW: 21 imported (Christ, Jain, Chitkara settled
  from UGC lines). Held RGIPT (INI: no type), Vel Tech (76-letter name), AU CoE (site timed out), SKCET (5 facts, withdrawn),
  PSG (retry: SSL refuses). Then CTO decisions (report §5): INI type (RGIPT imported), Vel Tech short name from its home page (imported),
  SKCET owner hold, 8 v1 pilot photos withdrawn (31b: 24), Wikidata P18/P373 photos (1–100: 114 → 123).
  Release r-ac9b8cc042af5d50. Q-455 0 · Q-456 0 · Q-457 min 6 · Q-458 23 · Q-459 $0 · Q-460 0 · Q-461 0.
  Held: #88 AU CoE, #68 PSG (retry after Phase 59), #100 SKCET (too thin), #47 SSN.
- **46 (built 15 Dec 2026; waits for its independent test):** Mandi fix first (landscape / other-place photo filter,
  1–50 + pilots re-picked: 105 → 107 photos, 50 rejected by the new reason); SSN held "no longer admits" (held_official.json).
  Engineering 51–75 LIVE IN PREVIEW: 24 imported (5 settled from official sources), held PSG (site SSL refuses; no list line).
  Release r-d01ac92ba3a5c05c. Q-448 0 · Q-449 0 · Q-450 min 6 · Q-451 24 · Q-452 $0 · Q-453 0 · Q-454 0. Full suite 565 + 1 fixed.
- **45 (independent test iteration_60: 11/12, Mandi bug fixed in 46):** engineering 26–50 LIVE IN PREVIEW: 24 imported (Amity via the
  Wikidata P131 city ↔ district match), held SSN (home page: no longer admits; no type line). Fixed: truthful "failed" status, > 60-letter
  short names, GENERIC_PLACE photo stop words, UGC-row own sites. Release r-9b78867b38f579ce; portrait ≥ 1080 px allowed (1–50 photos 101 → 101). Q-441 0 · Q-442 0 · Q-443 min 6 ·
  Q-444 24 · Q-445 $0 · Q-446 0 · Q-447 0. Report: phase45/report.md. batch_workflow.md has the standing rules.
- **44 (CLOSED: iteration_59, 16/16; built 14 Dec 2026; testing agent iteration_61 6/6; waits for its independent test):** engineering 1–25 LIVE IN
  PREVIEW: 25 imported (Jamia after the new "Central University" type), $0, no AI; SOA live with 5 sections = accepted exception. 11 bulk official
  types (UGC consolidated + deemed lists, `phase44/proof/types_bulk_44.py`). No new fee entries (SOA page undated).
  Compare reads Established from v3 (NIT Trichy 1964). Official-website chip solid on photos (contrast). Aliases srm / soa.
  Release r-df3e924430d503cd (scratch double-load 0 changes; NIT Trichy v1 Orion panorama withdrawn, record kept). iteration_58 bugs fixed (iteration_63): official site from
  sites_official.json (Wikidata P856 / UGC row) for 6 colleges, tightened photo picker, 27 colleges re-picked (76 photos). Q-434 0, Q-435 0, Q-436 min 5 (SOA, accepted) / median 8,
  Q-437 25, Q-438 $0, Q-439 0, Q-440 0. Report: phase44/report.md.
- **43c (CLOSED: iteration_57, 10/10):** speed gate +
  production data path. Release bundle `backend/data/colleges/release/` (manifest + sha256; `python -m
  features.colleges.release export|check|load`), loaded once in the background at server start (insert / live only up /
  never delete / sha mismatch = nothing). Production mode = managed MONGO_URL (or COLLEGES_MODE): test-* colleges 404 +
  out of the index; fixtures kept in preview. College error log `backend/logs/college_errors.log`. Colleges lazy-loaded
  (one chunk). Q-426 81 ms, Q-427 713 ms, Q-428 2 / 0, Q-429 2.5 MB, Q-430 −1.96 %, Q-431 0, Q-432 0. Batch workflow:
  colleges_program/batch_workflow.md. Report: phase43c/report.md.
- **43b (independently tested: iteration_56, 10/10, CLOSED):** the 5-college pilot LIVE IN PREVIEW: IIT
  Bombay, NIT Trichy, VIT Vellore, AIIMS New Delhi, Madras Medical College imported as new versions (all kept). Official
  types (`data/colleges/types_official.json`: VIT Deemed via UGC list, MMC Government via TN DME) and one official fee
  document per college (`data/colleges/fee_sources.json`), both re-verified by `research/official.py` (quotes in the
  document text). Q-418 0 unsourced, Q-419 0 failing tabs, Q-421 $0, Q-422 1193 ms (production export; dev server
  ~1.6 s), Q-423 1.84 KB, Q-425 0 non-pilot changes. Rollback + re-import proven on IIT Bombay. Report: phase43b/report.md.
- **43a (independently tested: iteration_54 + iteration_55, 6/6, CLOSED):** the free-facts engine,
  DRY RUNS ONLY. Lists: 24 of the 44 "needs match" settled on evidence (same city + Rank-data institute name), 6 new,
  14 kept with reasons. Wikidata extras (founder, motto, area, students, description, 6 alumni by sitelinks, fests/clubs),
  NIRF 2023–2025 in every category + % placed / research / consultancy, MCC PwD rows apart (AIIMS ND OBC 206, OBC-PwD
  31,622), photo variety picker, types from Wikidata P31 (else held "type unknown"), templates in `features/colleges/engine.py`,
  never-downgrade import (`keep_richer`) + `rollback --to 0`, batch mode `pocket <list> a-b [--dry]` (background,
  resumable, numbers-only report), "Official website" chip on every tab (tabs.ts + TabView Sources). No AI: $0.
  Group fees: none citable (education.gov.in refuses us; MCC has no fee list) → Fees = Not available + official site.
  Report: phase43a/report.md (numbers first, OPEN list at the end).
- **42c:** the two 200-lists, a numbers-only QA tool (qa.py), the pocket runner (`pocket <list> <n> [--dry]`, no AI, cost ledger), the shared official exam feed, search aliases, Colleges home at 400+, NIRF refresh hook and backup. Independent test: **iteration_53 (42b + 42c), 14/14, PHASE 42 COMPLETE.** The one-line `tabs.ts` change for the feed is accepted.
- **42b:** the research toolkit in backend/features/colleges/research/ (NIRF, Wikidata, Commons, rankdata, links, MCC, FEES.md / MCC.md), tested in iteration_53.
- **42a:** college.v3 format + checker, a single limits.json shared with the viewer, light cover `?cover=1` + lazy `/section/{key}`, rollback, test-v3 fixture. Independent test: iteration_52, 20/20.
- **41:** tab designs for all 12 sections (iteration_51, 19/19). **40:** Instagram-style college viewer `src/colleges/viewer/` (iteration_49/50; the tap-latency gate is deferred to Phase 43).
- **Earlier:** 39a/b (v2 format, cover, NEET mode), 37a–c (guest-first + gentle invites), 36a–c (diamond disc, Instagram rings, polish), and every earlier phase.

## 4. In progress right now
**Phase 60 (16 Dec 2026): figure + content engine, pilot Laws of Motion published (120 cards, all with figures). After the CTO
re-pass (cap $3.50, engine/repass.py: 322-file Commons pool via api.wikimedia.org incategory: + IDF ranking + chapter reuse):
free share 56.7 % ✓, pilot $3.4008, Q-565 (a) raw $205.28 / (b) steady state $102.6 ✗ (levers $63–84, not built).** See phase60/report.md. Engine: backend/features/witcards/engine/
(core: cache wc_harvest, robots/1 rps fetch, refusals wc_refusals, ledger wc_spend + caps; text: Haiku draft / GPT check;
figures: Commons via api.wikimedia.org (commons /w/api.php is robots-blocked), OpenStax figures robots-blocked, NROER timeout,
NASA, Google finder skipped, AI Nano Banana text-free; run.py CLI). Route /api/witcards/fig/{key}; app: figure plate + credit,
AI label chips, Power → Figure credits screen app/cards/credits/[id].tsx. Pilot ledger $2.9925 / $3 (cap hit; re-run = $0).
iteration_82 fix: NCERT tag on face + Power sheet; 3 weak figures + Rownia replaced (engine/fix60.py, per-card overrides in
wc_harvest "override:<chapter>"); tightened vision bar figures.BAR + judge() audit (10 of 16 free figures fail; 7 others still
live, awaiting decision); NCERT fixes s02-06 → 4.11, s02-11 → 4.8; pilot $3.5865 / $3.90; free share now 39 %.
Phase 61 cost lever (CTO): more sharing + Commons-first ($63 projected); cheaper image model = backup only.
**PHASE 61 (17 Dec, owner scored pilot 5/100; see phase61/report.md):**
- **A (done):** /cards/[id] restored to git 25762e7c. Important has its own route app/cards/important.tsx (Phase 59 deck; face =
  title + gist; More = full core). Stories (ChapterViewer + WitCardView bare) show card.figure in the pearl plate, plus a WORKED
  EXAMPLE band.
- **D (done):** core.BUCKETS + GLOBAL_CAP $100. Run(chapter, cap, bucket). Ledger: pilot $4.6847, p61 $0.6854, total $5.3701.
- **B:** text2.py (v3 brief, 12-word copy check), kit.py (Figure Kit v1, RDKit installed), bakeoff.py → phase61/bakeoff.md.
  NCERT site TLS-refused (not bypassed); grounding = OpenStax. Bake-off $/card: Haiku 0.0109, Gemini 3 Flash 0.0029,
  Sonnet 0.0227. Only Gemini fits the caps.
- Round 2 done (bakeoff2.md). Path (a) chosen; buckets rebalanced (physics 19, chemistry 15, maths 16, biology 30, reserve 11.36).
- **Gold chapter LIVE** (engine/gold.py, phase61/gold.json, gold_map.json): 118 v3 cards, 10 original ids kept, 110 pilot ids
  hidden and aliased (useMarks resolves). Figures: 118 unique Kit figures, 98 judged-alone pass, 20 concept.
- Ledger: p61 $3.5322 / 4.00, total $8.2168. Measured ≈ $0.0133 / card ⇒ ≈ $178 for 4 subjects (over $100), levers in report.
- Tests: test_phase61_kit (17), test_phase61_data (3), phase59/60 (10). Waiting for root's independent review.
**Fix 2 (CTO: quality beats free share; Q-567 is now a tracked number; cap $4.65), engine/fix60b.py + figures.judge_set
(judges the bar + JEE physics + fit to every card on the figure):**
- All 7 rejected free figures, Torque_at_angle, the Angle-of-Repose swap, the old vertical circle (tension up at the top) and
  the eaeefd sliding block are gone.
- 16 new text-free AI figures with NCERT app labels; labels normalised to NCERT notation (≤ 4 each).
- Builder physics review blocked 3 images (BUILDER_REJECT).
- run.py counts are now taken from the live cards (published 120, not 122).
- **Final: 120 cards / 38 figures (3.16 per figure), free share 19.2 % (23 cards, 5 free figures), ledger $4.6382 / $4.65.**
- Audit: 37/38 pass. 1 contested: walking s05-07, which the builder review says is correct. 27 loose-fit flags on 12 figures:
  the per-figure judge is unstable with card context.
- Phase 61: judge per card (~$0.07) and add ~8 setup figures (~$0.40).
- Overrides are in wc_harvest "override:jee-phy-11-laws-of-motion" (all 120 cards).

## 4-p59. Phase 59 note
**Phase 59 (16 Dec 2026): Wit Cards v2, DONE; see phase59/report.md (iteration_76 fixed, iteration_77 retest all pass).**
Card = CardFace (50 % figure / text; fit.ts keeps whole sentences ≤ 4 lines, rest in Power "More"); Deck.tsx Tinder deck
(RIGHT = next, LEFT = previous, 3 mounted, stable keys, commit at release); ⭐ Important (Balloon, role switch) on fav_cards +
subject-sheet row → /cards/important?subject=; PowerSheet.tsx; witcard.v2 checker (importer.check_figure / card_format).
Fit 160/160, swipe settle p50 233.5 ms / dropped p95 1, heap +0.6 MB, a11y 0, marks merge 0 lost / 0 dup. Owner score pending.
Next: Phase 60 (figure + content engine).

## 4-p58. Phase 58 note
**Phase 58 (16 Dec 2026): engineering v2 rollout 51–100 (47 colleges), done; see phase58/report.md, release r-ed197ab6d4b54287.**
Engineering v2 = 96 colleges (pilots + 1–100). Every segment cites the exact page of each chip; `site_facts reattribute <id>`
re-checks each fact against its own cited page (0 moved / 0 dropped over 4,633). Medical unchanged. Next: Phase 59 (Wit Cards v2).

## 4-p57. Phase 57 note
**Phase 57 (16 Dec 2026): engineering v2 rollout, positions 1–50 (44 colleges + the 5 pilots), done; see phase57/report.md,
release r-e98ebc0c8eb53cf8.** Batches via `python -m features.colleges.eng_v2_batch prep|run <n>|report <n>`, then
`python -m features.colleges.eng_v2 apply <ids>` (ids in `rollout` of templates/engineering_copy.json). 11 official sites
refuse whole (403 / TLS / robots / 404): Wikipedia only, recorded. Engineering 51–100 and medical unchanged.

## 4-p56. Phase 56 note
**Phase 56 (16 Dec 2026): engineering content v2, pilot of 5, done; see phase56/report.md, release r-dfd46d232fda65c1 (after the iteration_77 fixes).**
Engineering is UNFROZEN for content (owner). Pilots: iit-bombay, iit-delhi, nit-trichy, bits-pilani, vellore-institute-of-technology-vellore.
Recipe: `python -m features.colleges.research.site_facts run <id>` (official site <= 10 requests + Wikipedia, Flash extraction
into a fixed schema, verifier, ledger) -> `python -m features.colleges.eng_v2 apply <id>` (code templates from
data/colleges/templates/engineering_copy.json; pilots list lives there). Pilot pages: segment cards + Facilities grid,
type chip + 3 stat chips, in-place reading, JoSAA rows -> Rank Cut off with college + branch + category. Everything else unchanged.
Owner rating (Q-542) pending. Next: owner decides on rolling v2 out past the pilot.

## 4-p55. Phase 55 note
**Phase 55 (16 Dec 2026, OWNER ORDER): ALL college photos removed, done; see phase55/report.md, release r-bca436449d2f572a.**
One switch `backend/features/colleges/photos.py` (OFF = True): API has no picture refs, Campus story hidden, image route 404,
release/loader can never bring pictures back, disk cache 0, pocket photo / Openverse / vision / representative steps off.
Storage objects under `witcards/colleges/` remain (the storage API has no delete); they are unreferenced and never fetched.
Engineering is UNFROZEN for content (owner, Phase 56). Next: Phase 56 engineering content v2 pilot of 5 (phase56/requirement.md).

## 4-older. In progress (before Phase 55)
Nothing is running. **Phase 49 CLOSED (iteration_63, 15/15); 49b (slim shared shell for Lighthouse) DEFERRED by the CTO.**
**Phase 50 (medical presentable + in-place reading + NEET Cut off / College world in Rank) is built; it waits for root**
(report: phase50/report.md; release r-fa20e8ffff829376). Key files: NEET dataset `backend/data/colleges/neet/mcc_2025.json`
(build: `python -m features.colleges.research.neet_build` after `mcc_tables.table_rows` raw extraction; verify:
`phase50/proof/neet_verify_50.py`), the ONE template file `backend/data/colleges/templates/medical_copy.json` (every
medical sentence; `features/colleges/medical_present.py` fills it), Rank NEET `features/rank/neet.py` +
`frontend/src/jl/rank/Neet.tsx` / `neetApi.ts`, in-place reading `frontend/src/colleges/medical/InPlace.tsx`.
Saved checks made stale by design: rank-neet-soon, p28-placeholders-layout-340, p39b-neet-medical-dream.
Fast mode (Phase 49): `exps://witcards-jee--7dwx0gi8.preview.emergentagent.com/api/fast` (Expo Go, preview only).
Engineering is FROZEN (owner). Medical holds (CMC, SGPGI, Sree Chitra, IPGMER, PGIMER, KMC, KIIT) revisit in Phase 51.
Next free ids: after Phase 50 docs (REQ-1177, JRN-660, Q-495). Next independent report: iteration_64.json.

The Phase 42 hand-over text below is kept for history.
Phase 42 was complete at that point; the builder (`mobile_dev`) had finished.

**CTO decisions that were passed to the builder in Phase 43a (done there):**
- **MCC PwD rows:** show category closing ranks for non-PwD candidates only, and show PwD as separate rows (e.g. "OBC-PwD"), the way MCC publishes horizontal PwD reservation. This avoids misleading figures like AIIMS New Delhi's OBC closing rank of 31,622, which was set by a PwD candidate. Document it in research/MCC.md.
- **Commons photo pick:** prefer variety (different places and buildings, no near-duplicates, max 1 photo per sub-place such as a Research Park).
- **Next free test report:** /app/e1_test_reports/iteration_54.json (still free after 43a).

(The old section-4 text follows, kept for history.)
## 4-old. In progress (superseded)
**Phase 42c**, done by `mobile_dev`:
- **Done:** pockets 16–18 (lists in backend/data/colleges/lists/: engineering_top200 with 44 "needs match", medical_top200), 21 (NIRF refresh hook), 23 (search with aliases), 24 (Colleges home at 400+) and the backup half of 25.
- **Open:** 19 (QA sheet: now numbers-only, no images for agents), 20 (pocket runner → becomes the free-facts engine entry), 22 (shared official exam Updates feed) and the 25 regression.
- **Handoff:** the OPEN section of /app/memory/product/phase42/report_42c.md. The builder's context runs out often, so start a fresh `mobile_dev` with a self-contained brief and point it at the handoff files.

## 5. Next steps, in order
1. Finish 42c, then run one independent e2e test for 42b + 42c (backend lane + a small UI smoke check).
2. **Resolve the 44 "needs match" engineering entries** with evidence (city, NIRF id, Rank-data ids). Never merge on a guess.
3. **Phase 43 = Free-facts engine + 5-college pilot + speed gate + production data path.** See /app/memory/product/colleges_program/cost_plan.md, top section "OWNER DECISIONS", which overrides the rest.
   - No AI writing and no website crawl: only the famous bits plus official-website links.
   - AI is a last resort only, capped at $0.50 per college with a cost ledger.
   - **Pilot:** IIT Bombay, NIT Trichy, VIT, AIIMS New Delhi and a state government medical college.
   - **Speed gate:** tap ≤ 100 ms p95 on the production export using the shared harness, plus a real-Android check by the owner.
   - **Production data path:** colleges reach production on deploy, idempotent, and test fixtures never ship.
4. **Liquid Glass 38a → 38c** (docs ready: phase38/plan.md, phase38a/requirement.md and journeys.md). It can run while college batches run on the server.
5. **Phases 44–59:** 16 background batches of 25 colleges, ordered engineering 1–100 → medical 1–100 → engineering 101–200 → medical 101–200. The plan is in /app/memory/product/colleges_program/plan.md. Test 5 random colleges after each batch.
6. **Later:** Play Store essentials, the Mission tab, the owner page, a real-device pass, a final security review and removing /design-lab. NEET Rank and new JEELIVE cards wait on the owner's data.

## 6. Owner decisions to remember (latest)
- **Colleges:** we build the top 200 engineering and top 200 medical colleges ourselves (the owner said the format is "too tough" for other AI). Lists follow NIRF 2025; NIRF 2026 is delayed.
- **Cost plan:** free facts only, no AI writing, no crawl, background batches, a $0.50/college cap if AI is ever needed, and no owner screenshot sheets.
- **Spark idea, not approved yet:** an "IIT Bombay in 60 seconds" share card.

## Phase 51 (15 Dec 2026): PARTLY DONE, see phase51/report.md
Done: a (hero overlap, apostrophes, live-NEET saved checks), f (medical Updates: NTA + MCC + state counselling, only for MCC-tied
colleges with their own section), h (CMC Vellore + IPGMER imported via the NMC seat matrix type; SGPGI, Sree Chitra, PGIMER, KMC,
KIIT still held), i (speed table, one environment: cold 1,106 ✗), j (checks), k. Release r-a725029604a39f94.
NOT done: b photo slots, c Openverse, d representative images, e official fees (mcc.nic.in returns 403 to the server), g hostel /
campus life. Rule: no memory-heavy jobs; PDFs page by page, nice, ≤ 3 browsers.

## Phase 51 continued (15 Dec 2026): pockets b, c, d, e, g done as far as sources allow, see phase51/report.md
Slots (vision enum, Commons only; Openverse blocked by robots.txt), the one-time representative set (12 images, $1.608,
Hostel / Campus life only, badged), official fees for 3 more colleges (verifier `medical_fees check`), Hostel life + Campus
life for every live medical college, instant hero from the index row, medical city = state dedupe.
Misses: Q-495 15 % (Must 50), Q-497 25 % (Must 60), Q-499 median 9 (Must 10). Open owner call: Openverse API vs robots.txt.

## Phase 52 (done, awaiting root)
- Report: phase52/report.md. Release r-ff6471056c4418d5. 42 live medical colleges (22 new from 26–50; held 41 Kolkata, 44 GCRI, 49 Chettinad).
- New photo rule + `medical_photos recheck` (withdraw-only, outage-safe); non-MCC Updates via `own_admissions` + state links in templates/medical_copy.json.

## Phase 53 (done, awaiting root)
- Report: phase53/report.md. Release r-245eadda84379403. 63 live medical (21 new from 51–75; held 62 dup, 65 Kolkata, 66 ABVIMS short name, 67 dup).
- Gazetteer photo city rule (research/gazetteer.py, data/colleges/gazetteer_in.json) + shared-name/category rule; medical search city_alt + initials; NMC seats (data/colleges/neet/nmc_seats.json, batch only).

## Phase 54 (done, the last medical batch; STOP for the owner)
- Report: phase54/report.md; summary of all 100: colleges_program/medical_100_summary.md. Release r-fb8a2a200968ecba. 90/100 medical live; held 2, 5, 17, 24, 44, 62, 65, 66, 67, 83.
- Held-sweep lifts recorded as kind 'lifted' in held_official.json (pocket skips lifted holds). Engineering PSG/Anna: dry run only.

## Final (medical polish done; STOPPED for the owner)
- Final release r-11f99b0612e41119. Seats: one count/label (main quota incl. PwD, 'AIQ seats (MCC R1)'); medical loading skeleton; rail 'NIRF '25 #n'; NEET header counts live non-test colleges. Next work needs an owner decision.

## Phase 61 fix pocket (after iteration_86) — status
LoM gold chapter re-published: 118 cards, VERIFY pass on all (4 corrected), NCERT tags by code, 118 unique real diagrams (114 judge-pass, 4 builder-over-judge: lom-04, lom-06, v3-046, v3-104), 0 concept flows. New: engine/verify.py, engine/governor.py, engine/fix61figs.py (hand specs on Kit templates), gold.py --lean / --measure. Stories figure keyed (no stale flash). Tests: test_phase61_kit (25), test_phase61_data (6). p61 $4.41 / $4.50; total $9.09. Open CTO decisions: (1) the 4 judge-disputed figures, (2) rollout cost: $0.0136/card lean incl. verify → floor 80 needs ~$0.0098 (drop separate Haiku check) + bucket rebalance (report.md "Fix pocket").

## Phase 61 iteration_87 fixes + Phase 62 start (Dec 2026)
- LoM fixes (reserve, $0.02): traps v3-050/063/060, Unicode titles v3-076/077, v3-019 → 4.7, v3-045 hidden + aliased to v3-052 (root), 13 figures re-drawn (movable_pulley template for v3-106; v3-050 direction per example; lom-08 a down; mg on lom-07/v3-078/v3-105; coin mg). Live 117, 0 collisions, 0 gate hits (test_live_chapter_passes_every_code_gate).
- Code gates (all in pipeline): kit.collisions (labels vs labels/lines/arrows/bodies/hatching, used in gold._store_fig), kit.card_figure_problems += FBD needs mg + accel direction vs example, gold.rules += trap required / no LaTeX in titles, verify prompt checks figure arrows vs example + section fit, verify.dupe_candidates + dupe_judge (Haiku) drops near duplicates.
- CTO cost decisions: no separate Haiku check in lean mode; verify.quality_governor (15 % Haiku spot-check, full check if > 1 flagged). Gemini thinking calibrated (calibrate_thinking.py): extra_body generationConfig.thinkingConfig.thinkingBudget=1024 keeps all 3 sensitivity flags at 35 % less cost → phase61/thinking.json, used by verify.gem_params. Buckets: P 22 / C 16.5 / M 19.6 / B 25.1 / reserve 7.66; governor.topup_plan gives leftovers to Biology first.
- Figure Kit physics families: engine/kit_physics.py (circuit loop/wheatstone/potentiometer, optics lenses/mirrors/prism, wave sine/standing/superposition/wavefront, field charges/wire/solenoid, pv cycles, modern photoelectric/decay/decay_chain) + tests/test_phase61_kit_physics.py (10 geometry tests).
- Phase 62 rollout: engine/rollout.py (sets gold.* per chapter, section_map NCERT sections ↔ subtopics, governor card count, ids wc-phy{11|12}-{initials}-v3-NNN, exams JEE+NEET → links). Batch 1 running: units-and-measurement first (log /tmp/p62_uam.log, results phase62/batches.json + phase62/<chapter>.json); then motion-in-a-straight-line, current-electricity. Report to root after batch 1 (cards, $/card, gate counts, figure mix, projection).
- Batch 1 status (paused, awaiting root go): Units and Measurement hit its $1.66 chapter cap before figures (nothing imported). Causes + fixes: figure-as-string crash guard, plan frozen per chapter (phase62/plans.json, Units = 82), verify batch 6 / max_tokens 16000 / no single re-verifies in lean, thinking_level "medium" (phase61/thinking.json; thinkingBudget is not honoured by the proxy), drafts require trap + plain title. Physics spent $1.82 / $22; total $10.94. Asked root: resume Units (~$0.6-0.8), and one of (a) medium thinking for drafts, (b) +$3-4 Physics from reserve, (c) floor 70 for small chapters.
- Units and Measurement IMPORTED (58 live, ids wc-phy11-uam-v3-NNN, exams JEE+NEET), chapter ledger $2.39 (clean ≈ $0.021/card). Batch 1 PAUSED by the waste guard (3.2× estimate); MISL and Current Electricity not started. Root asked for cost options (drop field fixes, narrower verify, numeric-only quality governor, Gemini 2.5 Flash drafts bake-off, fewer cards) and a decision on Units' 58 cards (keep vs hide until a top-up to 70). Physics $2.68/22, total $11.80/100.

## Phase 62-UI (Important blood-red)
- Colours in `src/witcards/Balloon.tsx`: `BLOOD` (base #8A0B12, light #C3141F, deep #5C0509, navy heading #E0303B), `bloodInk(scheme)`, `BloodGloss` (vertical light→base→deep + 18 % white top highlight). Uses the existing expo-linear-gradient + reanimated (no new deps).
- Subject screen (`SubjectScreen.tsx`, `ImportantTab`): `subject-important-open` is glossy blood red, white text/star; a soft white ray (`important-tab-ray`) swings first diagonal → second and back on the tab centre (2.4 s each way, 0.6 s rest, inOut cubic, reanimated UI thread, clipped to the 16 pt rounded tab); still on the first diagonal with Reduce Motion (`useReducedMotion`). Same testIDs + label.
- Important deck (`app/cards/important.tsx`): segmented Physics · Chemistry · Maths · Biology tabs (`important-seg-<subjectId>`, `-count`) with saved counts (exact for opened subjects, else by card-id prefix wc-phy/wc-chem/wc-math/wc-bio|bot|zoo); `router.setParams({subject})` switches in place (load guarded against quick switches, deck resets to card 1); glossy sliding line `important-seg-line` (width = label, 280 ms; instant with Reduce Motion). Empty state keeps its line + blood-red `important-empty-open` → `/subject/<id>`.
- `CardFace.tsx` (used only by Important): blood-red hairline frame, glossy 5 px left ribbon `important-card-border` (top card only), blood-red title. `PowerSheet.tsx`: local `Section` (same band as WitCardView's `Labelled`, which is untouched) with blood-red headings; Source is now a red "Source" heading + NCERT line. Deck.tsx untouched (swipe right = next, left = previous verified).
- Contrast: white on #8A0B12 9.8:1; #8A0B12 on light surface 8.6:1; #E0303B on navy surface #141B45 ≈ 3.7:1 (passes large-text 3:1 for the card title, below Q-591's 4.5 for the 11 pt Power headings / seg labels; swap BLOOD.navy to #F24B55 for ≈ 4.7:1 if root wants Q-591 strict).
- Chapter Stories, useMarks, other screens unchanged.
- Follow-up: BLOOD.navy → #F24B55 (4.65:1 on navy #141B45; light #8A0B12 stays 8.6:1); Important tabs follow the exam (JEE Physics · Chemistry · Maths, NEET Physics · Chemistry · Biology; a ?subject= outside the exam falls back to Physics); Biology count prefix is wc-bio only (wc-bot / wc-zoo guesses dropped, none in code/data).

## Phase 63a (Liquid Glass foundation)
- New design system `frontend/src/glass/liquid/`: `flags.ts` (iOS 26 native glass check, blur capability, Reduce Transparency store, dev flag `?glass=noblur|solid|auto` on web → localStorage `witcards.dev.glass`, `setLiquidDevFlag()` on phones), `Material.tsx` (`LiquidMaterial`: GlassView on iOS 26+ · expo-blur elsewhere on iOS · Android 12+ expo-blur `dimezisBlurViewSdk31Plus` reading the focused tab screen through `LiquidTarget`/`LiquidTargetProvider` · web `backdrop-filter: blur() saturate(1.8)`; plus tint, sheen, bottom caustic, 1 px inner rim, `Specular` top-edge line, outer hairline, drop shadow; fallback translucent tint; Reduce Transparency solid), `Droplet.tsx` (`useDroplet` lead/trail springs = stretch-and-settle, capped 1.42×; Reduce Motion = jump + 180 ms fade with ReduceMotion.Never; `DropletLens`, `pearl` variant), `Press.tsx` (`useLiquidPress` squish 0.96 + `PressGlow` radial glow under the finger; Reduce Motion = dim fade).
- Tokens in `src/theme.ts`: `liquid` (light / navy / classic dark), `liquidOf(colors)`, `liquidRadius`, `liquidBlur`.
- Upgraded (same props + testIDs): `GlassSurface` (live material, `busy` = denser tint/shadow over scrolling content), `Lens` (= DropletLens), `Segmented` (Track + droplet + label refraction glow on dark), `RoundButton`, `GlassPill`, `PressScale` (0.97 squish + glow when its style has a borderRadius), `GlassCard` (no live blur in lists any more, specular edge, solid under Reduce Transparency), `GlassTabBar` (busy glass pill, droplet lens, per-tab press, Phoenix in a glass droplet ring + specular cap, disc unchanged), `WaterSwitch` (pearl droplet slides), `GlossyToggle` (liquid knob), `GlassStepper`, `GlassSearch`, `TagChip`. `app/(tabs)/_layout.tsx` wraps tabs in `LiquidTargetProvider` + `screenLayout` → `LiquidTarget` (no-op off Android).
- Exempt (unchanged look/press): classic-dark palette screens (Rank, Rapid Fire: JEELIVE look) and story viewers (`/chapter-stories`, `/stories`) keep the old PressScale 0.98 / no glow; RoundButton/TagChip keep the old fill on classic dark. Important blood-red tab untouched.
- New testIDs: `tab-bar-lens`, `<segmented testID>-lens`, `<WaterSwitch testID>-lens`.
- Bundle (web export, all JS): 4,184,281 → 4,199,768 B (+0.37 %; gzip +0.43 %). Shots: `memory/product/phase63/shots/63a/{before,after,fallback}`.
- Not verified on device: iOS 26 GlassView, Android dimezis blur target (web + code paths only).

## Phase 63a-WOW + 63b (Liquid Glass made visible; Wit Cards)
- Aurora: navy orbs violet #8E5CFF / cyan #1FC8E8 / magenta #E2449E at 0.46; light pastel lilac / aqua / pink at 0.9 (existing Backdrop drift, frozen under Reduce Motion). Classic dark (Rank / Rapid Fire) unchanged.
- Material: clearer tint (bar 0.24–0.40), brighter rim, refraction band, thick `SpecArc` top arc, one-shot `Sweep` (750 ms, off under RM / RT / Smooth decor off) on the tab bar, segmented tracks and water sheets.
- DropletLens is convex: thin rainbow edge, top-left caustic, bottom-right inner shadow; `deep` (navy body) for the Important tabs so the red label keeps ~4.5:1. Selected labels/icons magnified 1.07–1.08 (Segmented, tab bar, Class switch).
- Phoenix = glass marble (cap, highlight dot, rim, lower glow). Story rings on Home = droplets (`RingGloss`). GlassCard rows/tiles: refraction band + top arc (no live blur).
- 63b: ImportantTab gets a specular arc + lower caustic (ray untouched); Important seg tabs glass + droplet lens (`important-seg-lens`) + red line; Power sheet frosted (live sheet material, 0.8 veil, top arc, droplet grabber, sections on solid panels); Chapter Stories: only pause/close become glass droplets and filled progress bars glow (card pages, layout, taps unchanged); Balloon (stars/save) droplet press.
- Shots: memory/product/phase63/shots/63b/{before,after}. Bundle all-JS 4,199,768 → 4,206,949 B (+0.17 %; +0.54 % vs pre-63a).
- Not done: topic chip and power button in Chapter Stories (left as is to keep the tap-reliability layout), tilt specular (skipped).

## Phase 63d (living liquid)
- `src/glass/liquid/LiquidOrb.tsx` (exported from `@/src/glass/liquid`): glass sphere (radial body, top-left specular arc + glint, rim, bottom inner shadow, coloured light spill) with liquid clipped inside. Two wave layers = static period-S SVG paths (16 pts/period, built once) scrolled by transforms (front left, back right ×2) while the level sloshes ±4 % in opposition; 3–5 rising bubbles (sparks for Physics), a splash droplet every 6–9 s (per-orb offset), `surge` counter → splash up + spring settle (~600 ms). Props: size, tone (ruby/cyan/emerald/violet/gold) or color pair, level, speed, phase, bubbles, sparks, paused, surge. UI thread only; path-`d` animation was dropped because Reanimated does not push `d` to the DOM on web.
- Pauses: `paused` prop, AppState background (shared store), Reduce Motion (useMotion().animate). Home tiles pass `paused={!useIsFocused()}`, the Quiz orb `paused={!barInView}`. Off-screen pause NOT implemented (tiles sit above the fold).
- Quiz: the DiamondKey disc is replaced by a ruby portal orb (`tab-quiz-orb`, aura glow) inside the glass ring; press-in bumps `surge`, navigation unchanged. Phoenix glyph not kept.
- Explore tiles (`ExploreGrid.tsx`): `home-tile-<id>-orb` LiquidOrb (Physics cyan+sparks, Chemistry emerald 5 bubbles, Maths violet, Colleges gold; level 0.56, icon floats low in the liquid with a shade copy). GlassMedallion kept as fallback for unknown ids.
- Shots `memory/product/phase63/shots/63d/` (home dark/light, 3 frames per orb set, surge). Bundle 4,206,949 → 4,215,904 B (+0.21 %).

## Phase 63c (remaining screens)
- New `GlossOverlay` (src/glass/liquid/Material.tsx): droplet gloss over an existing surface (sheen, refraction band, bottom caustic, top arc, specular; none under Reduce Transparency).
- Colleges: search field = LiquidMaterial (fill glassTop), filter/section `Chip` (src/colleges/parts.tsx) = clear glass, selected = glossy brand droplet; CollegePage tiles/pills get a style-only glass edge (`GLOSS` boxShadow, no extra views in rows); viewer panels (TabView.tsx panel/band/endCard/row/tile/rank/cta2, Segments.tsx card/tile/chip) get `GLASS_EDGE`; facts panels and source links unchanged (solid). No images added.
- Me: header SheetButtons (water.tsx) get GlossOverlay; groups/pickers already 63a/b.
- Auth/PIN (src/account/ui.tsx, src/kit/PinBoxes.tsx): Field = glass material + stronger focus glow (outer + inner), PrimaryButton = glossy droplet (GlossOverlay strong), Card = LiquidMaterial, PIN boxes glossy. ErrorLine untouched.
- Home: LiquidOrb `autoPause` (measureInWindow every 500 ms) pauses tile orbs scrolled off screen; Quiz portal aura doubled (inner + wide ruby glow).
- Rapid Fire / Rank untouched: pixel diff before→after Rank home 0.00 %, RF lobby 0.13 % (same live-header box as the 0.03–0.11 % before-vs-before noise).
- Bundle 4,215,904 → 4,218,515 B (+0.06 %). Shots: memory/product/phase63/shots/63c/{before,after}.

## Phase 63e (owner's tab reference)
- `DomeLens` (src/glass/liquid/Droplet.tsx): the clear convex water-droplet dome. It has a shadow beneath it, a rim that brightens towards the edge, cyan and magenta edge fringing, a top-left specular arc and glint, and a blue bottom caustic. `onDeep` keeps it clear on deep sheets; under Reduce Transparency it is solid. It is used by `Segmented` (bulges 5 pt above and below the track) and `WaterSwitch` (subject Class 11/12). Selected labels are magnified 1.1×.
- `Track(segments)`: a raised frosted bar. Lighter top face, darker bottom bevel, bright top line, dark hairline outline and bright seams between the segments. WaterSwitch draws the same bar on the water sheet.
- ImportantTab: a red gel top highlight (`importantGel`) and a stronger red glow. The ray and testIDs are untouched.
- Navy aurora orbOpacity 0.56. GlassCard: crisp specular top edge (`liquid.spec`) and a full-strength refraction band.
- AI figure credit is now "Illustration: AI-generated for Wit Cards" (CardFace, WitCardView, PowerSheet). The credits page note now reads "AI illustrations made for Wit Cards; labels added by Wit Cards".
- Bundle 4,218,515 → 4,222,766 B (+0.10 %). Shots: memory/product/phase63/shots/63e (incl. side_by_side_reference_vs_app.jpg).

## Phase 73a (icon, splash, first-open hand-off)
- Icons:
  - Generated by memory/product/phase73a/tools/gen_icons.py from the approved master.
  - icon.png 1024 is opaque. adaptive-icon/bg/mono are wired in app.json. The web favicon, PWA 192/512 (maskable) and manifest live in frontend/public.
- Splash: expo-splash-screen uses adaptive-icon.png at imageWidth 288 on #0B1036 (light and dark). Web: public/index.html paints the navy body and the #boot-splash orb before any JS.
- Hand-off: src/boot/BootSplash.tsx (last child of ThemedRoot).
  - The orb settles into the Quiz portal in ≤ 600 ms. Reduce Motion gives a plain fade.
  - pointerEvents none; once per launch. On the web it waits for home-screen + tab-quiz-orb (lazy routes).
  - Keep those testIDs, and keep PORTAL_LIFT = 29 in sync with GlassTabBar.
- New assets total 398,011 B. Cold start to interactive Home: +5 ms (noise).
- /app disk is at 97 % (df ≫ du). Watch .metro-cache. Report: memory/product/phase73a/report.md.
- 73a fix (it107): the hand-off starts on Home's first render (a MutationObserver sets the DOM transitions directly). Settle 460 ms, Reduce Motion 260 ms. Splash gone about 478 ms after Home (277 ms under Reduce Motion).

## Phase 76 (live glass key-fact faces)
- `src/keyfact/`:
  - `KeyFactFace.tsx` is the panel. It takes Home orb families: phy cyan, chem emerald, math violet, bio leaf lime. It uses the app look via usePrefs, even inside Stories' pinned dark palette.
  - It has pointerEvents none and one 560 ms sheen, with none under Reduce Motion.
  - `fit.ts`: `faceSpec()` validates; `fitFace()` is a synchronous fit with floors of term 18 and gist/chip 13 and a compact second layout. Past the floors it returns null and the caller shows the old image. A runtime onLayout guard covers native layouts.
  - `widths.ts` is generated by `memory/product/phase76/tools/widths.mjs`. Re-run it if specs gain new characters.
- Wired in WitCardView `FigurePlate` (Chapter Stories, same plate box) and CardFace `DeckFace` (Important, the image's 3:2 box). Face images are no longer prefetched (ChapterViewer, important.tsx).
- SlideCard draws a face only if a ring slide carries `figure`. `/api/stories/ring/{id}` sends none today; that needs a backend change if wanted.
- **v2 (anti-duplication):**
  - **Panel:** it never shows the term (every surface shows the title). Label from `chip_kind`, then the chip as hero, or the gist as takeaway.
  - **Strip instead of a panel:** a gist face in the Important deck, and any chip that repeats the card's typeset formula (`repeatsFormula`, reading the SVG glyph code points). The deck gives strip cards hero title/gist sizes (`fitCard(..., hero)`).
  - **Superscripts:** caret exponents render as superscripts (`chipParts`).
  - **Term:** `withTerm` brings the term back, for a future surface with no title.
- `/face-lab?w=&cards=<chapter>~<id>,…` is a dev-only gallery. Checks: `phase76/tools/gallery_check.mjs` over all live specs (0 fallbacks / 0 overflows at 340 and 430 on Stories + deck). Report: `phase76/report.md`.

## Phase 94a (Match setup, behind a flag)
- **Routes:** `app/match/index.tsx` (setup) and `play.tsx` (placeholder: params + the lab's empty Board).
- **Gate:** `src/match/ui/setup/gate.tsx` opens the routes on `DEV_ROUTES` (the /design-lab gate, never in production) or the stored flag `match.enabled` (off by default). Anything else redirects Home.
- **Levels:** `src/match/state/levels.ts` (`match.levels.v1`, `{id: {level, at}}`, `setLevelSync` / `syncLevels` seam). Use only this module for remembered levels.
- **Setup UI:** `src/match/ui/setup/*`. One glass card per class and no blur in the list; the dock is the one live-blur surface. Report: `phase94/report.md`.

## Content lanes: supervisor and holds (root, 20 Dec 2026, after the 11:11 container restart)
- The JEE fills (`wc_jeefill`, `wc_jeefillm`), the kit-first figure lane (`wc_vrepass` = `engine/vrqueue.py`, queue
  `memory/product/phase74/vrepass_queue.json`) and `wc_postgate` are supervisor programs in `/etc/supervisor/conf.d/witcards_lanes.conf`
  with `autostart=true`: they come back by themselves after a container / supervisor restart. Never start a lane by hand with
  `setsid` next to its supervisor program (two copies = duplicate drafting; 20 Dec: ~$0.3, 0 damage).
- **RULE: any edit to `/etc/supervisor/conf.d/*` is a LIVE action** - supervisor picks the file up by itself (20 Dec, 12:29:21, no
  reread/update was run). Order: 1) write `/app/backend/data/lane_hold/<lane>` for every affected lane; 2) wait for
  "HELD at checkpoint (exit 76)" in `/app/backend/data/witcards_watchdog.log` (supervisorctl shows EXITED); 3) edit; 4) verify
  (`supervisorctl status`, `ps`, the lane's heartbeat in `data/lane_heartbeat/`); 5) remove the hold files and
  `supervisorctl start <program>`. Never reload supervisor under live lanes; tell root first if a reload is ever needed.
- Holds: the watchdog reads `lane_hold/<name>` at start (a held lane stays down across restarts) and passes `WC_LANE=<name>` to the
  lane, which checks it at every batch / chapter boundary and exits 76 (state saved). Exit 75 = restart for changed engine code.
  3 identical crashes in a row = the watchdog gives up (heartbeat `gave-up`). Disk guard 400 MB pause / 800 MB resume. Scratch
  `TMPDIR=/tmp/witcards`.
- Proof (20 Dec): a scratch supervisord with the exact `[program:wc_jeefill]` section - boot with hold = stays HELD; boot without =
  autostart + DEPTH-RESUME from the checkpoint; kill -9 of supervisord + lane, then boot = resumes again; a `crashtest` lane gave up
  after 3 identical crashes.

## Phase 75 (owner's ruby logo)
- The splash is now the owner's gold-glow art, built in layers: flat #FBC28D, then the glow plate (covers the screen), then the caption, then the ruby word (303 dp, centred).
  - Phones: native splash = word on #FBC28D (Android imageWidth 180, iOS 303); BootSplash blooms into the glow art.
  - Web: public/index.html #boot-splash uses the identical layout.
- Hand-off: on Home the word glides into the header wordmark (src/boot/handoff.ts shares the header's rect and hides the header word until it lands). Chooser / deep link: 400 ms fade. Reduce Motion: 300 ms. The web landmark is home-screen + home-logo.
- src/brand/RubyWordmark.tsx: the cut-out word.
  - Used by HomeHeader (home-logo), choose.tsx (chooser-logo / chooser-wordmark) and AuthShell `brand` (entry, forgot-pin, recovery-code).
  - Web uses public/brand copies (RN-web picked the 1x asset).
- Asset pipeline: memory/product/phase75/tools (matting). The red-orb icons are byte-identical. Report: memory/product/phase75/report.md.
- Polish (75p): tools/2b_polish_matte.py tightens the c-a-r-d-to-swoosh band and decontaminates edge spill; tools/3c_polish_export.py re-exports only the 8 wordmark files (same box, same sizes). Run order: 1, 2, 2b, 3c (3/3b/4 only for the plate/caption). Proof: phase75/shots/polish/.
