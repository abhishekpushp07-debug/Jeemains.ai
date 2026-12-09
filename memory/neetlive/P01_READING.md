# P01 reading note (Phase 1, pocket A, 9 Dec 2026)

Read, in order: product/phase1/requirement.md (26 pockets, REQ-1..24, Q-1..6), product/phase1/journeys.md (JRN-1..17),
product/overview.md (diamond rules, owner decisions, working method), product/plan/README.md (pocket contract),
skills/HERE.md + lean-context/SKILL.md + skills/build-method/SKILL.md, docs/neetlive/README.md, 07_GATES.md §G0 + template,
08_SAFETY.md §1, §2, §4.

What matters for every later phase:
- NeetLive never touches JeeLive (DB, bucket `jeelive-jeelive-ai`, Redis, app server, domains jeelive.ai / jeelive-mobile.emergent.host,
  collector tribeapp.pro, keys). Config names stay as JeeLive's; every value is NeetLive's (08 §2). One .env line at a time, no comments.
- Pocket contract: small, isolated, proven (measured / inferred / guessed), reversible, never blocks (park in PENDING_OWNER.md), lean.
- Gate record template = end of 07_GATES.md; proofs live in memory/NEETLIVE_GATES.md.
- Tests: isolated `tejas_isolated_*` DBs only, one at a time through /root/p2/solo.sh (source: /app/scripts/neetlive/solo.sh, waits for the lock).
- Student-exposure switches stay Off; owner writes `deploy`; preview is not production.
- G0 scope here: boot unchanged + safety pre-cuts. The full A6 suite run, G1 cord-cutting (code addresses, JWT/ADMIN rotation, IndexNow,
  robots, Search Console tag, brand) come in later phases.

Orchestrator rulings received during Phase 1 (allowed-change list widened):
- B2: rotate WEBHOOK_CRON_SECRET in preview backend/.env (the platform-rendered crons post it to a foreign preview host).
- B3: remove the JLive Command SDK line from frontend/public/index.html (it called tribeapp.pro with JeeLive's key on every page).
