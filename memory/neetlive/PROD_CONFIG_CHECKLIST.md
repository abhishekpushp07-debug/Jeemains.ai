# NeetLive production config checklist (Phase 103e H, 14 Dec 2026). Env NAMES only; never write a value here.
Source: `scripts/neetlive/config_scan.py` (66 env names read by app code, 0 JeeLive defaults, 0 URL defaults) + `tejas/required_config.py`.

## Backend: required (the server refuses to start without them: "START REFUSED")
`MONGO_URL` · `DB_NAME` · `JWT_SECRET` · `WEBHOOK_CRON_SECRET` · `ADMIN_EMAIL` · `ADMIN_PASSWORD` · `FRONTEND_URL` (· `SUPABASE_URL` / `SUPABASE_BUCKET` only if Supabase storage is chosen; today Emergent object storage is used)

## Backend: present in the preview env, set them for production too
`CORS_ORIGINS` (a wildcard is ignored on purpose; list explicit origins) · `STORAGE_ROOT` (must be `neetlive`, checked at start) · `STORAGE_HEALTH_PATH` · `CACHE_PREFIX` · `INDEXNOW_KEY` (optional; IndexNow sends nothing until the domain serves) · `MEDIA_CDN_URL` (empty = pictures from the same server) · `RAPID_FIRE_RETURN_URLS` · `JEELIVE_APP_API` · `JEELIVE_SITE_URL`

## Backend: optional, unset by design (unset = today's path)
`REDIS_URL` / `UPSTASH_REDIS_REST_URL` / `UPSTASH_REDIS_REST_TOKEN` (shared cache) · `QUEUE_URL` (job wake-ups) · `WITCIRCLE_FEED_KEY` · `WITCIRCLE_SERVER_URL` (feed / relays Off) · `PICTURE_PILOT_PHONES` (unset = everyone) · `TEJAS_*` budgets (defaults in `tejas/runtime.py`) · `EMERGENT_LLM_KEY` (only for owner-triggered AI)

## Frontend
`REACT_APP_BACKEND_URL` (the production address) · `REACT_APP_PLAY_STORE_URL` (empty = no Play badge) · `REACT_APP_RAPID_FIRE_ARENA_URL` · `WDS_SOCKET_PORT` / `ENABLE_HEALTH_CHECK` (dev server only)

## Storage root
Emergent object storage, root folder **`neetlive/`** (`STORAGE_ROOT`; storage_root_iso34 proves a wrong root is refused).

## CORS and domains
- Allowed browser origins = `FRONTEND_URL` + explicit `CORS_ORIGINS` + site.json `own_origins`: **https://neetlive.ai** and **https://www.neetlive.ai**.
- Writes from the deployed address itself are allowed (`same_origin_writes`, Phase 103e). Any other origin gets 403 `origin_denied`.
- After the domain is linked: set `FRONTEND_URL=https://neetlive.ai` and redeploy (PENDING_OWNER › Phase 89 / 90).
- DNS (owner): link neetlive.ai in Emergent Deploy → Domain; replace the registrar's parking A records with Emergent's; www as a CNAME / record as Emergent shows.

## Data moves
Keep `tejas_migrations` with the data in any DB move or restore. The one-time startup jobs use it as their "already done" mark. Use `scripts/neetlive/backup_drill103.py` to prove a copy is identical.
