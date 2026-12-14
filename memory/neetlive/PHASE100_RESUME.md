# PHASE100_RESUME (clean pocket: everything built and proven; waiting on the final guard / E1 / journey / A/B run)

State on 13 Dec 2026:
- Built:
  - `tejas/infra.py` (card + probes)
  - `tejas/queue_adapter.py`
  - `REDIS_URL` in `tejas/shared_cache.py` (+ `probe()`)
  - hooks in `jobs.enqueue` (notify) and `grade_sweeper` (wait)
  - `frontend/src/features/admin/AdminInfra.js` (+ AdminWorkspace route / tab, `exam-site.json` `infra_card`)
  - `site.json` `infra_card: true`; the default in exam_site.py is False (JeeLive)
- Proven:
  - infra_iso100 (8 → 9 with the flag-off check)
  - queue_iso100 4/4, cdn_iso100 7/7, index_review_iso100 5/5, pool_iso100 3/3, storage_iso100 3/3
  - infra_rehearsal100 5/5 (run 2; run 1 had a tool bug that counted 202 as an error, and showed calm 503 capacity_busy on the schedule read in the kill phase: re-run once more after the guards)
  - p100_infra_walk 12/12, secret_scan100 PASS
- Docs: INFRA_PLAN.md, CDN_RULES.md, INDEX_REVIEW_P100.md, CAPACITY_10M › Phase 100, DECISIONS, APP_CONTRACT_NOTES, PRD, COPY_LEDGER (+3), REGRESSION_SET (+4).
- Carry-overs done: the WITCIRCLE_HANDOVER JS signer sorts in code-point order (`a < b ? -1 : 1`; checked with node against Python: same signature); the iso99 comment now says "1,000 in 50.3 s".

Next (done 13 Dec: final run green, rehearsal run 3 5/5, G12 Phase 100 written):
1. Wait for `/root/p2/p100_final_done` (`bash /root/p2/p100_final.sh`: p62 guards, E1, p92_journey, A/B 8 × 5 rounds).
2. Read `p100_guards.log`, `p100_e1.log`, `p100_journey.log`, `p100_ab.log`.
3. Re-run `infra_rehearsal100`.
4. Write the G12 Phase 100 section (A–Y) and report.
