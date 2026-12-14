"""TEST-ONLY tool (NeetLive Phase 5): writes memory/neetlive/CONFIG_MAP.md from config_scan.py output. Never reads or writes a value;
for .env it records only whether the name has a line there (set / empty), and for the process only set / empty."""
import json, os, subprocess
from dotenv import dotenv_values

subprocess.run(['python3', '/app/scripts/neetlive/config_scan.py'], check=True, capture_output=True)
S = json.load(open('/root/p2/p5_config_scan.json'))
BE, FE = dotenv_values('/app/backend/.env'), dotenv_values('/app/frontend/.env')
P, N, E = 'platform', 'NeetLive value', 'deliberate empty'
M = {
    'MONGO_URL': ('database address', P, 'platform (backend/.env, protected)'),
    'DB_NAME': ('database name', P, 'platform (backend/.env, protected)'),
    'REACT_APP_BACKEND_URL': ('address the website calls', P, 'platform (frontend/.env, protected)'),
    'INTEGRATION_PROXY_URL': ('Emergent AI / storage gateway', P, 'platform-injected (empty → code uses the Emergent gateway)'),
    'EMERGENT_LLM_KEY': ('Emergent Universal key (AI, storage)', P, 'platform-injected'),
    'NODE_ENV': ('build mode (craco)', P, 'build tool'),
    'ENABLE_HEALTH_CHECK': ('dev-server health plugin (craco)', P, 'build tool, unset = off'),
    'PATH': ('PATH handed to sealed workers', P, 'process'),
    'CORS_ORIGINS': ('extra origins allowed to call the API', P, 'backend/.env; NeetLive domain added at launch (PENDING_OWNER)'),
    'FRONTEND_URL': ('the site\'s own address (CORS, links, bucket name)', N, 'backend/.env = this preview; live = owner\'s domain (PENDING_OWNER); required'),
    'JWT_SECRET': ('signs sessions and media links', N, 'backend/.env, new random Phase 5; required'),
    'ADMIN_EMAIL': ('first staff (owner) login', N, 'backend/.env, new Phase 5; required'),
    'ADMIN_PASSWORD': ('first staff (owner) password', N, 'backend/.env, new Phase 5; required'),
    'WEBHOOK_CRON_SECRET': ('protects cron calls', N, 'backend/.env, new random Phase 1 (B2); required'),
    'MEDIA_CDN_URL': ('picture CDN in front of /api/media', E, 'empty until NeetLive has a CDN → pictures served by the API'),
    'SUPABASE_URL': ('picture/PDF storage project', E, 'empty → Emergent object storage'),
    'SUPABASE_SECRET_KEY': ('Supabase key', E, 'empty → Supabase off'),
    'SUPABASE_BUCKET': ('Supabase bucket name', E, 'empty → derived from FRONTEND_URL host (Supabase off anyway)'),
    'UPSTASH_REDIS_REST_URL': ('shared public-data cache', E, 'empty → MongoDB fallback cache'),
    'UPSTASH_REDIS_REST_TOKEN': ('Upstash token', E, 'empty → off'),
    'JEELIVE_APP_API': ('app server (Rank, Dream, Mission, Rapid Fire)', E, 'name kept, value empty → 503 "not available", no request (Phase 5 N2/N3)'),
    'JEELIVE_SITE_URL': ('site address the app server uses', E, 'name kept, value empty'),
    'JEELIVE_SHARE_LINK_BASE': ('share-link base', E, 'unset → derived from the (empty) app server; website share text falls back to this site (N4)'),
    'RAPID_FIRE_RETURN_URLS': ('allowed Rapid Fire return addresses', E, 'name kept, value empty → every return refused (400)'),
    'APP_SERVER_KEY': ('app server relay secret', E, 'empty → relay header never trusted, no key sent'),
    'JLIVE_TRACKING_SECRET_KEY': ('event collector key (JLive Command)', E, 'empty → events off, no request'),
    'CEO_DASHBOARD_KEY': ('owner\'s CEO dashboard key', E, 'empty → /api/ceo/v1/* 503'),
    'WEBSITE_CEO_TOKEN': ('CEO signups export token', E, 'empty → /api/ceo/signups 503'),
    'CEO_EXCLUDE_PHONES': ('phones left out of CEO counts', E, 'empty list'),
    'PICTURE_PILOT_PHONES': ('narrows lighter picture answers to some phones', E, "unset → code default '*' = every student (as JeeLive)"),
    'JLIVE_COLLECTOR_URL': ('event collector address (Phase 6, was tribeapp.pro in code)', E, 'empty → no events, no request'),
    'INDEXNOW_SITE_URL': ('the live site IndexNow is told about (Phase 6, was jeelive.ai in code)', E, 'empty → IndexNow off; live = owner\'s domain (PENDING_OWNER)'),
    'REACT_APP_PLAY_STORE_URL': ('Google Play app link (Phase 6, was JeeLive\'s app in code)', E, 'frontend/.env empty → App-first off, Play links inert'),
    'REACT_APP_RAPID_FIRE_ARENA_URL': ('Rapid Fire browser arena (Phase 6, was jeelive-mobile in code)', E, 'frontend/.env empty → Rapid Fire card hidden, marks inert, no preconnect'),
    'CACHE_PREFIX': ('names this site\'s shared-cache space (Phase 8)', N, 'backend/.env = nl; unset = JeeLive\'s jl'),
    'INDEXNOW_KEY': ('NeetLive\'s own IndexNow key, public by design; its file is frontend/public/<key>.txt (Phase 9)', N, 'backend/.env = 32 hex from token_hex(16); empty → IndexNow sends nothing'),
    'STORAGE_HEALTH_PATH': ('the Emergent storage health-check object (Phase 9)', N, 'backend/.env = neetlive/health/check.bin; unset = the same'),
    'STORAGE_ROOT': ('this site\'s own root folder in Emergent storage (Phase 8)', N, 'backend/.env = neetlive; unset = no root (JeeLive)'),
    'TEJAS_INLINE_JOBS': ('run jobs inside the API process', P, "as JeeLive (code default 'true')"),
    'TEJAS_OFFICE_RUNTIME_DIR': ('PDF/Office worker runtime dir', P, 'as JeeLive (code default path)'),
}
rows = []
for n in sorted(S):
    meaning, cls, src = M.get(n) or (('application budget (integer, range-checked; runtime.py)', P, 'unset → code default, as JeeLive') if n.startswith('TEJAS_') else ('?', '?', '?'))
    where = 'frontend/.env' if n in FE else 'backend/.env' if n in BE else 'not in .env'
    state = 'set' if (FE.get(n) or BE.get(n) or os.environ.get(n)) else 'empty/unset'
    rows.append(f"| `{n}` | {meaning} | {cls} | {src} | {where}: {state} | {S[n]['files'][0]}{' +' + str(len(S[n]['files']) - 1) if len(S[n]['files']) > 1 else ''} |")
unk = [n for n in S if n not in M and not n.startswith('TEJAS_')]
open('/app/memory/neetlive/CONFIG_MAP.md', 'w').write(f"""# CONFIG_MAP — every environment name the app code reads (Phase 5, 9 Dec 2026)

Generated by `/app/scripts/neetlive/config_map.py` (scan: `config_scan.py` over backend/server.py, backend/tejas_storage.py, backend/tejas/**, frontend/src/**, frontend/craco.config.js; patterns `os.environ[...]`, `os.environ.get`, `os.getenv`, `runtime.budget(...)`, `process.env.X`). **No value is written here** — only whether a name is set. {len(S)} names; JeeLive host as a default: 0; unclassified: {len(unk)}.
Classes: platform = set by the platform/build; NeetLive value = NeetLive's own value (preview now, live slot by the owner); deliberate empty = feature off ("not available", no outbound request).
Required (server refuses to start with one line if missing/empty, `tejas/required_config.py`): MONGO_URL, DB_NAME, JWT_SECRET, WEBHOOK_CRON_SECRET, ADMIN_EMAIL, ADMIN_PASSWORD, FRONTEND_URL.
Not app code (listed apart): root legacy test scripts `backend/backend_test*.py`, `backend/test_*.py`, `backend/tools/*`, `withdraw_qa_fixtures.py` read ADMIN_*, FRONTEND_URL, MONGO_URL etc.; some carry old literal defaults (JeeLive-era staff login) — dead after the Phase 5 rotation; ledger OBSOLETE.

| Name | Meaning | Class | Value source | .env / process | Read at |
|---|---|---|---|---|---|
""" + '\n'.join(rows) + '\n')
print('names', len(S), 'unclassified', unk)
