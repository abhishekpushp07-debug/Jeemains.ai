# Phase 42c (REQ-1028, 1030): medical aliases by name, the Top rail's list order, and search speed with 900 rows (node).
import json
import subprocess
from pathlib import Path

import requests

from features.colleges.router import aliases, list_order

FRONT = Path(__file__).resolve().parents[2] / "frontend"
API = "http://localhost:8001/api/colleges"


def test_medical_aliases_by_name_and_city():
    rows = [{"id": "a", "name": "All India Institute of Medical Sciences, Delhi", "short": "AIIMS Delhi", "city": "New Delhi", "type": "Govt Medical"},
            {"id": "b", "name": "All India Institute of Medical Sciences, Bhopal", "short": "AIIMS Bhopal", "city": "Bhopal", "type": "Govt Medical"},
            {"id": "c", "name": "Christian Medical College", "short": "CMC", "city": "Vellore", "type": "Private Medical"},
            {"id": "d", "name": "Maulana Azad Medical College", "short": "MAMC", "city": "New Delhi", "type": "Govt Medical"}]
    al = aliases(rows)
    assert "aiimsdelhi" in al["a"] and "aiimsdelhi" not in al["b"] and "cmcvellore" in al["c"] and "mamc" in al["d"]


def test_top_rail_list_order_in_the_index():
    pos = list_order("engineering")
    assert pos["iit-madras"] == 1 and pos["iit-bombay"] == 3 and all(isinstance(v, int) for v in pos.values())
    rows = requests.get(f"{API}/index", params={"stream": "engineering"}, timeout=60).json()["colleges"]
    ids = {c["id"] for c in rows}  # Phase 43b: a "new" list entry counts once its college exists (the pilot imports)
    assert {c["id"]: c["list_pos"] for c in rows if "list_pos" in c} == {k: v for k, v in pos.items() if k in ids}


def test_search_under_50ms_with_900_rows(tmp_path):
    f = tmp_path / "index.json"
    f.write_text(requests.get(f"{API}/index", params={"stream": "engineering"}, timeout=60).text)
    r = subprocess.run(["node", "--experimental-strip-types", "--no-warnings", "--test", "src/colleges/search.perf.test.mjs"], cwd=FRONT,
                       env={"PATH": "/usr/bin:/bin:/usr/local/bin", "COLLEGES_INDEX": str(f)}, capture_output=True, text=True, timeout=120)
    assert r.returncode == 0, r.stdout[-1500:] + r.stderr[-500:]
