#!/bin/bash
# TEST-ONLY (Phase 83): the stand-in Witcircle server's full + delta pull against the feed on a disposable isolated NEET database.
# The TEST key exists only inside the test process; the preview keeps WITCIRCLE_FEED_KEY unset and its switch Off. Spend 0.
cd /app/backend && EMERGENT_LLM_KEY=TEST_STUB_NO_SPEND bash /root/p2/solo.sh python -u tests/witcircle_feed_iso83.py
