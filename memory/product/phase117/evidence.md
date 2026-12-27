# Phase 117 · L11 Security and privacy hardening · evidence (27 Dec)

Spend: **$0** (no AI calls). New tests: `tests/test_phase117_security.py` (8), `tests/test_phase117_idor.py` (2), `tests/test_phase117_deletion.py` (1).

## REQ-11701 · PIN and recovery limits, no account-exists leak (JRN-11701)
- Existing atomic limits kept (Phase 71): 5 wrong PINs a number → lock with backoff (15 min, doubling), 30 a network / 15 min, resets 3 a number / 10 a network a day.
- **Fixed leak 1:** `POST /api/account/forgot-pin` said `404 "No account with this number"`. It now gives the same 200 answer (`"If this number has an account, its new PIN is set…"`) and does the same hashing work for a real and a missing number. The limits apply to both in the same way (test: 3 a day, then 429 for both).
- **Fixed leak 2 (limited):** sign-up has to say "this number already has an account" (no SMS step to hide it behind). Probing through sign-up is now capped at **20 new accounts a network a day** (`create_ip`), 429 after.
- Sign-in already answered "Wrong number or PIN" for both cases; the test now proves codes and words are identical for a real and a missing number across 7 tries.
- **Open risk, carried from Phase 71 (root decision):** with the recovery code switched off, anyone who knows a student's number can set a new PIN (3 a day). The 24 h reward hold limits the damage. Turning recovery codes back on (`RECOVERY_CODE_ENABLED`) or adding SMS would close it. Not changed here.

## REQ-11702 · IDOR sweep from openapi.json (JRN-11702)
- `test_phase117_idor.py` reads the live `/api/openapi.json` (248 paths / 258 operations, 90 with a path id). Player A makes an RF sprint, RF duel, RF gang, Match session, Match room and Match cup. Player B then calls **every** route on A's ids with a schema-valid body (built from the openapi schemas, so no 422 short-cuts).
- Result: **all 40 operations refuse B** (403/404/409), none returns A's guest id. One route answers 200 by design: `GET /api/match/v1/cups/{cup_id}` (spectator bracket: names only, the join code is hidden from non-members).
- A new route with a path id **fails the test** until it is classified as private, public (catalog, with the reason) or guarded-elsewhere (friends/blocks/challenges/RF cups/Match duels: their seat/membership checks are covered by their phase tests; they were not swept with a real foreign id here).

## REQ-11703 · Production lockdown (JRN-11703)
- `core/lockdown.py` (outermost middleware). In production (`mode.production()`, the deployed MONGO_URL): `/api/docs`, `/api/openapi.json`, `/api/redoc`, `/api/fast`, `/api/telemetry/loop`, `/api/telemetry/stalls`, `/api/perf/v1/sessions` → **404**. Owner routes (`/api/perf/v1/owner/*`) stay, behind their token. Lab screens in the app were already production-hidden (P107).
- **CORS:** in production a browser Origin other than the app's own host (or the optional `CORS_ORIGINS` setting) gets no CORS headers and its preflight a 403. Phones send no Origin, so the app is unaffected. Preview keeps `*`.
- Tested in-process with production mode forced (the preview server is never switched); a second test fails if a locked path stops being a real route.

## REQ-11704 · Web security headers (JRN-11704)
- On every backend answer: `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`, `X-Frame-Options: DENY`, `Content-Security-Policy: default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'none'; form-action 'none'` (fits JSON, the legal pages' inline style, SVG/WebP figures), and `Strict-Transport-Security: max-age=31536000; includeSubDomains` on https.
- The web app's own HTML is served by Expo/the platform, not our backend, so these headers can't be set on it from the app. A CSP `<meta>` was **not** added: it can't carry `frame-ancestors`, and it would block the platform's preview scripts. Production has no hosted web app (Expo mobile), so the backend headers cover everything we serve.

## REQ-11705 · Abuse limits (JRN-11705)
- `core/abuse.py`: every public write (POST/PUT/PATCH/DELETE under /api).
  - **Body size:** beacon 64 KB, client errors 16 KB, others 1 MB, also for chunked bodies with no Content-Length (413 before the route).
  - **Rate:** a 60 s window per student address (the unspoofable right-to-left `client_ip`): 60 for beacon/client errors, 600 for other writes. Generous because Indian carriers put many students behind one address (CGNAT). Over it → 429 + `Retry-After`. Live check via the preview URL: 29 of 62 beacons in a burst passed, 33 got 429. "Another address is unaffected" can only be shown on localhost (through the edge every caller of this box is one address); the test proves it there.
- **Duel WebSocket auth:** both duel sockets and the room socket authenticate by the secret guest id or session token in the first message, then check the seat. Test: forged guest, a public player id used as a guest id and a forged token all close with 4401/4404; the real player gets the live view.

## REQ-11706 · Secrets and personal data (JRN-11706)
- `content_build/secret_scan.py` checks the fresh web export (`/tmp/p117/web`, the same JS the phone bundle is built from) against every backend secret value and common key patterns. It also checks `/var/log/supervisor` for Indian mobile numbers and emails. It prints names and counts only, never values.
- Result: **bundle: none. Logs: none.** The first run flagged `APP_SHARE_URL`, but that's the public share link, so it was excluded. The first phone pattern also matched digits inside hex ids, so it was tightened.

## REQ-11707 · Dependency audit
- **pip-audit** (194 packages): 6 packages flagged.
  - `oauthlib` 4.0.0 → **4.0.1** (fixed, in requirements.txt).
  - No fix published yet, and not reachable from a student request:
    - `litellm`: only the offline content tools use it, through emergentintegrations, behind the spend guard. We don't run its proxy server.
    - `ecdsa`, `python-jose`: we don't sign or verify JWTs anywhere.
    - `orjson`: not imported (FastAPI uses the standard json).
    - `pillow`: the CVE is in ImageMath, which nothing calls.
- **yarn audit** (631 dependencies): 5 moderate and 2 high.
  - The highs are `domutils` via `react-native-svg › css-select`. It only parses the app's own bundled or served SVGs, never user input, and `getFeed` is not used.
  - The moderates are build/dev-only, e.g. `minimatch`.
  - No change made, because forcing a resolution would risk the SVG renderer.

## REQ-11708 · Account-deletion sweep (JRN-11707)
- `test_phase117_deletion.py`: a signed-in student who was a guest first plays a Rapid Fire sprint and a Match round, starts a gang, a cup and a duel invite, and sets a dream college. Then they delete the account. The test then searches **every** collection outside the content/aggregate list. It looks in 18 owner/seat/member fields for the account uid, the merged guest uid, the guest id, the Match player ids, the phone and the name.
- **Found and fixed:** `match_cups`, `rf_duels` and `rf_gangs` still held the deleted student's uid inside shared records (players/seats/members). `purge.py` now turns that seat into an opaque `gone:<hash>` tombstone named "Deleted player", so the other players' records stay whole. After the fix, nothing is left.
- Backups: personal data leaves the Object Storage daily backups when they rotate out, as stated on the deletion page (P109).

## REQ-11709 · Honest users see no change
- Phones: no Origin, so CORS doesn't apply. Write limits are 10× what a fast player sends. The headers don't change JSON answers.
- Only visible change: forgot-PIN now reads "If this number has an account, its new PIN is set…". Before, a student with an account saw "Your new PIN is set" and a mistyped number got "No account".
- Goldens and Speed Score: see P116 evidence (same build).

## After the independent test (iteration 103: all items pass, 6 risks noted)
- **X-Real-IP can't be forged any more:** `client_ip` now uses X-Real-IP only when there is no multi-hop X-Forwarded-For (local calls, tests). Through the edge the address always comes from X-Forwarded-For, read right to left, so rotating X-Real-IP no longer buys a fresh PIN/IP/write budget.
- **Limiter memory:** cleanup now runs at most every 5 s. If more than 100,000 addresses are still live, the oldest half is forgotten, so a wide flood can't make every request scan the table.
- **Deleted player:** the shared-seat tombstone is now random per deletion, not a hash of the account id. The seat's pid, avatar, frame, crown and code are cleared too, so friends can't tell who "Deleted player" was.
- **Edge CORS (needs a check on the deployed domain):** the preview's edge adds `access-control-allow-origin: *` to every answer, which overrides our production own-origin rule if production's edge does the same. That's outside the app. The impact is low: sign-in uses a bearer token, never cookies, so a foreign site can't act as a student.
- **Accepted risk (Phase 71, unchanged):** anyone who knows a number can lock that account (up to 24 h) or reset its PIN.
- RF cups and challenges were not swept with another player's real id (they need friends or a gang); their seat checks are covered by the phase 36/37 tests.
- New public-path test from the tester: `tests/test_p117_t1_public.py` (27). It runs in the sequential pass only, because it checks the https ingress itself.
