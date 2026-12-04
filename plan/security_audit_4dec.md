# Security audit — 4 Dec 2026 (read-only, preview code; nothing changed)

Launch guidance: **FIX SOON** — Verdict: **CONDITIONAL PASS - NEEDS ATTENTION**. Confidence: HIGH (full backend source
reviewed; the website's own behaviour and the live preview were inferred, not exercised).

## Owner summary
The backend is a careful thin proxy: website session cookies stay on the server (keyed by a random device handle), every
Rapid Fire / Student Choice / High Chance / Score200 route is gated by a short-lived grant whose user id the server puts in
(clients cannot fake it), owner panels sit behind a website-checked admin login with HttpOnly + SameSite=strict cookies and an
anti-CSRF header, and inputs are validated. The one real concern: anyone who knows a student's mobile number can reset that
student's PIN with no OTP, then sign in as them and read their papers, attempts and personal data. This was the owner's own
decision (with throttling), but it is still a takeover path and should get an OTP.

## Findings
### SEC-001 [MEDIUM] PIN reset with no possession check enables account takeover — Priority P2
- Where: `backend/pin_reset.py:91-128` (`/api/account/forgot-pin`) sets a new PIN through the owner-only website door
  `auth/owner/student-pin-reset` after only phone + new PIN; `backend/account_deletion.py:315` deletion then runs on phone + PIN.
- Abuse: someone who knows a registered number sets a PIN they know, signs in, reads the student's data (and, after the 72-hour
  cooldown, could delete the account).
- Already limiting it: needs the victim's number; 5 tries per number per hour and 30 per IP per hour; 72-hour deletion cooldown
  after a reset (`account_deletion.py:321-328`).
- Smallest fix: an OTP (or the current PIN / a signed-in grant) before a PIN changes.
- Check after fixing: `/api/account/forgot-pin` refuses a reset without a valid OTP token.

### SEC-002 [LOW] The recovery and delete flows tell whether a number is registered — Priority P3
- Where: `backend/pin_reset.py:109` (404 "No account uses this number"); `backend/account_deletion.py:170-175` (wrong number vs wrong PIN).
- Abuse: probing numbers to learn which are registered, which helps SEC-001.
- Smallest fix: the same answer for known and unknown numbers.

## Hardening (P3)
- `backend/client_ip.py:15-20`: when the full 3-hop proxy chain is missing, the left-most caller-controlled `X-Forwarded-For`
  is used (rate-limit evasion, a chosen `X-JeeLive-Student-IP` sent upstream). In production the fixed hop count holds; keep
  `TRUSTED_PROXY_HOPS` right and ignore XFF when the chain is short.
- `backend/ceo_api.py:42-48`: one shared bearer token returns student mobile numbers; constant-time compare and closed by
  default, but no per-caller throttle — add throttling and token rotation.
- `backend/server.py:148`: CORS `allow_credentials=True` with all methods/headers; safe only because origins are an explicit
  allowlist (`cors_config.py`). Never add a wildcard origin.

## Checked and found fine
Proxy header/cookie handling and session rotation (`jl_proxy.py`, `jl_transport.py`, `session_coordination.py`); grant guard and
identity injection (`rf_access.py`, all `/api/rf/*`); owner panels auth + CSRF (`owner_panel.py`, `health_panel.py`,
`push_panel.py`, `score200.py`); CEO API (AES-GCM numbers); public reads (`matched.py`, `choice.py`, `high_chance.py`); push
tokens (`push_devices.py`, `push_send.py`); file routes (`arena_web.py`, `owner_downloads.py`, `marketing_media.py`); preview-only
switches (`workspace.py`); frontend session storage (device handle in Keychain/SecureStore, website cookies server-side only);
secrets (platform-injected, `.env` untracked; the Firebase google-services key is public by design).
Not found: BOLA/BFLA, auth bypass, CSRF, SSRF/open redirect, path traversal, NoSQL injection, hard-coded credentials.

## Priority list
1. SEC-001: OTP before a PIN reset (needs the owner's go-ahead; it changes sign-in).
2. SEC-002: one answer for known and unknown numbers.
3. Hardening: client IP fallback, CEO API throttle + rotation, keep the CORS allowlist narrow.
