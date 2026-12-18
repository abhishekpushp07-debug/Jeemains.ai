# Phase 111 resume note (launch switches On, no automatic AI)

**State:** **CLOSED** (iteration_36: 9 / 9). No commit, push, deploy or production traffic.

- **Code:**
  - `backend/tejas/launch_switches.py` (`apply_once` in the server lifespan after `structure.seed`; `GET /api/admin/switches`);
  - flag `launch_switches` (JeeLive False, NeetLive True);
  - UI `frontend/src/components/admin/SwitchesSummary.js` (+ `switches.css`) on MasterHome;
  - Student Choice calm state in `features/StudentChoice.js` (`choice-soon`).
- **Preview:** marker `launch_switches_v1` is done (19 Dec), so the 10 switches are On there. Preview suites read that via `e1_tests/launch_state.py`.
- **To re-apply on a DB** (TEST only): delete the marker `tejas_site_flags/launch_switches_v1` and restart. Never do this on production: it would undo the owner's later Offs.
- **Proof:** `python tests/launch_switches_iso111.py [idle_seconds]`. It is in REGRESSION_SET with 60 s; the 1,800 s run passed on 19 Dec.
- **Docs:** LAUNCH_SWITCHES_P111.md (per-switch table + AI audit), HANDOVER §3, PENDING_OWNER 26.
