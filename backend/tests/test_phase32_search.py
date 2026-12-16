# Phase 32 search (root's iteration_34 fix): the index's aliases + the app's own search, on the live index.
import json
import os
import shutil
import subprocess
from pathlib import Path

import pytest
import requests
from dotenv import load_dotenv

from features.colleges.router import SHARED, initials

load_dotenv("/app/frontend/.env")
API = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
FRONT = Path(__file__).resolve().parents[2] / "frontend"


def test_initials():
    assert initials("R V College of Engineering") == "rvce"
    assert initials("BMS College of Engineering") == "bmsce"
    assert initials("IIT Bombay") == "iitb"
    assert initials("P.E.S.College of Engineering") == "pesce"
    assert initials("Delhi Technological University") == "dtu"


def test_index_aliases_unique_and_tiny():
    r = requests.get(f"{API}/colleges/index", timeout=30)
    rows = {c["id"]: c for c in r.json()["colleges"]}
    assert "rvce" in rows["r-v-college-of-engineering"]["aliases"]
    assert "bmsce" in rows["bms-college-of-engineering"]["aliases"]
    for i, a in [("iit-bombay", "iitb"), ("nit-trichy", "nitt"), ("nit-surathkal", "nitk"), ("bits-pilani", "bits"), ("dtu-delhi", "dtu")]:
        assert a in rows[i]["aliases"], (i, rows[i]["aliases"])
    owners = {}
    for c in rows.values():
        for a in c["aliases"]:
            owners.setdefault(a, []).append(c["id"])
    shared = {a for v in SHARED.values() for a in v}  # Phase 43b: "vit" (VIT Vellore) is also Vemana's own initials; search ranks the 200-list college first
    assert not {a: v for a, v in owners.items() if len(v) > 1 and a not in shared}, "an alias must point at one college"
    assert "iitb" not in rows["iit-bhilai"]["aliases"]
    assert len(r.content) < 120_000  # all 379 colleges, aliases included


@pytest.mark.skipif(not shutil.which("node"), reason="node not installed")
def test_app_search_cases(tmp_path):
    idx = tmp_path / "index.json"
    idx.write_text(json.dumps(requests.get(f"{API}/colleges/index", timeout=30).json()))
    med = tmp_path / "index_med.json"
    med.write_text(json.dumps(requests.get(f"{API}/colleges/index?stream=medical", timeout=30).json()))
    p = subprocess.run(["node", "--test", "src/colleges/search.test.mjs"], cwd=FRONT, env={**os.environ, "COLLEGES_INDEX": str(idx), "COLLEGES_INDEX_MED": str(med)},
                       capture_output=True, text=True, timeout=120)
    assert p.returncode == 0, p.stdout[-3000:] + p.stderr[-2000:]
    assert "fail 0" in p.stdout
