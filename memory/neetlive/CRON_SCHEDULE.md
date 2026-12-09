# NeetLive cron schedule (Phase 9, 9 Dec 2026)

Source: `/app/.emergent/crons.yml` (descriptions only are ours to change; `/app/.emergent/cron/*` is platform-rendered, never edited).
Both calls carry `Authorization: Bearer <WEBHOOK_CRON_SECRET>` (value never written anywhere outside backend/.env / Secrets).

| Name | When | Endpoint | Work (in the background, after the 2xx) | Receipt |
|---|---|---|---|---|
| tejas-maintenance | every 15 min (`*/15 * * * *`) | `{{BASE_URL}}/api/cron/maintenance` | closes timed-out attempts, grading outbox, stuck PDF / book jobs, deletes, picture proofs, storage record (`neetlive/health/check.bin`), nightly checks; single-flight lock `maintenance-lock` (840 s) | `tejas_cron_receipts` `{_id: run_id, at, result: ran / skipped / failed}` |
| seo-indexnow | hourly at :07 (`7 * * * *`) | `{{BASE_URL}}/api/cron/indexnow` | live only (INDEXNOW_SITE_URL host = FRONTEND_URL host, INDEXNOW_KEY set): new / changed own-host sitemap addresses → api.indexnow.org; preview: nothing sent, log `IndexNow skipped` | `tejas_cron_receipts` `{_id: indexnow:<run_id>}`; result in `tejas_site_flags.indexnow` |

Rules (REQ-102..114):
- No / wrong / old secret → 401 before the body is read (`http_limits.CRON_KEYS`), nothing written.
- Ack ≤ 1 s; same run_id twice → `{accepted, duplicate}`.
- The `control` admission lane takes 4 requests at once: a 5th truly simultaneous call gets 503 busy (Retry-After 2), never a second run.
- Maintenance only uses `tejas.db.db` (= DB_NAME); no code in backend/tejas lists, drops or opens another database.
- Shown to the owner: Super Admin › storage badge › Machine (`machine-cron`, `machine-cron-indexnow`) and Final check step `cron`.
- A failed maintenance run sets `tejas_operations{id: maintenance}.last_failed / last_error` (error class name only) until the next finished run.
- IndexNow key file: `frontend/public/<INDEXNOW_KEY>.txt`. JeeLive's old key file is archived in `docs/jeelive_archive/` and its address answers 404 (dev server `gone-jeelive-indexnow-key`).
