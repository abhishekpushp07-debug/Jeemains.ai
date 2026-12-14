# Phase 22 Rank World + Meri details API tests via public URL (T1)
import os, time, uuid, random
import pytest, requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/frontend/.env')
load_dotenv('/app/backend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api'
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]


def ip():
    return f"10.{random.randint(1,250)}.{random.randint(1,250)}.{random.randint(1,250)}"


def guest():
    g = "t22" + uuid.uuid4().hex[:12]
    r = requests.get(f"{BASE}/rf/shop", headers={"X-Guest-Id": g})
    assert r.status_code == 200, r.text
    return g


def G(g):
    return {"X-Guest-Id": g}


JEE = {"marks": "187", "pct": "", "rank": "", "level": "normal", "category": "OBC-NCL", "female": False, "pwd": False, "state": "Bihar"}


# --- estimate / percentile / chart / meta
class TestRankMaths:
    def test_meta(self):
        r = requests.get(f"{BASE}/rank/meta")
        assert r.status_code == 200
        print(str(r.json())[:300])

    def test_chart_50(self):
        r = requests.get(f"{BASE}/rank/chart", params={"category": "GEN", "pwd": "false"})
        assert r.status_code == 200
        items = r.json()["items"]
        assert len(items) == 50
        assert items[0]["pct"] == 99.9 and items[-1]["pct"] == 80
        ranks = {round(x["pct"], 1): x["rank"] for x in items}
        print({k: ranks[k] for k in (99.9, 99.0, 90.0, 80.0)})
        assert ranks[99.9] == 1537 and ranks[99.0] == 15282 and ranks[90.0] == 147301 and ranks[80.0] == 296056

    def test_chart_category_changes(self):
        a = requests.get(f"{BASE}/rank/chart", params={"category": "GEN"}).json()["items"]
        b = requests.get(f"{BASE}/rank/chart", params={"category": "SC"}).json()["items"]
        assert a[0]["rank"] != b[0]["rank"]
        bad = requests.get(f"{BASE}/rank/chart", params={"category": "XX"})
        assert bad.status_code == 422

    def test_estimate_187(self):
        r = requests.post(f"{BASE}/rank/estimate", json={"marks": 187, "level": "normal", "category": "GEN", "pwd": False})
        assert r.status_code == 200, r.text
        d = r.json()
        crl = d["result"]["crl"]
        mid = (crl[0] + crl[1]) / 2
        print("187 normal", d["result"]["percentile"], crl, d["result"].get("spread"))
        assert abs(mid - 11480) < 1500
        assert len(d["levels"]) == 3

    def test_estimate_category_pwd(self):
        r = requests.post(f"{BASE}/rank/estimate", json={"marks": 150, "level": "tough", "category": "OBC-NCL", "pwd": True})
        assert r.status_code == 200
        res = r.json()["result"]
        assert res.get("cat_rank") and res.get("pwd_rank")

    @pytest.mark.parametrize("m", [-76, 301, 1000])
    def test_estimate_bad_marks(self, m):
        r = requests.post(f"{BASE}/rank/estimate", json={"marks": m, "level": "normal", "category": "GEN", "pwd": False})
        assert r.status_code == 422

    @pytest.mark.parametrize("m", [-75, 300, 0])
    def test_estimate_edge_marks(self, m):
        r = requests.post(f"{BASE}/rank/estimate", json={"marks": m, "level": "normal", "category": "GEN", "pwd": False})
        assert r.status_code == 200, r.text

    def test_percentile(self):
        r = requests.post(f"{BASE}/rank/percentile", json={"percentile": 95.0, "category": "GEN", "pwd": False})
        assert r.status_code == 200, r.text
        assert "result" in r.json()
        bad = requests.post(f"{BASE}/rank/percentile", json={"percentile": 101, "category": "GEN", "pwd": False})
        assert bad.status_code == 422


# --- Meri details
class TestDetails:
    def test_guest_put_get_newest_wins(self):
        g = guest()
        assert requests.get(f"{BASE}/profile/rank-details", headers=G(g)).json() == {"jee": None, "at": 0}
        now = time.time() * 1000
        r = requests.put(f"{BASE}/profile/rank-details", headers=G(g), json={"jee": JEE, "at": now})
        assert r.status_code == 200 and r.json()["jee"]["marks"] == "187"
        old = dict(JEE, marks="100")
        r = requests.put(f"{BASE}/profile/rank-details", headers=G(g), json={"jee": old, "at": now - 5000})
        assert r.json()["jee"]["marks"] == "187"
        # removal, then older save can't bring it back
        r = requests.put(f"{BASE}/profile/rank-details", headers=G(g), json={"jee": None, "at": now + 1000})
        assert r.json()["jee"] is None
        r = requests.put(f"{BASE}/profile/rank-details", headers=G(g), json={"jee": JEE, "at": now + 500})
        assert r.json()["jee"] is None
        assert requests.get(f"{BASE}/profile/rank-details", headers=G(g)).json()["jee"] is None
        DB.rank_details.delete_one({"_id": f"g:{g}"})

    @pytest.mark.parametrize("field,val,msg", [
        ("marks", "301", "JEE Main marks −75 se 300 ke beech poore ank mein daalo."),
        ("marks", "12.5", "JEE Main marks −75 se 300 ke beech poore ank mein daalo."),
        ("pct", "100.1", "Percentile 0 se 100 ke beech daalo."),
        ("rank", "0", "JEE Main rank 1 se 20,00,000 ke beech poore ank mein daalo."),
        ("rank", "2000001", "JEE Main rank 1 se 20,00,000 ke beech poore ank mein daalo."),
    ])
    def test_validation_hinglish(self, field, val, msg):
        g = guest()
        r = requests.put(f"{BASE}/profile/rank-details", headers=G(g), json={"jee": dict(JEE, **{field: val}), "at": time.time() * 1000})
        assert r.status_code == 422
        assert msg in r.text, r.text

    def test_no_identity(self):
        r = requests.get(f"{BASE}/profile/rank-details")
        assert r.status_code in (400, 401, 403, 422)
        r = requests.get(f"{BASE}/profile/rank-details", headers={"X-Guest-Id": "short"})
        assert r.status_code in (400, 401, 403, 422)

    def test_guest_merge_on_signup(self):
        g = guest()
        requests.put(f"{BASE}/profile/rank-details", headers=G(g), json={"jee": JEE, "at": time.time() * 1000})
        phone = None
        for _ in range(200):
            p = f"600000{random.randint(2000,9999):04d}"
            if not DB.accounts.find_one({"phone": p, "deleted_at": None}):
                phone = p; break
        r = requests.post(f"{BASE}/account/create", headers={"X-Forwarded-For": ip()},
                          json={"name": "Tscheck User", "phone": phone, "pin": "1234", "pin2": "1234", "guest_id": g})
        assert r.status_code == 201, r.text
        DB.accounts.update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
        tok = r.json().get("token")
        print("create resp keys", list(r.json().keys()), r.json().get("merge"))
        d = requests.get(f"{BASE}/profile/rank-details", headers={"Authorization": f"Bearer {tok}"}).json()
        assert d["jee"] and d["jee"]["marks"] == "187" and d["jee"]["state"] == "Bihar"
        # account put/get
        now = time.time() * 1000 + 10
        r = requests.put(f"{BASE}/profile/rank-details", headers={"Authorization": f"Bearer {tok}"}, json={"jee": dict(JEE, marks="200"), "at": now})
        assert r.json()["jee"]["marks"] == "200"

    def test_health_content(self):
        r = requests.get(f"{BASE}/health/content")
        assert r.status_code == 200
        print(r.json())
        assert r.json().get("status") == "ok"
