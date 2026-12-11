"""T1 iteration 204: preview-server NEET session (neet on, logged; set back off at the end; nothing deleted).

    python3 tests/t1_wc204_neet_session.py
API checks with neet on and no chapter approved, then E1's witcircle_p4_check.py and witcircle_p56_check.py."""
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path

import requests
from dotenv import dotenv_values
from pymongo import MongoClient

ENV = dict(line.split("=", 1) for line in Path("/app/frontend/.env").read_text().splitlines() if "=" in line and not line.startswith("#"))
URL = ENV["EXPO_PUBLIC_BACKEND_URL"].strip().strip('"').rstrip("/")
BENV = dotenv_values("/app/backend/.env")
DB = MongoClient(BENV["MONGO_URL"])[BENV["DB_NAME"]]
BY = "qa-preview testing agent"
WC = {"X-WC-Build": "1", "X-WC-Type": "neet.12"}
res = []


def check(name, ok, detail=""):
    res.append((name, bool(ok)))
    print(("PASS " if ok else "FAIL ") + name + ("" if ok else f"  [{str(detail)[:300]}]"), flush=True)


def switch(on):
    DB.wc_settings.update_one({"_id": "switches"}, {"$set": {"neet": on}}, upsert=True)
    DB.wc_switch_log.insert_one({"changes": {"neet": on}, "at": datetime.now(timezone.utc), "by": BY})


approved_before = DB.wc_neet_chapters.count_documents({"on": True})
print("approved NEET chapters before:", approved_before)
switch(True)
time.sleep(33)
try:
    sw = requests.get(URL + "/api/app/switches").json()["witcircle"]
    check("switches: neet true", sw["neet"] is True, sw)
    r = requests.get(URL + "/api/rf/catalog", params={"exam": "NEET"}, headers=WC)
    check("marked NEET catalog 200", r.status_code == 200, r.status_code)
    check("marked NEET catalog lists no subject while none approved", r.status_code == 200 and not r.json().get("subjects"), r.text[:200])
    check("unmarked NEET catalog still 410", requests.get(URL + "/api/rf/catalog", params={"exam": "NEET"}).status_code == 410)
    check("unmarked JEE catalog 200", requests.get(URL + "/api/rf/catalog", params={"exam": "JEE"}).status_code == 200)
    rk = requests.get(URL + "/api/rank/neet", headers=WC)
    check("marked /api/rank/neet 200 with no table on", rk.status_code == 200 and rk.json().get("tables") == [], (rk.status_code, rk.text[:200]))
    check("unmarked /api/rank/neet 410", requests.get(URL + "/api/rank/neet").status_code == 410)
    c = requests.get(URL + "/api/rf/cards", params={"exam": "NEET", "subject": "Biology", "limit": 2}, headers=WC)
    total = c.json().get("total") if c.status_code == 200 else None
    check("marked public /api/rf/cards NEET Biology lists no UNAPPROVED cards", c.status_code != 200 or total == 0, f"status {c.status_code}, total {total}, chapters {[i.get('chapter') for i in c.json().get('items', [])] if c.status_code == 200 else ''}")
    c2 = requests.get(URL + "/api/rf/cards", params={"subject": "Biology", "limit": 2}, headers={"X-WC-Build": "1"})
    check("marked /api/rf/cards subject=Biology (no exam) lists no unapproved cards", c2.status_code != 200 or c2.json().get("total") == 0, f"{c2.status_code} total {c2.json().get('total') if c2.status_code == 200 else ''}")
    sf = requests.get(URL + "/api/rf/catalog", params={"exam": "NEET"}, headers={"X-WC-Build": "1", "X-WC-Type": "neet.12"})
    safe_doc = DB.wc_settings.find_one({"_id": "switches"}) or {}
    print("switch doc safe:", safe_doc.get("safe"))
finally:
    pass
for script in ("witcircle_p4_check.py", "witcircle_p56_check.py"):
    print("=== running", script, flush=True)
    out = subprocess.run(["python3", f"/app/tests/{script}"], capture_output=True, text=True, timeout=1500)
    lines = [ln for ln in out.stdout.splitlines() if not ln.startswith("PASS")]
    print("\n".join(lines[-25:]), out.stderr[-800:] if out.returncode else "", flush=True)
    switch(True)
    time.sleep(33)
switch(False)
print("neet set back to false; approved NEET chapters now:", DB.wc_neet_chapters.count_documents({"on": True}))
bad = [n for n, ok in res if not ok]
print(f"RESULT {len(res) - len(bad)}/{len(res)} passed; failed: {bad}")
