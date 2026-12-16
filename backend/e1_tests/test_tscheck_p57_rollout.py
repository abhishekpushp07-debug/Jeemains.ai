"""Phase 57: engineering 1-50 v2 rollout. Read-only, real server."""
import json
import statistics

import httpx

B = "http://localhost:8001/api"
P = "/app/memory/product/phase57/"
ROWS = json.load(open(P + "batch1.json")) + json.load(open(P + "batch2.json"))


def get(cid):
    r = httpx.get(f"{B}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.text[:200])
    return r.json()


def test_batch_report_metrics():
    assert len(ROWS) == 44
    for k in ["sections", "facility_segments", "facts", "dropped", "usd", "refusals"]:
        assert all(k in r for r in ROWS), k
    assert statistics.median(r["facility_segments"] for r in ROWS) >= 5
    assert max(r["usd"] for r in ROWS) <= 0.05


def test_all_rollout_colleges_v2_chips_clean():
    bad = []
    for r in ROWS:
        d = get(r["college"])
        e = d.get("eng")
        if not e or not e.get("type_chip") or not e.get("chips"):
            bad.append((r["college"], "no eng"))
            continue
        st = next((s for s in d["stories"] if s["key"] == "hostel_life"), None)
        for t in (st or {}).get("data", {}).get("tabs", []):
            for g in t.get("segments", []):
                for c in g.get("chips", []):
                    if c.strip().lower() in g["title"].lower():
                        bad.append((r["college"], g["title"], c))
    assert not bad, bad[:10]
