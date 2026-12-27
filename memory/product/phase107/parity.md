# Phase 107 · REQ-10702 · Preview vs Production parity (26 Dec 2026)

| Area | Preview (this container) | Production (after Publish) | Same? |
|---|---|---|---|
| Frontend JS | Metro, `dev=false minify=true` (P106) | EAS build / static export, minified, hashed | ≈ (prod is faster: hashed + compressed) |
| Backend | FastAPI :8001, `mode=preview` | FastAPI, `mode=production` (server decides, never the client) | code same |
| Content | bundle `backend/data/bundle` synced on boot (`/api/health/content`) | same bundle synced on boot | yes |
| Match JEE portal | ON | per production flag doc (unchanged by P107) | by design |
| Match NEET portal | OFF | OFF | yes |
| Match release on boot | skipped (preview) | applied (production only) | by design |
| `/perf-lab`, `/design-lab`, `/match-lab`, `/face-lab` | design/match/face: `__DEV__` only; perf-lab: DEV_ROUTES + preview backend | all redirect home | locked in prod |
| `/api/perf/v1/sessions` (dev read) | 200 | 404 | locked in prod |
| `/api/perf/v1/owner/*` | 404 without token | 404 without token, 200 with OWNER_ADMIN_TOKEN | yes |
| `/api/health/deep` | 200 `mode: preview` | 200 `mode: production` | yes |
| `/api/openapi.json` | 200 | 200 | yes |
| Colleges photos | OFF (`COLLEGE_PHOTOS=false`, P108) | OFF | yes |
| Colleges index | `v=2` names-only rows | `v=2` (new builds); old builds `v=1` unchanged | yes |
| Speed beacon | text/plain, rate-limited 20/session/10 min | same; CORS `*` (prod web origin), native has no CORS | yes |

## Env keys (names only)
- backend: MONGO_URL, DB_NAME, APP_SHARE_URL, GITHUB_CONNECTION_ID, OPENVERSE_CLIENT_ID, OPENVERSE_CLIENT_SECRET, **OWNER_ADMIN_TOKEN (new, P107)**
- frontend: EXPO_PUBLIC_BACKEND_URL, EXPO_PUBLIC_SHARE_URL, EXPO_PUBLIC_DEV_ROUTES (+ Expo packager keys, platform-managed)
- New keys copy to the deploy secrets on the first Publish. On later Publishes, change them in Deployment → Secrets.

## Content release ids
- `/api/health/content` → `files_ok: true`. The production release id is applied only on production boot. Check `/api/health/content` right after Publish.
