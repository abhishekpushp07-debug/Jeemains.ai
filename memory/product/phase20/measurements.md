# Phase 20 measurements (backend/tests/measure_phase20.py, Dec 11 2026)
- Q-120 Wallet: 44 scripted buys/claims (30 coin buys at catalog price, 2 diamond buys, 5-way parallel buys, a retried freeze rid, 5 chests and 3 quests each claimed 5-way in parallel): 0 failures, 0 negative balances. Daily claims are once-only documents in rf_claims (never trimmed); a repeat claim returns 409.
- Q-121 Equip: 0 stale places within 5 s across a second browser's/account's view (profile + friends list; duel seats, cup seats, daily board and watch all read the same look_of).
- Q-122 Privacy: 0 leaked phone/PIN/Friend Code fields; a blocked viewer gets 404 "Player not found." either way.
- Q-123 Lightness: 0 KB of store art in the app install (18 avatars = 127 KB webp on our server, loaded lazily); /api/rf/shop 10 opens median 44 ms, max 44 ms.
- Q-124 Look / Q-125 Layout: screenshots in shots/ at 390×844 and 340×720, light and dark (all 18 avatars, all frames, all entry effects, arenas, power-ups, sheet, Earn, Vault, Rush/quests, profiles, entry show). Testing iteration 34: no cut or overlapping text.
