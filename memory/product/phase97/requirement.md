# Phase 97 · Sign-in, session and public routes at scale

Phase version: phase-97
Context: `../plan/FINAL_12_PHASES.md` › Phase 97 (pockets A–Y); `CAPACITY_10M.md` session + public rows. Phase 96 is closed (independent iteration_22, 12/12): the live board per paper + key, 0 differences, 0 503s. Existing auth: phone + PIN students, owner email / password, JWT / cookie sessions, delete / restore (G5). The Witcircle app signs in through the same student doors as the JeeLive app.

## Overall goal
Make session checks and sign-in cheap and safe on a live morning, and public reads cacheable, with no change to who can sign in or to any words:
- a cheap session check (signed token verified before the DB, plus a cached revocation / deleted-user list with a short TTL)
- storm limits on PIN sign-in and sign-up (per phone and per address, never locking real students out by address alone)
- a PIN brute-force guard (at least as strict as today)
- owner sign-in rate limit + audit
- a public-route cache plan with safe max-age (catalogue, hubs, series days, guides)
- public JSON doors free of personal data
- a bot / scraper guard on public pages
- a cheap health endpoint, with a `/health` alias for the platform probe
- request-size limits, CORS fail-closed, cookie flags and session expiry / sign-out-everywhere re-proven
- loads of 5,000 session checks / s and 500 sign-ins / min
- cache down → sign-in still works
- Witcircle app sign-in doors unchanged
- a written security self-review of the auth paths

Plus two small carry-over pockets:
- The preview fixture for student 6000000933 needs an in-progress attempt that does not expire after 180 minutes. Use a TEST-only long window or a seed refresh rule, so checks never depend on timing.
- Note the Phase 96 board-read latency under load (p50 ≈ 245 ms at 10k / min, with queueing) as a Phase 101 bottleneck item. Do not work on it now.

Standard rules (FINAL_12_PHASES.md header).

## Functional requirements
- REQ-535 [always] Who can sign in, and the words shown on sign-in, sign-up, PIN and owner sign-in, shall be unchanged.
- REQ-536 [always] A session check shall verify the token signature and expiry before any DB read, and consult a revocation / deleted-user list cached for ≤ 30 s.
- REQ-537 [event] When a student signs out everywhere or is deleted, the system shall reject their sessions within 30 s on every worker.
- REQ-538 [unwanted] If one phone number fails PIN entry more than the allowed times, then that phone shall be locked by the existing (or stricter) rule with the existing words.
- REQ-539 [unwanted] If one address sends sign-in or sign-up requests above the storm limit, then the extras shall get 429 with calm copy, and other addresses and phones are unaffected.
- REQ-540 [unwanted] If many students share one address (school / hostel Wi-Fi), then a correct PIN from a not-locked phone shall still sign in (interpreted: address limits are high and soft; phone limits are strict).
- REQ-541 [always] Owner sign-in shall be rate-limited and every attempt audited, without storing the password.
- REQ-542 [always] Public catalogue, hub, series-days and guide responses shall carry a safe public cache header and contain no personal data.
- REQ-543 [always] `/api/health` shall be cheap (no heavy DB work), and `/health` shall answer 200 for the platform probe.
- REQ-544 [always] CORS shall accept only the deployment host, neetlive.ai and www.neetlive.ai (unchanged), and session cookies shall be Secure, HttpOnly, SameSite as today or stricter.
- REQ-545 [unwanted] If the shared cache is down, then sign-in and session checks shall still work.
- REQ-546 [always] The Witcircle / JeeLive-app student auth doors shall stay byte-compatible.
- REQ-547 [always] A written security self-review of the auth paths shall exist, with every finding fixed or recorded.

## Quality requirements
```
Q-47 Tag: Performance.SessionCheck
     Scale: µs CPU and DB ops per authenticated request's session check (warm)
     Meter: capacity tool + profiler, 4 workers
     Must: ≤ before
     Plan: 0 DB ops warm
Q-48 Tag: Performance.SignIn
     Scale: p95 ms PIN sign-in at 500 / min
     Meter: load tool, disposable DB
     Must: ≤ before
     Plan: ≤ before
Q-49 Tag: Security.BruteForce
     Scale: PIN guesses possible per phone per hour
     Meter: suite
     Must: ≤ today
     Plan: ≤ today
Q-50 Tag: Reliability.SharedWifi
     Scale: real students blocked when 300 students sign in from one address in 5 min
     Meter: suite
     Must: 0
     Plan: 0
Q-51 Tag: Security.Exposure
     Scale: personal fields in public responses
     Meter: scan
     Must: 0
     Plan: 0
```
