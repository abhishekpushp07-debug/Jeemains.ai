# Phase 112 resume note (Quiz button opens the app's NEET Rapid Fire)

**State:** fixed after iteration_37 (the landing card and the Results shortcut use `arenaHref()`); **CLOSED** (iteration_38: 5 / 5, 0 bugs). **112b** (built-in NEET arena address): **CLOSED** (iteration_39). Waiting for the owner redeploy. No .env edit, no deploy.

- **Code:** `frontend/src/lib/rapidFire.js` (`arenaHref`, `setRapidClass`, the Android fallback); `frontend/src/lib/auth.js` (passes `class_level`); `frontend/src/lib/rapidFire.test.js`.
- **Arena values:**
  - live (after the app team's publish): `https://jeelive-mobile.emergent.host/api/arena?exam=neet`;
  - testing host (TEST walks only): `https://witcircle-rank--4cbieztq.preview.emergentagent.com/api/arena?exam=neet`.
- **To walk again:**
  1. `REACT_APP_RAPID_FIRE_ARENA_URL=<testing arena> BUILD_PATH=/tmp/p112_build npx craco build`;
  2. serve it on the preview origin through Playwright `page.route`, with `/api` passing through.
- **Owner order:** PENDING_OWNER 24 / APP_GO_LIVE.
