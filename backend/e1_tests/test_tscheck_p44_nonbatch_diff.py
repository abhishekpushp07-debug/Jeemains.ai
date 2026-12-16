"""Phase 44 JRN-612: non-batch colleges' API answer identical to the pre-import snapshot (read-only)."""
import gzip, json

import httpx

API = "http://localhost:8001/api/colleges/"
SNAP = "/app/memory/product/phase44/proof/before_44.jsonl.gz"
BATCH = {c["id"] for c in json.load(open("/app/backend/data/colleges/lists/engineering_top200.json"))["colleges"][:25]} | {"aiims-delhi-new-delhi", "madras-medical-college-and-government-general-hospital-chenn"}  # photo re-run in phase 44 fix


def test_non_batch_unchanged():
    rows = [json.loads(l) for l in gzip.open(SNAP, "rt")]
    changed, n = [], 0
    with httpx.Client(timeout=60) as c:
        for r in rows:
            if "id" not in r or r["id"] in BATCH:
                continue
            n += 1
            got = c.get(API + r["id"])
            assert got.status_code == 200, r["id"]
            if got.json() != r["body"]:
                changed.append(r["id"])
    assert n > 300 and changed == [], (n, changed[:10])
