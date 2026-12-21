# Ecosystem (neet-bio-12-ecosystem) after the id-collision restore — 20 Dec

- Cause: rollout.abbr id-prefix collision (ecosystem/evolution -> "e"); Evolution's 23:12 import took over 73 ids. See idfix71.py.
- Restore ($0, from phase62/neet-bio-12-ecosystem.json): 4 -> 70 live (ids wc-bio12-eco-v3-NNN; 5 own dedup hides re-applied; 2 cards fail today's importer rule and stay out).
- Depth (biology-depth bucket): 70 -> 84 live, facts 177, fact coverage 0.818 -> 0.953; plan-gate dropped 4, draft dropped 5, fact-dedup retired 1.
- Chapter-end: NUMFIX flagged 73 / fixed 51 / rejected-after-verify 17 ($0.0778); postgate content_audit --fix, numgate --fix, fix99, figlock, stories rebuild ran on the new signature; no duplicate titles; textgate99 scan 0 hits for the chapter.
- Figure ladder (visual repass, visual-repass bucket): text/face 66 -> 55 at repass end, 50 now: kit 23, web (free) 11, text/face 50 -> face share 59.5% (target <= 35% NOT met: fact-led chapter; kit families for food chains / pyramids / cycles are the gap).
- Cost: depth $0.4664 (incl. NUMFIX) + repass $0.1295 = $0.5959. Restore $0.
- Samples: wc-bio12-eco-v3-001 (restored), wc-bio12-e-v3-062 (original id kept), wc-bio12-eco-v3-075 (new depth card).
- Test: backend/tests/test_b71_collision_recovery.py — 7 passed (live DB read-only; writes only in <DB_NAME>_pytest).
