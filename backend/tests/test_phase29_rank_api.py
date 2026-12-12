# Phase 29 Rank tools API (TARGET MARKS, COLLEGE COMPARE, Dream colleges on the account + guest merge) via the public URL.
import os
import random
import re
import time
import uuid
import zlib

import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api'
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]
WHO = {"category": "OBC-NCL", "female": True, "pwd": False, "state": "Rajasthan"}


def guest():
    g = "t29" + uuid.uuid4().hex[:12]
    assert requests.get(f"{BASE}/rf/shop", headers={"X-Guest-Id": g}, timeout=30).status_code == 200
    return g


def dream(i, need=180.0):
    return {"id": f"jee-{i}", "exam": "jee", "college": f"NIT {i}", "branch": "Computer Science", "need": need, "range": [170, 195], "note": "R5 closing 9,000 CRL", "at": time.time() * 1000}


def pdf_text(raw: bytes) -> str:
    out = [raw.decode("latin-1")]
    for m in re.finditer(rb"stream\r?\n(.*?)\r?\nendstream", raw, re.S):
        try:
            out.append(zlib.decompress(m.group(1)).decode("latin-1"))
        except zlib.error:
            pass
    return "\n".join(out)


def test_target_compare_and_pdf():
    t = requests.post(f"{BASE}/rank/target/jee", json={"inst": 0, **WHO}, timeout=30).json()
    assert t["college"]["short"] and t["rows"] and set(t["rows"][0]["final"]["marks"]) == {"tough", "normal", "easy"}
    assert requests.post(f"{BASE}/rank/target/jee", json={"inst": 99999, **WHO}, timeout=30).status_code == 404
    r = t["rows"][0]
    c = requests.post(f"{BASE}/rank/compare", json={"items": [{"exam": "jee", "id": f"jee-{r['prog']}", "prog": r["prog"], "quota": r["quota"], "gender": r["gender"], "path": r["path"]}]}, timeout=30).json()
    assert c["items"][0]["title"] == t["college"]["short"] and c["notes"]
    cc = requests.post(f"{BASE}/rank/compare/colleges", json={"items": [{"exam": "jee", "id": "0"}, {"exam": "jee", "id": "1"}], **WHO}, timeout=30).json()
    assert len(cc["items"]) == 2 and cc["items"][0]["easiest"]
    assert requests.post(f"{BASE}/rank/compare/colleges", json={"items": [{"exam": "comedk", "id": "E001"}], **WHO}, timeout=30).status_code == 200  # Phase 30: COMEDK ported
    p = requests.post(f"{BASE}/rank/pdf/target/jee", json={"inst": 0, **WHO}, timeout=60)
    assert p.status_code == 200 and "WitCards-" in p.headers["content-disposition"]
    text = pdf_text(p.content)
    assert ("jee" + "live") not in text.lower() and "Wit Cards" in text and "estimate" in text


def test_dreams_saved_merged_and_limited():
    g = guest()
    H = {"X-Guest-Id": g}
    assert requests.get(f"{BASE}/rank/dream", headers=H, timeout=30).json() == {"dreams": [], "mocks": [], "cheered": []}
    a = requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": [dream(1), dream(2)], "base": []}, timeout=30).json()
    assert [d["id"] for d in a["dreams"]] == ["jee-1", "jee-2"]
    # another phone that saw [1, 2] removes 1 and adds 3: 2 and 3 stay
    b = requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": [dream(2), dream(3)], "base": ["jee-1", "jee-2"]}, timeout=30).json()
    assert [d["id"] for d in b["dreams"]] == ["jee-2", "jee-3"]
    assert requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": [dream(4), dream(4)], "base": []}, timeout=30).status_code == 400
    # Phase 30 (root's decision): COMEDK / BITSAT dreams are allowed now; exams the reference Dream does not offer still 422
    assert requests.put(f"{BASE}/rank/dream/dreams", headers=H, json={"dreams": [dict(dream(5), exam="adv")], "base": []}, timeout=30).status_code == 422
    assert requests.post(f"{BASE}/rank/dream/cheered", headers=H, json={"ids": ["jee-2"]}, timeout=30).json() == {"ok": True}
    assert requests.get(f"{BASE}/rank/dream", headers=H, timeout=30).json()["cheered"] == ["jee-2"]


def test_guest_dreams_move_once_on_signup():
    g = guest()
    requests.put(f"{BASE}/rank/dream/dreams", headers={"X-Guest-Id": g}, json={"dreams": [dream(7), dream(8)], "base": []}, timeout=30)
    phone = next(p for p in (f"600000{random.randint(2000, 9999):04d}" for _ in range(200)) if not DB.accounts.find_one({"phone": p, "deleted_at": None}))
    r = requests.post(f"{BASE}/account/create", headers={"X-Forwarded-For": f"10.{random.randint(1, 250)}.{random.randint(1, 250)}.{random.randint(1, 250)}"},
                      json={"name": "Tscheck Dream", "phone": phone, "pin": "1234", "pin2": "1234", "guest_id": g}, timeout=30)
    assert r.status_code == 201, r.text
    DB.accounts.update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
    A = {"Authorization": f"Bearer {r.json()['token']}"}
    got = requests.get(f"{BASE}/rank/dream", headers=A, timeout=30).json()
    assert [d["id"] for d in got["dreams"]] == ["jee-7", "jee-8"]
    # the same guest id never merges twice: a later merge call adds nothing
    requests.put(f"{BASE}/rank/dream/dreams", headers={"X-Guest-Id": g}, json={"dreams": [dream(9)], "base": []}, timeout=30)
    requests.post(f"{BASE}/account/merge", headers=A, json={"guest_id": g, "exam": "JEE"}, timeout=30)
    again = requests.get(f"{BASE}/rank/dream", headers=A, timeout=30).json()
    assert [d["id"] for d in again["dreams"]] == ["jee-7", "jee-8"]
