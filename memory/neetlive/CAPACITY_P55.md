# Capacity note — Phase 55b rush (Dec 2026)

A TEST measurement for Phase 91, not a production figure and never a 10M claim.

- **Where:** this preview machine. The real app runs under uvicorn on 127.0.0.1:8808 over real HTTP: one worker, local MongoDB, and a disposable NEET DB as the TEST copy. The preview series stays hidden with its placeholders. Script: `backend/tests/rush_iso55.py` (raw numbers in `CAPACITY_P55.json`).
- **Set-up (not timed):** 1,000 TEST students signed up in 5.3 s. One TEST 180-question series paper, whose day was open at the time.
- **Window-state reads** (signed out, 300 reads, hub + `/days` alternating): p50 4.2 ms, p95 5.3 ms. `/api/series/all-india-neet/days` is public and the same for everyone. It sends `Cache-Control: public, max-age=30` and carries no personal data. The hub stays `private, no-store` because owners get an early preview of their days. On the preview ingress the platform overrides cache headers.
- **The rush:** 1,000 starts (preflight + start), spread over the first 50 s with at most 60 in flight.
  - Result: 1,000 × 200 and 1,000 `series_live` attempts in the DB. No lost start and no 5xx.
  - Start latency: p50 23.7 ms, p95 51.4 ms, max 560 ms.
- **For Phase 91:** production must be measured on production-shaped hardware (multiple workers, a managed database, CDN in front of `/days`). The single-worker number above is only a floor-level sanity check.
