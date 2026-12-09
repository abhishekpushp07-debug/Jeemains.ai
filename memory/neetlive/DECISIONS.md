# NeetLive.ai: owner decisions (confirmed 9 Dec 2026)

| # | Decision | Answer | Applies in |
|---|---|---|---|
| D1 | NEET name of JeeLive's "Score 200" | **Score 650** | G7 (practice engines), G2 words |
| D2 | Chapter-wise minutes per question | **Physics 1.4, Chemistry 1.0, Botany 0.8, Zoology 0.8** | G3/G7 (`tejas/chapter_time.py` ratio) |
| D3 | High Chance mock size | **Up to 180 questions, 45 per subject** | G7 |
| D4 | Content | **The owner uploads it himself through Super Admin** (PDFs, answer keys, tags Excel) when the upload phase is ready. Never copied from JeeLive | G4 |
| D5 | App name | **neetlive.ai** | G2 |
| D6 | Capacity target | **10,000,000 students giving a test at the same time**, efficiently. Design target for every phase; only measured numbers are claimed | every phase, G11 |
| D7 | How to work | **Never ask the owner, never stop; small isolated pockets.** A blocked pocket → PENDING_OWNER.md and the next pocket; a blocked phase → the next phase | every phase |

Orchestrator rulings (Phase 1):
- R1 (9 Dec): WEBHOOK_CRON_SECRET rotated in preview `.env` inside Phase 1 (pocket B2): new random value (token_urlsafe(48)), never printed. JWT_SECRET and ADMIN_* stay for G1 (Phase 5).
- R2 (9 Dec): JLive Command SDK `<script>` removed from `frontend/public/index.html` (pocket B3). It comes back in Phase 6/7 only from configuration with NeetLive's own key (empty = no SDK).
- R3 (9 Dec): posthog (us.i.posthog.com, us-assets.i.posthog.com), assets.emergent.sh and static.cloudflareinsights.com are platform third parties: allowed.
