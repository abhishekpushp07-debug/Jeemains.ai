"""Phase 126 Q-12606: snapshot the MH state view, the MCC / NEET predict and the JEE Rank responses, then diff (must be 0).
    python3 snap126.py save | diff"""
import hashlib
import json
import sys

import requests

B = "http://localhost:8001/api"
CALLS = ["/rank/neet/state?state=MH&course=MBBS", "/rank/neet/state?state=MH&course=BDS", "/rank/meta", "/rank/cutoff/options",
         "/rank/predict?exam=NEET&rank=25000", "/rank/predict?exam=JEE&rank=15000", "/rank/predict?exam=JEE_MAIN&rank=15000&category=OPEN",
         "/rank/x/NEET/meta", "/rank/colleges?exam=NEET&limit=50", "/rank/colleges?exam=JEE&limit=50"]
P = "/app/memory/product/phase126/snap_before.json"
P130_KEYS = {"rank_type", "category_map", "source_kind", "rank_ask", "andaza", "pages"}


def snap():
    out = {}
    for c in CALLS:
        r = requests.get(B + c, timeout=60)
        body = r.content
        if c.startswith("/rank/neet/state?"):  # P130 adds keys only (rank type, category map, andaza cells beside official ones): the official answer must be byte-equal
            j = {k: v for k, v in r.json().items() if k not in P130_KEYS}
            body = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode()
        out[c] = [r.status_code, hashlib.sha256(body).hexdigest()]
    return out


if sys.argv[1] == "save":
    json.dump(snap(), open(P, "w"), indent=1)
    print("saved", len(CALLS))
else:
    a, b = json.load(open(P)), snap()
    d = [c for c in CALLS if a[c] != b[c]]
    print("diffs", len(d), d)
