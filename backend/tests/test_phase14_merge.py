# Phase 14: guest rewards merge into a new account exactly once (throwaway 60000006xx / 5172)
import os, random, time, uuid
import requests
from dotenv import load_dotenv
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from phones import free_phone  # noqa: E402

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + "/api"
PICKS = [{"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}]


def test_guest_xp_merges_once():
    gid = f"rf-test-{uuid.uuid4().hex[:12]}"
    H = {"X-Guest-Id": gid}
    s = requests.post(f"{BASE}/rf/sessions", headers=H, json={"exam": "JEE", "request_id": uuid.uuid4().hex, "picks": PICKS, "count": 30}).json()
    res = [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 2000} for c in s["cards"][:3]]
    time.sleep(1)  # P116 triage (stale): Phase 71's wall-clock check needs >= 0.5 s a counted answer since the round began
    done = requests.post(f"{BASE}/rf/sessions/{s['id']}/complete", headers=H, json={"results": res}).json()
    assert done["reward"]["xp"] == 30 and done["reward"]["coins"] == 6
    phone = free_phone()
    r = requests.post(f"{BASE}/account/create", json={"name": "TEST Merge", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE"})
    if r.status_code != 200:
        r = requests.post(f"{BASE}/account/signin", json={"phone": phone, "pin": "5172"})
    assert r.status_code == 200, r.text
    tok = r.json()["token"]
    A = {"Authorization": f"Bearer {tok}"}
    before = requests.get(f"{BASE}/rf/profile", headers=A).json()["xp"]
    m1 = requests.post(f"{BASE}/account/merge", headers=A, json={"guest_id": gid, "exam": "JEE"})
    m2 = requests.post(f"{BASE}/account/merge", headers=A, json={"guest_id": gid, "exam": "JEE"})
    print(m1.status_code, m1.text[:300], m2.text[:200])
    after = requests.get(f"{BASE}/rf/profile", headers=A).json()
    assert after["xp"] == before + 30, (before, after["xp"])
    g = requests.get(f"{BASE}/rf/profile", headers=H).json()
    assert g["xp"] == 0
