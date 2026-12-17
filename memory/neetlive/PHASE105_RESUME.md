# Phase 105 resume note (Wit Card on feed v1)
Status: CLOSED 14 Dec 2026 (independent check `/app/e1_test_reports/iteration_28.json`: 9/9, 0 bugs, 0 action items).
- **Baseline:** production = commit 21a668f (Phase 103e). Before tree: `/root/p2/wt105A`, recreated by `tests/witcard_iso105.py` if it is missing.
- **Run the suite:** `cd /app/backend && bash /root/p2/solo.sh python -u tests/witcard_iso105.py` (21 checks, about 2 min; disposable DBs; TEST keys only inside the process).
- **Byte-diff alone:** `bash /root/p2/bd105.sh A B && python tests/witcircle_bytediff105.py diff /root/p2/bd105_A.json /root/p2/bd105_B.json`
- **Card proof:** `cd /app/backend && PLAYWRIGHT_BROWSERS_PATH=/pw-browsers python ../scripts/neetlive/witcard_card_proof105.py`
- **Speed:** `bash /root/p2/solo.sh bash /root/p2/feed_ab105.sh` (feed) and `/root/p2/ab105.sh` × 8 + `ab_summary.py` (students).
- **Full chain:** `bash /root/p2/p105_final.sh` → `/root/p2/l105/`.
- **Rules:** never set `WITCARD_*` or `WITCIRCLE_*` in `.env`. The owner sets the real Wit Card key in the deploy settings (PENDING_OWNER › Phase 105).
- **Next:** Phase 102 (deferred until after deploy), or whatever root sends.
