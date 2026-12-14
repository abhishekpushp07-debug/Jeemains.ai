import uuid, time, httpx
API = "http://localhost:8001/api"

def test_index_and_samples():
    r = httpx.get(f"{API}/colleges/index", timeout=30); assert r.status_code == 200
    d = r.json(); assert d["count"] == 379 and len(d["colleges"]) == 379
    by = {c["id"]: c for c in d["colleges"]}
    assert by["iit-bombay"]["nirf"] == 3 and by["nit-trichy"]["nirf"] == 9
    assert by["iit-bombay"]["has_content"] and by["nit-trichy"]["has_content"] and by["r-v-college-of-engineering"]["has_content"]

def test_iit_bombay_detail_and_unknown():
    d = httpx.get(f"{API}/colleges/iit-bombay", timeout=30).json()
    assert d["hero"]["credit"]["author"] and len(d["sections"]) >= 10 and d["sources"]
    assert httpx.get(f"{API}/colleges/tscheck-nope").status_code == 404

def test_iit_delhi_no_content():
    r = httpx.get(f"{API}/colleges/iit-delhi", timeout=30); assert r.status_code == 200

def _guest():
    g = "tscheck-p32-" + uuid.uuid4().hex[:10]
    httpx.post(f"{API}/guest", json={"guest_id": g}, timeout=30); return g

def test_dream_set_change_remove_and_auth():
    assert httpx.get(f"{API}/colleges/dream/me").status_code in (401, 403)
    h = {"X-Guest-Id": _guest()}; t = int(time.time()*1000)
    r = httpx.put(f"{API}/colleges/dream/me", json={"college_id": "nit-trichy", "at": t}, headers=h); assert r.status_code == 200 and r.json()["college"]["short"]
    r = httpx.put(f"{API}/colleges/dream/me", json={"college_id": "iit-bombay", "at": t+1}, headers=h); assert r.json()["college_id"] == "iit-bombay"
    assert httpx.get(f"{API}/colleges/dream/me", headers=h).json()["college_id"] == "iit-bombay"
    r = httpx.put(f"{API}/colleges/dream/me", json={"college_id": None, "at": t+2}, headers=h); assert r.json()["college_id"] is None
    assert httpx.put(f"{API}/colleges/dream/me", json={"college_id": "tscheck-bad", "at": t+3}, headers=h).status_code == 404

def test_guest_dream_merge_on_create():
    g = _guest(); t = int(time.time()*1000)
    assert httpx.put(f"{API}/colleges/dream/me", json={"college_id": "r-v-college-of-engineering", "at": t}, headers={"X-Guest-Id": g}).status_code == 200
    import random
    for n in random.sample(range(3000, 9999), 200):
        phone = f"600000{n}"
        r = httpx.post(f"{API}/account/create", json={"name": "Tscheck Pthirtytwo", "phone": phone, "pin": "4826", "pin2": "4826", "guest_id": g, "exam": "JEE"}, timeout=30)
        if r.status_code != 409: break
    assert r.status_code in (200, 201), r.text
    tok = r.json()["token"]
    d = httpx.get(f"{API}/colleges/dream/me", headers={"Authorization": f"Bearer {tok}"}).json()
    assert d["college_id"] == "r-v-college-of-engineering"
    m = httpx.post(f"{API}/account/merge", json={"guest_id": g}, headers={"Authorization": f"Bearer {tok}"}).json()
    assert m.get("merged") is False
    from pymongo import MongoClient; import os; from dotenv import load_dotenv; load_dotenv("/app/backend/.env")
    MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]].accounts.update_many({"phone": {"$regex": phone}}, {"$set": {"is_test": True}})

def test_iit_bombay_cutoffs_match_rank_api():
    d = httpx.get(f"{API}/colleges/iit-bombay", timeout=30).json()
    row = next(r for r in d["sections"]["cutoffs"]["data"]["rows"] if r["branch"] == "Computer Science and Engineering" and r["category"] == "GEN" and "Gender-neutral" in r["path"])
    rk = httpx.post(f"{API}/rank/x/adv/college", json={"id": "1", "rank": 50}, timeout=30).json()
    cse = next(r for r in rk["rows"] if r.get("branch") == "Computer Science and Engineering" and "Gender-neutral" in r["path"])
    assert row["closing_rank"] == cse["final"]["close"]
    assert d["sections"]["placements"]["status"] != "published"
