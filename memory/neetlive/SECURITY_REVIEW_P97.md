# Phase 97 security self-review: sign-in, session and public routes (13 Dec 2026)
Scope: student phone + PIN sign-in / sign-up / PIN change / reset, staff email + password sign-in, the session check (`auth.current` /
`session`), sign-out (one device, previous session, everywhere = owner block / account delete), rate limits (`rate_limits.py`,
`phone.py`, staff login), cookies, CORS, public cache headers, `/health`. Reviewed in code and proven in `tests/auth_iso97.py` (disposable DB,
in-process + 4 real workers). Nothing here changes who can sign in or any words a person sees.

## Findings: fixed in Phase 97 (NeetLive flags; JeeLive / flag off unchanged)
| # | Finding | Risk | Fix | Proof |
|---|---|---|---|---|
| F1 | The address wait was hard: after 100 wrong PINs from one address (15 min), everyone there got 429, including students typing the right PIN. On school / hostel Wi-Fi one bad actor or one noisy class locked out everyone. | availability on exam day | `auth_soft_address`: the number's wait stays strict. While the address is in its wait, a correct PIN still signs in; a wrong PIN gets the same 429 and words, and still counts against the number and the address. | JRN-482: the flood gets 429s, a real student there signs in, his wrong PIN gets the same words, another address is unaffected; flag Off = old hard wait |
| F2 | Sign-ups were capped at 60 per address per 15 min (correct ones included), so a live-morning sign-up wave from one school was cut off at 60. | availability | `signup_ip_limit` 600 (NeetLive); PIN change / reset stay at 60 | JRN-482: 300 sign-ups + 300 sign-ins from one address all 200 |
| F3 | Staff sign-in was rate-limited but left no audit trail. | detection | `staff_login_audit`: one row per try: `staff_login_failed` (n left / locked) or `staff_login_succeeded`. Actor = the staff id, or `email:` + a 16-hex SHA-256 of the typed email when it matches no one; address as a 12-hex hash. Never the password, never the typed email. | JRN-483: 10 wrong → 429 (same words); 10 audit rows; the password and the email appear in none |
| F4 | The platform probe path `/health` was not served by the backend (only `/api/health`). | ops | `/health` alias: the same handler, no DB work, the health lane in admission | JRN-485: 200, 0 DB ops |

## Checked and kept (no change needed)
- **Session check:** `jwt.decode` (HS256 pinned, expiry verified) runs before any DB read. Students' checked sessions are cached per process for 10 s (`STUDENT_SESSION_SECONDS`).
  - Warm: 0 DB ops. Cold: 2.
  - Block and delete reached all 4 workers in ≤ 10.2 s (target ≤ 30 s).
  - Staff sessions are never cached.
- **Two `verify_exp: False` decodes are safe:**
  - `auth.end_previous` revokes the old session on a new sign-in.
  - `rapid_fire_link` reads the sid after `session()` has already authenticated the user.
  - Both still verify the signature; neither grants access.
- **PIN brute force per number:** 10 wrong per 15 min starts a 15-min wait; a correct PIN waits too (JRN-481). F1 changes nothing for a number.
- **Cookies:** HttpOnly + Secure + SameSite on sign-in (JRN-485).
- **CORS fails closed:** an unknown origin gets no allow-origin. neetlive.ai and www.neetlive.ai get their own origin with credentials. A wildcard in `CORS_ORIGINS` is ignored (logged).
- **Public caching:**
  - Series days: `public, max-age=30`. Guides: `public, max-age=300`. Packs and media: immutable (Phase 93).
  - The same body signed in or not (only clock fields differ), and no Set-Cookie.
  - Personal answers (`/api/auth/me`, results, boards…) stay `private, no-store`.

## Recorded, not fixed (residual risk / later phases)
| # | Item | Why not now | Where |
|---|---|---|---|
| R1 | During an address wait (F1), an attacker on that address can still try other numbers. Each number stays limited to 10 wrong per 15 min, so guesses per number per hour are ≤ today, but guesses across many numbers from one address are no longer capped. | the requirement puts availability first (address limits high and soft) | Phase 98 / 100: an edge rate rule per address (Cloudflare) for floods, outside the app |
| R2 | Sign-up has no phone ownership check (no OTP): 600 accounts per address per 15 min are possible. Unchanged design; F2 only raises the per-address cap. | product rule (no SMS) | owner decision; Phase 102 handbook |
| R3 | Bot / scraper guard on public pages (pocket I): public pages are prerendered statics plus cached JSON; there is no per-address page limit in the app. | no student impact; needs the edge | Phase 98 / 100 (edge rule) |
| R4 | `/api/guides/sitemap.xml` is `private, no-store` though not personal (could be public). | harmless; byte-compat | later |
| R5 | Rate-limit rows live in MongoDB (`tejas_pin_limits`, `tejas_login_limits`), so with MongoDB down sign-in is down anyway. The in-process session cache keeps signed-in students working for ≤ 10 s. | no new infra | Phase 100 |

## How to re-check
`cd /app/backend && bash /root/p2/solo.sh python -u tests/auth_iso97.py` → `TOTAL 20 PASS 20 FAIL 0`.
