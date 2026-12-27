"""Phase 110 (REQ-11001): Match's own content validator (offline; Match's module boundary keeps it inside Match).

    cd /app/backend && python3 -m features.match.content_health    # -> /app/memory/product/phase110/match_health.json

Every published v1 set is checked against the v1 JSON schema (content keys only; audit bookkeeping such as w10_* is not
content) and the tile-fit rule (4 lines at 12 px on 5x5). Read-only: Match goldens and published sets are never changed here;
failures are flagged for P113 (W12 audit).
"""
import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
load_dotenv("/app/backend/.env")
from features.match import tilefit  # noqa: E402
from features.match.importer import _VALIDATOR  # noqa: E402


def check(s: dict) -> list:
    props = set((_VALIDATOR.schema.get("properties") or {}).keys())
    bad = [f"schema: {e.message[:80]}" for e in _VALIDATOR.iter_errors({k: v for k, v in s.items() if k in props})][:2]
    if not bad and (not tilefit.fits(s["anchor"]["text"]) or any(not tilefit.fits(f["text"]) for f in s["fact_pool"])):
        bad.append("tile_fit: a tile does not fit")
    return bad


if __name__ == "__main__":
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    sets = list(db["match_v1_sets"].find({"status": "published"}, {"_id": 0}))
    broken = {s["set_id"]: b for s in sets if (b := check(s))}
    out = {"at": datetime.now(timezone.utc).isoformat(), "published": len(sets), "broken": broken, "flag": "P113"}
    Path("/app/memory/product/phase110/match_health.json").write_text(json.dumps(out, indent=1))
    print("published", len(sets), "broken", len(broken))
