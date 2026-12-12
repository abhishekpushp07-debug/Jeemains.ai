#!/bin/bash
# TEST-ONLY (Phase 84): both directions on disposable isolated NEET databases, with the stand-in Witcircle servers.
#   outbound: feed v1 (tests/witcircle_feed_iso83.py)   inbound: Rank / Dream / Mission / Rapid Fire relays (tests/witcircle_inbound_iso84.py)
# The TEST key and address exist only inside each test process; the preview env is never touched. Spend 0.
cd /app/backend || exit 1
export EMERGENT_LLM_KEY=TEST_STUB_NO_SPEND
echo "== outbound (feed v1)";  bash /root/p2/solo.sh python -u tests/witcircle_feed_iso83.py | grep -aE "^FAIL|^TOTAL"
echo "== inbound (relays)";    bash /root/p2/solo.sh python -u tests/witcircle_inbound_iso84.py | grep -aE "^FAIL|^TOTAL|^SAVE"
