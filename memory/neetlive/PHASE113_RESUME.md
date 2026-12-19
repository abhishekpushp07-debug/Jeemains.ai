# Phase 113 resume note
**State:** **CLOSED** (iteration_40: 7 / 7, 0 bugs). Not deployed yet: production runs the 112b build; owner step PENDING_OWNER 27.
- Code: `backend/tejas/rapid_fire_link.py` (Phase 113 block at the end, plus `_neet()` branches), `backend/tejas/exam_site.py`, `backend/assets/exams/site.json`, `frontend/src/components/admin/RapidFireKeys.js`, `frontend/src/features/admin/AdminAppConnection.js`.
- Tests: `backend/tests/rapid_fire_neet_iso113.py` (isolated; local stand-in push), `backend/tests/ui_rapid_neet113.py` (run with `BRIDGE_OUT=/tmp/w113 BRIDGE_PORT=8796` and `tests/neet_bridge22.py` up; stop the bridge afterwards, because solo.sh waits on it).
- Owner next: make the key in Super Admin › App connection › Rapid Fire key → paste it into the app's card → tell the app team "keys ready" → Redeploy (PENDING_OWNER 27).
