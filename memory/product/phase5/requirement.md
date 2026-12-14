# Phase 5 · Configuration map (G1 "Cut every cord", part 1 of 6)

Phase version: phase-5
Context: `../overview.md`; pockets: `../plan/G00_G01.md` › Phase 5; fixed A / Y / Z: `../plan/README.md`; guide `docs/neetlive/08_SAFETY.md` §2 (every setting NeetLive needs its own value for) and `07_GATES.md` §G1. G0 delivered: the copy boots clean (522 routes, health 3 s), 3 JeeLive addresses empty, cron secret rotated, JLive SDK line removed, ledger 614 rows, 166 before-pictures, `SPEED_BASELINE.md` (preview: start p50 ≈ 15 ms on a 30-Q paper; landing cold 1.36 s; JS 1.29 MB gz).

## Overall goal
Every configuration name the code reads gets a deliberate NeetLive answer: a NeetLive value, a platform value, or a deliberate empty. The preview values copied from JeeLive (`JWT_SECRET`, staff login `ADMIN_EMAIL` / `ADMIN_PASSWORD`) get new values. No code path anywhere falls back to a JeeLive address when a value is missing.

Rules decided:
- Required names (DB, JWT secret, cron secret, staff login): if missing at start, the server stops with one clear log line naming the setting.
- Optional outside addresses and keys (app server, site URL, Rapid Fire returns, Supabase, Upstash, CDN, collector, CEO, share base): an empty value means the feature answers "not available" and stays hidden. It never means a default address.
- `JEELIVE_*` names stay as they are in this phase. Renaming names is a portability decision for later; values only now.
- Secret values are never printed, logged, written into memory, or put in a handback. Generate them with `secrets.token_urlsafe(48)`. Staff password: 20+ characters, mixed.
- Live-slot values (the platform's production secrets) can only be entered by the owner. List their names in `PENDING_OWNER.md`; never their values.
- C4 (iPad answer tap): root cause in Phase 24 (player 4-subject pass), fix in Phase 49. Record it in FIX_LIST; nothing now.

## Functional requirements
- REQ-56 [always] `/app/memory/neetlive/CONFIG_MAP.md` shall list every environment name read by backend and frontend code (from a script over `os.environ` / `getenv` / `process.env`), with meaning, class (platform / NeetLive value / deliberate empty) and value source, never a value.
- REQ-57 [always] The preview `JWT_SECRET` shall be a new random value not equal to the value at commit 7788ed84.
- REQ-58 [event] When a session token signed with the old `JWT_SECRET` is presented, the system shall refuse it (401) and not sign anyone in.
- REQ-59 [always] The preview staff login (`ADMIN_EMAIL`, `ADMIN_PASSWORD`) shall be new values; `/app/memory/test_credentials.md` shall hold the new preview login.
- REQ-60 [event] When the old staff password is used at `/owner-login`, the system shall refuse it.
- REQ-61 [unwanted] If a required configuration name is missing at start, then the server shall refuse to start and log one line naming it (isolated test).
- REQ-62 [state] While an optional outside address or key is empty, the feature using it shall answer "not available" (503 or hidden) and shall make no outbound request (isolated test per feature).
- REQ-63 [always] No code path shall carry a JeeLive host (jeelive.ai, jeelive-mobile.emergent.host, tribeapp.pro, jeelive-jeelive-ai) as a default value for a configuration name (`rg` ledger; each default replaced by fail-closed as a MACHINE change).
- REQ-64 [always] `.env` loading shall never override platform-injected values (no `override=True`); audit result recorded.
- REQ-65 [event] When a media link is freshly signed after the rotation, the system shall serve it; a link signed with the old key shall be refused.
- REQ-66 [event] When the maintenance cron calls with the current cron secret, the system shall accept it (2xx).
- REQ-67 [always] `PENDING_OWNER.md` shall list the live-slot names the owner must re-enter for NeetLive (names only).
- REQ-68 [always] Every code change shall be listed in CHANGELOG as MACHINE (fail-closed defaults are portable to JeeLive) with its test.

## Quality requirements
Q-7, Q-9, Q-11, Q-13 apply unchanged.
```
Q-17 Tag: Safety.NoJeeLiveDefaults
     Scale: configuration defaults in code that name a JeeLive host
     Meter: rg ledger over backend/ and frontend/src
     Must: 0
     Plan: 0
```
```
Q-18 Tag: Safety.SecretsNeverPrinted
     Scale: occurrences of the new secret values in logs, memory, test reports, handback
     Meter: grep for the values (script reads them from .env, prints only the count)
     Must: 0
     Plan: 0
```
```
Q-19 Tag: Speed.NoRegression
     Scale: % change vs SPEED_BASELINE.md (start, save, submit, result p95; landing first load)
     Meter: pocket Y re-measure, same method
     Must: ≤ +5 %
     Plan: 0
```
