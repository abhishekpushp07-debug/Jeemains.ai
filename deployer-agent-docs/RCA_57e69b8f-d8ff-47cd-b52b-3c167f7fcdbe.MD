# RCA — jeelive.ai CEO API: "Sync now" stuck + student counts collapsed (6 → 1)

Scope: read-only diagnosis. No redeploy, no secret/data change. Counts only; no phone numbers or secret values printed.
Deployment: campus-search-debug (jeelive.ai). Active run `57e69b8f-d8ff-47cd-b52b-3c167f7fcdbe` (type=replacement, job `a0f49ecd`, completed 2026-11-28 05:46:21Z). Frontend=cloudflare, FastAPI backend.

---
## SUMMARY (two independent problems, same deploy)

**A. Production is now bound to the WRONG MongoDB database.** Today's deploy switched the backend's database from `tejas-route2-test_database` (the real production data) to a different fork's database `jlive-ceo-inspect-test_database`, which only ever held 2 students. This is the entire cause of "students.total 6 → 1" and "0 signups every day". **No data was deleted** — the real data is intact in the previous database.

**B. The dashboard's "Sync now" calls an endpoint that does not exist.** `GET /api/ceo/v1/sync` returns 404 because `ceo.py` defines no `/sync` route. The browser-origin CORS preflight is also rejected (`OPTIONS /api/ceo/v1/* → 400`).

---
## EVIDENCE

### 1. Which DB the backend is bound to, and whether it changed — YES, it changed
`mongo_query list_collections`, resolved server-side (db_name returned, not the URL):
- Active run `57e69b8f` (today): **`jlive-ceo-inspect-test_database`** (70 collections)
- Previous run `5137b0c6` (redeploy, 2026-11-27): **`tejas-route2-test_database`** (72 collections)

Run history shows today's run came from a NEW job (`a0f49ecd`, user_deploy, type=replacement). The prior production line was job `a01e4ca1`/`a5d073a3` ("tejas-route2"). MONGO_URL/DB_NAME are platform-managed SYSTEM keys regenerated per deploy from the deploy's own production state — so promoting from the `jlive-ceo-inspect` fork repointed production at that fork's database.

### 2. Raw counts — current production DB `jlive-ceo-inspect-test_database`
- tejas_phone_profiles: **total 2, blocked 0**
- tejas_users: **total 1** (role=owner; 0 non-owner staff)
- tejas_attempts: **total 8, completed 8**
- tejas_invite_contacts: **0**
- tejas_events: **176** (this is why `/events` "still looked old" — the fork DB has its own event data; it is NOT the real prod events)
- tejas_phone_profiles with signup_channel set: **0** (both profiles lack signup_channel → by_signup_channel web/app/other all 0; both have created_at timestamps, epoch ≈ Oct–Nov 2026)

Comparison — previous production DB `tejas-route2-test_database`:
- tejas_phone_profiles: **7**
- tejas_attempts: **18**
(Still fully present — nothing was drained.)

### 3. CEO API exclusion logic (why the API shows 1, and what "6" was) — `backend/tejas/ceo.py` `left_out()`
Excluded from the student TOTAL only if: name OR display_name starts `TEST_`, OR phone ∈ `CEO_EXCLUDE_PHONES`. (tejas_users ids are excluded from attempt-based metrics only, not the profile total.)
- Current DB: 2 profiles; `^TEST_` matches = **0**; API total = 1 ⇒ exactly **1 excluded via CEO_EXCLUDE_PHONES**.
- Previous DB: 7 profiles; `^TEST_` matches = **0**; owner-reported total = 6 ⇒ **1 excluded via CEO_EXCLUDE_PHONES**.
So the exclusion count is identical (1) in both. The "6 vs 1" difference is purely the underlying profile count (7 vs 2) = the database switch. The exclusion rules did NOT change.

### 4. Deletions / QA-cleanup in the audit log — none recent; not the cause
`tejas_audits` removal-type entries:
- Current DB: 4 entries — "One-time Library cleanup", "Staff practice runs removed from student statistics" (0 removed), and two historical **"QA test accounts removed"** (actor `load-test-cleanup`, two load-test phone-prefixes, 9000 + 703 accounts).
- Previous DB: the SAME two "QA test accounts removed" entries, byte-identical detail.
These identical entries are old load-test cleanups carried into the fork's snapshot — not a last-7-days event, and they did not touch the 7 real profiles (previous DB still has all 7). No cleanup explains 6→1.

### B. "Sync now" / CEO API request log (backend, run 57e69b8f, window 05:30Z→now)
From `fetch_app_logs`:
- `GET /api/ceo/v1/sync HTTP/1.1` → **404 Not Found** — the dashboard's "Sync now" target. `ceo.py` (prefix `/api/ceo/v1`) defines only: summary, daily, funnel, retention, aits, content, health, alerts, students, students/{id}, contacts, events. **There is no `/sync` route** — confirmed by reading the deployed source. So "Sync now" can never complete; the card stays "Waiting for first sync".
- `OPTIONS /api/ceo/v1/summary` → **400 Bad Request** (x2) — CORS preflight rejected. A browser-origin dashboard (student-radar-5.emergent.host) sending `X-CEO-Key` triggers a preflight; a 400 here blocks the real request in a browser. (Server-to-server/curl calls skip preflight, which is why the owner's external curl of the 12 GETs all returned 200.)
- `GET /api/ceo/v1/students/{id}` → 200 (works).
- Two validation 422s: `GET /api/ceo/v1/retention?weeks=52` (route caps weeks at 26) and `GET /api/ceo/v1/daily?from=2025-01-01&to=2026-11-28`.
- All 12 documented read endpoints → 200. No 401/404/405/429/5xx on them. No exception/traceback for `/api/ceo/v1` in the window.
- Non-CEO 404s seen (`/api/matched`, `/api/choice/bank`) are from the student app, unrelated.
- nginx `connect() refused` on `/health` at 05:45:44–05:46:16 are startup-window probes before the backend bound; `GET /health 404` is expected (app has no `/health` route; 4xx = up). Not errors for this issue.

### 3 (first ask). Build contains ceo.py + CEO_DASHBOARD_KEY set
- `backend/tejas/ceo.py` present in the deployed source (eph-pod inspection of run 57e69b8f); router loaded (all 12 endpoints serve 200).
- `CEO_DASHBOARD_KEY` present and non-empty on the active run (`list_secrets`, metadata_available=true). Exact length not exposed by tooling; value never read.
- No request was rejected by ingress/CDN/WAF/body-size in the window except the CORS preflight 400 noted above.

---
## ROOT CAUSES
1. **Wrong database binding (data symptom).** Today's deploy was promoted from a different source/fork (`jlive-ceo-inspect`) than the prior production line (`tejas-route2`). Production MONGO_URL/DB_NAME now resolve to `jlive-ceo-inspect-test_database` (2 students → 1 after exclusion, 8 attempts). Real data (`tejas-route2-test_database`: 7 students → 6, 18 attempts) is untouched but no longer served.
2. **Missing `/sync` route (sync symptom).** Dashboard calls `GET /api/ceo/v1/sync`; backend has no such route → 404.
3. **CORS preflight rejected.** `OPTIONS /api/ceo/v1/*` → 400 blocks browser-origin calls from the dashboard host.

---
## SUGGESTED FIXES (not applied — read-only)
- **User / redeploy + data:** Redeploy production from the original environment/branch whose database is `tejas-route2-test_database` (where the 6-student data lives), OR have the correct DB repointed / the real data migrated into the current prod DB via DB Manager. Until then, dashboard numbers reflect the wrong (fork) database. Do not treat 6→1 as data loss.
- **Platform (escalate):** Confirm why the active deployment's system MONGO_URL/DB_NAME switched from `tejas-route2-test_database` to the fork's `jlive-ceo-inspect-test_database`. If the fork promotion was unintended, repoint the deployment's DB binding and/or migrate data. Secret/DB binding cannot be changed by this agent.
- **Code (E1):** In `backend/tejas/ceo.py` add the `/api/ceo/v1/sync` endpoint the dashboard calls (or point the dashboard at the existing read endpoints), and fix CORS so preflight `OPTIONS /api/ceo/v1/*` from `student-radar-5.emergent.host` returns 200 instead of 400. Optionally relax `retention` weeks cap (currently ≤26; dashboard sent 52) and the `daily` date-range validation (422 on the wide range) if the dashboard needs those ranges.
