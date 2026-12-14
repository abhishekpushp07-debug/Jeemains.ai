# CACHE_AUDIT — what may be cached for everyone (Phase 8, 9 Dec 2026)

Rule: a shared or `Cache-Control: public` answer carries only public data (no student id, phone, PIN, score of a named student, or session).

## Shared cache (tejas/shared_cache.py: Upstash when set, else MongoDB fallback)
- Space: `<CACHE_PREFIX>:<sha256(MONGO_URL|DB_NAME)[:12]>:` — CACHE_PREFIX=`nl` here (backend/.env), unset = JeeLive's `jl`; the DB hash differs too, so the two sites can never read each other's keys (test_p8::test_cache_prefix_names_the_space, measured).
- Keys in use: 1 — `aits:series-sets` (tejas/live_series.py:111): the published AITS series list, the same for every visitor; studio (owner) reads bypass the cache. Public: yes.
- Redis black hole: first call falls back to MongoDB in 151 ms (150 ms budget, TIMEOUT tejas/shared_cache.py:18), then Redis is paused and calls take 0 ms (test_p8, measured).
- Upstash not set in the preview (shared_cache._redis['http'] is None, Phase 1).

## HTTP answers marked public (route → why public)
| file:line | route | content |
|---|---|---|
| tejas/app_connect.py:103,107 | GET /api/rank/{path} | rank meta / college lists from the app server (no student data; app server off here) |
| tejas/attempt_papers.py:153 | GET /api/attempt-papers/{slug}/status | whether a real paper is open (same for all) |
| tejas/choice.py:357 | GET /api/media/choice/{set_id}/{token}/{name} | question pictures behind a signed token |
| tejas/guides.py:217 | GET /api/guides/sitemap.xml | published guide addresses |
| tejas/high_chance.py:238 | GET /api/media/high-chance/{hc_id}/{name} | question pictures (signed) |
| tejas/matched_publish.py:513 | GET /api/media/matched/{sid}/{token} | question pictures (signed) |
| tejas/media.py:164 (+ pack links) | GET /api/media/probe.bin, /api/media/pack/... | picture packs (HMAC-signed, JWT-derived key) |
| tejas/seo_pyq.py:339 | GET /api/media/pyq/{slug}/{n}/{part}.webp | public PYQ page pictures |
All 9 are public data; every signed-in answer (results, analysis, profile, My Tests) is `private, no-store` (measured by code scan, `/root/p2/p8_cache_public.txt`).
