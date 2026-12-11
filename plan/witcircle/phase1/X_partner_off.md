# X. The separate partner app's parts: off and frozen (10 Dec 2026)

- Live data feed: switch `off`; `GET /api/partner/v1/feed/versions` answers **503** (503 = off).
- Shared students, in: `off`; out: `off`.
- Frozen: `backend/partner_feed.py`, `partner_share.py`, `partner_panel.py`, `partner_package.py` and `handoff/` are not edited by any Witcircle pocket. Their tests stay in the regression run (pocket J).
