# HANDOFF: read this first (for a forked / new orchestrator session) — 14 Dec 2026

## 1. What this is
**Wit Cards** is an independent, premium JEE / NEET study app based on the mechanics of the owner's earlier JEELIVE app. It has its own FastAPI + MongoDB backend, accounts and data.
- **Stack:** Expo / React Native in **/app/frontend** (yes, the Expo app lives there); backend in /app/backend.
- **Builder agent:** `mobile_dev` (Expo). The tester is `e2e_tester`.
- **Preview:** https://witcards-jee--7dwx0gi8.preview.emergentagent.com (env_slug `rapid-rank--8vhe42xh`). Production (deployed before Phase 36): https://rapid-rank.emergent.host.
- **Master scope:** /app/memory/product/overview.md. Each phase has its own phaseNN/requirement.md, journeys.md and report.md.
- **Next free ids:** REQ-1034, JRN-571, Q-410. The next independent test report is /app/e1_test_reports/iteration_54.json (never overwrite older ones).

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
- **42c:** the two 200-lists, a numbers-only QA tool (qa.py), the pocket runner (`pocket <list> <n> [--dry]`, no AI, cost ledger), the shared official exam feed, search aliases, Colleges home at 400+, NIRF refresh hook and backup. Independent test: **iteration_53 (42b + 42c), 14/14, PHASE 42 COMPLETE.** The one-line `tabs.ts` change for the feed is accepted.
- **42b:** the research toolkit in backend/features/colleges/research/ (NIRF, Wikidata, Commons, rankdata, links, MCC, FEES.md / MCC.md), tested in iteration_53.
- **42a:** college.v3 format + checker, a single limits.json shared with the viewer, light cover `?cover=1` + lazy `/section/{key}`, rollback, test-v3 fixture. Independent test: iteration_52, 20/20.
- **41:** tab designs for all 12 sections (iteration_51, 19/19). **40:** Instagram-style college viewer `src/colleges/viewer/` (iteration_49/50; the tap-latency gate is deferred to Phase 43).
- **Earlier:** 39a/b (v2 format, cover, NEET mode), 37a–c (guest-first + gentle invites), 36a–c (diamond disc, Instagram rings, polish), and every earlier phase.

## 4. In progress right now
Nothing is running. **Phase 42 is complete; this is a clean fork point.** The builder (`mobile_dev`) has finished. Start Phase 43 with a fresh, self-contained brief that points at this file and phase42/report_42c.md ("OPEN" section).

**CTO decisions waiting to be passed to the builder in Phase 43:**
- **MCC PwD rows:** show category closing ranks for non-PwD candidates only, and show PwD as separate rows (e.g. "OBC-PwD"), the way MCC publishes horizontal PwD reservation. This avoids misleading figures like AIIMS New Delhi's OBC closing rank of 31,622, which was set by a PwD candidate. Document it in research/MCC.md.
- **Commons photo pick:** prefer variety (different places and buildings, no near-duplicates, max 1 photo per sub-place such as a Research Park).
- **Next free test report:** /app/e1_test_reports/iteration_54.json.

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
