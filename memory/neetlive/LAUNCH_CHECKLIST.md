# NeetLive launch checklist (Phase 104 A · REQ-655 · JRN-573), 14 Dec 2026

Status: **DONE** = finished with evidence · **NEXT** = the next step, waiting on its owner · **WAITING** = waiting for someone outside (keys, contract, platform).

| # | Launch step | Who | Status | Evidence |
|---|---|---|---|---|
| 1 | Preview code finished: Phases 91–105 closed, independent checks passed | agent | DONE | G11_GATE.md, G12_GATE.md; e1_test_reports iteration_10 … iteration_30 |
| 2 | Launch safety before the first deploy: TEST cleanup tool, backup drill, isolated-DB cleanup, log scan, switch proof | agent | DONE | Phase 103e › G12 (iteration_27) |
| 3 | Save to GitHub (Step 1, DEPLOY_GUIDE_OWNER.md) | owner | DONE (14 Dec) | root confirmed; production deployed from the 103e-closed code |
| 4 | Deploy (Step 2) | owner + platform | DONE (14 Dec) | https://neetlive.ai live |
| 5 | Domain neetlive.ai + www, TLS | owner + platform | DONE (verified 14 Dec) | prod_check104: health 200 on both hosts, TLS valid (55 days left), storage_root_ok true |
| 6 | Read-only production check script | agent | DONE | `scripts/neetlive/prod_check104.py`; results in `PROD_CHECK104_neetlive.ai.json` |
| 7 | **Redeploy so that Phases 105, 102 and 103b reach production** | owner | **NEXT** | prod_check104 today: 14 / 15 ok. The 1 open item is "production runs the Phase 103b code: redeploy needed" (the shipped bundle main.55f9c6d8.js has no Hinglish 404) |
| 8 | After the redeploy, run prod_check104 again and expect 15 / 15 | agent (owner asks) | NEXT, after #7 | DEPLOY_GUIDE_OWNER.md › Redeploy addendum |
| 9 | First owner sign-in on production with the production password | owner | NEXT | Owner production checklist, step 1; ADMIN_EMAIL / ADMIN_PASSWORD in the deploy settings |
| 10 | First real NEET paper: upload, content check green, then Live | owner | NEXT | Handbook 01; Super Admin › Content check |
| 11 | First real student test (a family member or a real student) | owner | NEXT | Owner production checklist, step 3 |
| 12 | Live-day room visible on a paper's day | owner | NEXT | Handbook 03; Super Admin › Live day |
| 13 | Search Console: verify neetlive.ai, submit sitemap.xml | owner | NEXT | sitemap.xml has 15 URLs, all on neetlive.ai, 0 TEST (prod_check104) |
| 14 | IndexNow key (optional) | owner | NEXT (optional) | The key file is served today (prod_check104); set INDEXNOW_KEY for an owner-chosen key |
| 15 | Real 301 www → apex, long cache for /static | platform (Emergent Support) | WAITING | canonical already points www to neetlive.ai (prod_check104); PENDING_OWNER #15 |
| 16 | Witcircle connect day: WITCIRCLE_FEED_KEY + WITCIRCLE_SERVER_URL, then the switch On | Witcircle + owner | WAITING (keys) | the feed is 503 off today (prod_check104); Handbook 06 |
| 17 | Wit Card connect day: WITCARD_FEED_KEY (different from Witcircle's), then Wit Card feed On | Wit Card + owner | WAITING (key) | WITCARD_HANDOVER.md; Handbook 06 |
| 18 | Rank / Rapid Fire contract | Witcircle | WAITING | Rapid Fire hidden on production (prod_check104) |
| 19 | 10M scale-up (CDN, MongoDB cluster, Redis, workers) | owner + platform | WAITING | CAPACITY_STATEMENT.md › Final; INFRA_PLAN.md §3 |
| 20 | JeeLive production untouched | agent | DONE (by design) | no agent tool talks to JeeLive production; no public JeeLive health URL is documented, so none was called |
| 21 | Handover | agent | DONE | HANDOVER.md |
