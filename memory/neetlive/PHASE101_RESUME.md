# PHASE101_RESUME (14 Dec 2026: CLOSED; independent check iteration_10 13/13, 0 bugs; G11 closed)

**State:** every Phase 101 pocket A–Y is done and recorded in G11_GATE.md › Phase 101 (pocket W filled with the measured numbers). Do NOT start Phase 102 from this note.

**Close-out (14 Dec, no app code changed):**
1. `backend/tests/db_audit_iso194.py` C1 moved to the `read_wait` contract (cap 16 holds, overflow waits, past 1 s → calm 503 + Retry-After 2, other lanes unchanged, flag Off = old behaviour): 76 / 76.
2. `backend/tests/paper_open_iso101.py` Q-65 (a) open only ≤ 1.1 and (b) total ≤ 3.01 and ≤ 2.06: 5 / 5. Measured at 1,000: open 1.00; total 1.34 (p101_final) / 1.16 (close-out). Kept as measured; sticky routing removes the excess.
3. integrity176 is a `main` script: `python -u tests/test_integrity176_isolated.py` → 32 / 32 (pytest collects 0).
4. Correctness suites + guards re-run (`/root/p2/p101_close.sh`, logs `/root/p2/l101c/`): all green except the inherited iter105 (11) / iter135 (4).
5. Tester access: OpenAPI stays owner-only; how to read it and the confirmed logins are in `memory/test_credentials.md`; snapshot `memory/neetlive/openapi_snapshot.json` (541 paths, 586 operations).

**Pod facts for whoever resumes:** cgroup 4 CPU / 8 GB. A pod restart removes apt `redis-server` (needed by infra_iso100 and `load101.py --infra standin` / `--chaos cache_down`): `apt-get install -y redis-server`. It can also leave `/app/frontend/build` without `index.html` (g5_accounts_iso43 needs it): `cd /app/frontend && yarn build`. Never run a load above 1,000 students here.

**Next:** Phase 103 essentials (launch safety), owner decision 14 Dec. Phase 102 is deferred until after the deploy.
