# Phase 117: L11 Security and privacy hardening

Version: phase-117 (27 Dec 2026). Plan: launch_plan.md P117.

## Goal
No high or critical security or privacy issue is open at launch. Accounts, PINs, admin/dev routes, duels and beacons are safe against common abuse.

## Functional requirements
- REQ-11701 [always] The system shall rate-limit PIN and recovery attempts (per account and per IP, with backoff), and never reveal whether an account exists.
- REQ-11702 [always] The system shall authorise every user-scoped route by the session's own user (no IDOR), checked by a test that sweeps all routes from openapi.json.
- REQ-11703 [state] While running in production, the system shall return 404 for every dev, admin and lab route, except the owner token routes (P107).
- REQ-11704 [always] The system shall restrict CORS in production to the app's origins, and send the security headers on web (CSP compatible with the app, HSTS, X-Content-Type-Options, frame-ancestors, Referrer-Policy).
- REQ-11705 [always] The system shall apply rate limits and body-size limits on every public write route (beacons, results, duels, reports).
- REQ-11706 [always] The system shall authenticate duel WebSocket joins and reject spoofed players.
- REQ-11707 [always] The system shall keep secrets out of the client bundle and the logs, and personal data out of the logs (scan proves it).
- REQ-11708 [always] The system shall pass a dependency vulnerability audit (pip/npm) with no high/critical findings open, or each one documented as unreachable.
- REQ-11709 [event] When an account is deleted, the system shall remove its personal data from every collection, including the backups' next rotation note (P109 flow verified by a sweep).
- REQ-11710 [always] The system shall leave the behaviour for honest users, the look, the goldens and the Speed Score unchanged.

## Quality requirements
```
Q-11701  Tag: Sec.Findings
         Scale: open high/critical findings
         Meter: the builder's security review + an API fuzz of the main routes + dependency audit
         Must: 0
         Plan: 0 high/critical, mediums fixed or documented
```
