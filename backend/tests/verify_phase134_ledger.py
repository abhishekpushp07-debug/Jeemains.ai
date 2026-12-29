# Phase 134 ledger + goldens count (read-only)
import sys
sys.path.insert(0, "/app/backend")
from dotenv import load_dotenv
load_dotenv("/app/backend/.env")
from features.witcards.engine import core
from features.match import parity
B = core.LAUNCH_BUCKETS
print("sum", round(sum(B.values()), 6), "neet-match", B["launch-neet-match"], "reserve", B["launch-reserve"])
for k in ("launch-neet-match", "launch-reserve", "launch-neet-rf-gap", "launch-bitsat"):
    s = core.Run.spent_bucket(k)
    print(k, "cap", B[k], "spent", round(s, 4), "left", round(B[k] - s, 4))
out, fails, bad = parity.goldens()
print("goldens", len(out) if hasattr(out, "__len__") else out, "fails", len(fails) if hasattr(fails, "__len__") else fails, "bad", bad if not hasattr(bad, "__len__") else len(bad))
