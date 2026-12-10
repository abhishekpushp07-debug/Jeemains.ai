# Partner app plan (plan.md, 10 Dec 2026): progress

Owner approved ("trust you, you are my CTO... do not stop"). Pockets, in order:

- [x] A. Live data feed: backend/partner_feed.py (+ server.py wiring, health_panel job label), tests/test_partner_feed.py 5/5.
      Off until the owner switches it on (partner_settings _id "feed"). Datasets: rf_cards, rf_chapters, rf_daily, rf_rules, rank_tables, assets.
      Assets now include frontend/assets/website-2026-10-26 (fonts, licences, design tokens): 173 files.
      rf_rules labels fixed: diamond_milestones = correct_in_a_row (gamify.phoenix), rush_tiers = diamonds_today (gamify.rush_of).
- [x] B. Data package: backend/partner_package.py (zip: data JSON + CSV, assets, manifest with sha256), owner 7-day link (owner_downloads ARTIFACTS).
- [x] C. Owner "Partner app" panel: backend/partner_panel.py, /api/owner/partner (same owner cookie as /api/owner/health). tests 5/5.
- [x] D. Shared students (both directions, switched off): integration_expert first (auth). backend/partner_share.py, jl_proxy hook, tests 3/3.
      Nothing deleted: wrong tries are marked cleared (no delete_many), no expiry indexes (the two at_1 TTL indexes removed from the preview DB; both collections were empty).
- [x] E. Privacy paragraph (frontend/src/legal/content.json, version 2026-12-10, section "account") + messages (book Part 8.3 / 8.4).
- [x] F. Book: /app/handoff/partner_book (inventory.py -> generated/, take_shots.py -> shots/, parts/, build_book.py -> PDF + BOOK.md + ZIP).
      Pictures: guest walk g (20), TEST A walk t (Rank + gang), small s (340). Rank pictures retaken with ONLY_RANK=1 ... take_shots.py k.
- [x] H. Stories in the book (owner, 10 Dec): Part 9 (parts/90_stories.md), the mechanism exactly + the new app's FIXED content
      (top 200 formulae / concepts, Class 11 / 12; subject-wise layout too). Example: examples/stories_examples.json, made by
      stories_example.py from stories_source.json (formula SVGs drawn by tex2svg.js with MathJax 3.2.2 in /tmp/mj, outside the app).
      Pictures take_shots.py st (10, both sizes). JEELIVE's own Stories content is NOT changed.
      Book now JEELIVE_Rank_RapidFire_Stories_Build_Guide.pdf (94 pages) + BOOK.md + /app/handoff/...Stories_Build_Guide.zip; 4 links pass.
- [x] G. Full regression (tests/regress_all.sh, 390 + 340) + independent tests: 140 groups, 0 failed (10 Dec, /tmp/regress.log);
      after the backend restart: partner + break + secret-scan suites all pass. Excluded as before: iter50 native_launch (old job's storage, see PRD 27 Nov).
      iteration_201 (2 medium + 5 book) fixed; iteration_202 retest 31/31 + 4 new small issues fixed (stale scanning flag, Send now
      under the dataset lock + never replacing a newer message, one sender per message, wrong-PIN burst counted in one query: 5 of 8).

Rules kept: nothing deleted from the app database (tests use their own *_t_* databases); TEST accounts only; QA learner read-only;
student data, keys and passwords never in the feed/package/book.
