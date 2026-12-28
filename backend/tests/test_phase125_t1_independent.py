"""Phase 125 T1 independent checks (iteration 106): re-download 3 stored originals, hash; register.md blocked-state rows; meta API on public URL."""
import hashlib
import json
import os
import re

import pytest
import requests
from dotenv import load_dotenv

load_dotenv("/app/frontend/.env")
BASE = os.environ["EXPO_PUBLIC_BACKEND_URL"].rstrip("/") + "/api"
D = "/app/memory/product/phase125"
REG = json.load(open(f"{D}/register.json"))["files"]


# JRN-12502: 3 picks chosen differently from the main suite (largest, smallest, a non-pdf/index if any)
def test_three_originals_hash_back():
    from features.storage import supa
    if not supa.configured():
        pytest.skip("storage not configured")
    st = [f for f in REG if f.get("stored") and f.get("object") and f.get("sha256")]
    st.sort(key=lambda f: f["bytes"])
    picks = [st[0], st[len(st) // 2], st[-1]]
    for f in picks:
        b = supa.get("research-cache", f["object"], timeout=120)
        h = hashlib.sha256(b).hexdigest() if b else None
        print(f["state"], f["object"], f["bytes"], len(b or b""), h == f["sha256"])
        assert b and len(b) == f["bytes"] and h == f["sha256"]


# REQ-12505: register.md lists every blocked state with a doc to look for
def test_register_md_blocked_states():
    t = open(f"{D}/register.md").read()
    for s in ("KA", "GJ", "UP", "RJ", "PB", "MP"):
        rows = [l for l in t.splitlines() if re.search(rf"\b{s}\b", l)]
        print(s, rows[:2])
        assert rows, s


# REQ-12504: fetched rows only from official hosts
def test_fetched_hosts():
    hosts = sorted({f["url"].split("/")[2] for f in REG if f["outcome"] == "fetched"})
    print(hosts)
    assert not any(k in h for h in hosts for k in ("shiksha", "collegedunia", "careers360", "collegedekho", "getmyuni"))


# REQ-12508 via public URL
def test_meta_public():
    r = requests.get(f"{BASE}/rank/neet/state/meta", timeout=30)
    assert r.status_code == 200
    assert sorted(s["code"] for s in r.json()["states"] if s["on"]) == ["BR", "DL", "KL", "MH", "MP", "PB", "RJ", "TN", "WB"]  # DL + RJ since P130  # MP + PB since P129  # KL since P126, WB since P127, TN since P128


# REQ-12506: no API source references the hints collection
def test_hints_not_read_anywhere():
    import subprocess
    out = subprocess.run(["grep", "-rl", "sq2025_hints", "/app/backend/features", "/app/backend/server.py"], capture_output=True, text=True).stdout
    print(out)
    assert out.strip() == ""
