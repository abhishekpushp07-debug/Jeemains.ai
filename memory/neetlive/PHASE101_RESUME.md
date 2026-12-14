# PHASE101_RESUME (13 Dec: all rehearsals, fixes and docs done; waiting on /root/p2/p101_final.sh: poll run done, then guards, E1, journey, A/B)

**Done:**
- Phase 100 closed in G12, citing iteration_26.
- Doc carry-overs:
  - WITCIRCLE_HANDOVER JS signer now uses `qp` (quote_plus) + `byCodePoint`. Node gives the same bytes as Python urlencode(sorted) for `~`, `*`, space, é, ｚ and 😀, and an edge-case note was added.
  - INFRA_PLAN 1.2 now says 9 / 9.
- Load tool `scripts/neetlive/load101.py`:
  - one command; shapes full / storm / board / session; chaos worker_kill, cache_down, slow_db;
  - multi-process generator; crawler; Witcircle puller; Live day comparison; checks for lost answers and score identity;
  - JSON + MD reports in memory/neetlive/LOAD_P101/.
  - It detects the cgroup limits and stops the load at 88 % of pod memory.
- `tests/paper_open_iso101.py`: the paper open itself takes 1.02 reads on a quiet DB.
  - The extra reads come from sessions + phone_profiles: the per-worker student session cache (`auth.STUDENT_SESSION_SECONDS` = 10) is cold on another worker.
  - The n=1000 half crashed on the series-day unique index; fixed, not yet re-run.

**Found:**
- **The pod is a cgroup with 4 CPUs and 8 GB** (nproc shows the host's 16 / 62 GB).
  - The first 5,000-student run filled memory (98.9 %, e1_agent.log 19:09) and the pod restarted. `/tmp` and the apt redis-server were lost; redis-server has been re-installed.
  - The mongod WiredTiger cache is 3.5 GB.
- **capacity_busy root cause:** `admission.py` gives the 'read' lane (16 in flight per worker) no waiting line (`ADMISSION_WAIT` has no 'read'; only boards wait 3 s). A burst above 16 public reads on one worker answers 503 at once.
- **Board ops:**
  - The ops: attempt, `resolve` ×2 (score_versions: the leaderboard and `class_state` both call it), class head, my entry ×2 (`class_state` + leaderboard), meta, above, below, names.
  - Planned fix: pass `latest` into `class_state`, reuse its entry read, put above + below in one `$unionWith` aggregate, and keep the per-process 2 s snapshot without a meta read; invalidate locally on count().

**Running:** `/root/p2/p101_before.sh`. Logs are in /root/p2/l101/; it writes `/root/p2/p101_before_done` when finished.

**Next:**
1. Apply the fixes: board; session TTL 10 → 20 s (REQ-537 ≤ 30 s); a 1 s read-lane wait if the micro test confirms it.
2. Run the correctness suites: board_live_iso96, board_basis_iso54, answer_batch_iso94, grade_sweep_iso95, chaos_iso94, auth_iso97, test_integrity176.
3. After-runs.
4. A/A drift test (ab93.sh with both sides on /app/backend) plus A/B.
5. Guards, E1, journey.
6. Docs: CAPACITY_STATEMENT.md, CAPACITY_10M final, G11 A–Y.
