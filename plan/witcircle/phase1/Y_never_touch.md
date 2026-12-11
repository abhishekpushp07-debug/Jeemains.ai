# Y. The "never touch" list (10 Dec 2026)

No Witcircle pocket edits, moves or removes anything below. If a pocket seems to need one of them, it stops and the reason is written down for the owner first.

## The app's start and build settings
- `frontend/metro.config.js`: the bundler's settings.
- `frontend/package.json`'s `main` field (the start file), and the package manager it names. Packages change only through `yarn expo install`, never by hand.
- `frontend/app.json`'s identity: `slug`, `ios.bundleIdentifier`, `android.package`, `scheme`, `owner`, `projectId`. The store app stays the same app; only the shown name and icon change (Phases 14–15), and only when the owner approves.
- `frontend/google-services.json` (Firebase for Android notifications) and the Apple notification key: the owner's.
- `frontend/tsconfig.json`'s `@/` path.

## Addresses, ports and keys
- `frontend/.env`: `EXPO_PACKAGER_PROXY_URL`, `EXPO_PACKAGER_HOSTNAME`, `EXPO_PUBLIC_BACKEND_URL`, `EXPO_TUNNEL_SUBDOMAIN`, `EXPO_USE_FAST_RESOLVER`, `METRO_CACHE_ROOT`, `EXPO_PUBLIC_JEELIVE_API`.
- `backend/.env`: `MONGO_URL`, `DB_NAME`, `JEELIVE_API`, `BRANDING_STORAGE_URL`, `EMERGENT_EMAIL_KEY`, `EMAIL_FROM_NAME`, `OWNER_ALERT_EMAIL`.
- Keys kept by the platform: `APP_SERVER_KEY` (the website relay), `CEO_API_TOKEN` (also the key of the contacts' encryption: rotating it needs a migration first), the partner keys, the push keys. They are never printed, copied into code, or rotated by a pocket.
- No address or port is ever written into code. The server listens on `0.0.0.0:8001`; every route starts with `/api`.

## Data
- Nothing is deleted from any database. Old things are retired (a flag), never removed. `python3 tools/db_counts.py --check` after every pocket.
- No TTL (expiry) index is added anywhere: it would delete records.
- The production database is the owner's: no pocket writes to it or reads students' data from it.
- The website's data (jeelive.ai) is the website's: Witcircle never changes a student's exam or class there (Phase 3, pocket I).

## Accounts
- The owner's QA learner is read-only: never started, answered, submitted, finished or claimed with.
- The store review accounts (A, B, C) keep working; B and C are never deleted by us.
- Checks use TEST and guest accounts only; credentials live only in `memory/test_credentials.md` and are never copied into a handoff.

## Parts that stay as they are
- The separate partner app's parts (pocket X): `backend/partner_feed.py`, `partner_share.py`, `partner_panel.py`, `partner_package.py`, `handoff/`, their switches (off) and their tests.
- `frontend/src/theme.ts`'s JEE values: Witcircle adds NEET's set beside them, it never changes a JEE colour (Phase 9, pocket O).
- Rapid Fire's rules, timers, rewards, prices and sounds (the owner, 27 Nov: "Rapid Fire mein kuch nahi badalna"); the Cheer Squad's motion (golden rule 4).
- Old builds' answers (Phase 2): a JEELIVE build keeps getting exactly today's answers.

## Publishing
- Only the owner publishes and makes the builds (the Publish button). Every new pocket reaches production switched off.
