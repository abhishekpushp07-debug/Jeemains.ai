# Phase 106 resume note: owner sign-in follows ADMIN_EMAIL / ADMIN_PASSWORD (17 Dec 2026)
- **State:** **CLOSED** 17 Dec 2026 on the independent check `/app/e1_test_reports/iteration_32.json` (9 / 9, 0 bugs, 0 action items). It reaches production only at the owner's next redeploy.
- **Code:**
  - `backend/tejas/auth.py`: `seed_owner` → `sync_owner`; login refuses `password_login_off`; access and refresh tokens of a turned-off owner are refused.
  - `backend/assets/exams/site.json`: `owner_sync: true` (NeetLive only).
- **Proof:** `cd /app/backend && python tests/owner_sync_iso106.py` (23 checks, disposable DB). It is in REGRESSION_SET.
- **Preview:** one owner (preview-owner@neetlive.ai), whose hash matches the test slot, so the sync is a no-op. The preview owner still signs in (200, owner).
- **If redis-server is missing after a pod restart** (infra_iso100 / queue_iso100 "FileNotFoundError"): run `apt-get update && apt-get install -y redis-server`, then rerun.
- The project stays closed otherwise (PHASE104_RESUME.md, HANDOVER.md).
