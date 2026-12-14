import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
import httpx
B="http://localhost:8001"; T="TEST-neet-g6-series"
def own():
    c=httpx.Client(base_url=B,timeout=20)
    r=c.post("/api/auth/login",json={"email":"preview-owner@neetlive.ai","password":os.environ['ADMIN_PASSWORD']}); assert r.status_code==200
    c.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items()); return c
from datetime import datetime, timedelta, timezone
def fixture_days():
    """The G6 TEST series rolls: 3 days from today (IST), re-made by scripts/neetlive/seed_preview_g6.py each new IST day."""
    t=(datetime.now(timezone.utc)+timedelta(hours=5,minutes=30)).date()
    return [(t+timedelta(days=i)).isoformat() for i in range(4)]
def test_public_days():
    r=httpx.get(B+"/api/series/all-india-neet/days"); print("DAYS",r.status_code,r.headers.get("cache-control"),r.text[:300])
    assert r.status_code==200 and "public" in r.headers["cache-control"]
    d=r.json()["data"] if "data" in r.json() else r.json()
    assert d["days"][0]["date"]=="2027-02-01" and d["placeholder"]
    s=r.text.lower(); assert "phone" not in s and "email" not in s
def test_owner_test_series_days():
    d=own().get(f"/api/admin/master/series/{T}").json()["data"]; D=fixture_days()
    assert [x["date"] for x in d["slots"]]==D[:3], ("fixture is from another IST day: re-run seed_preview_g6.py", [x["date"] for x in d["slots"]])
    assert d["slots"][0]["opened"] and d["last_start"]=="20:59"
def test_owner_refusals_and_edit_restore():
    c=own(); D=fixture_days()
    r=c.put(f"/api/admin/master/series/{T}",json={"first_date":D[1]}); print("OPENED",r.status_code,r.text[:200])
    assert r.status_code==409 and "opened" in r.text
    r=c.put(f"/api/admin/master/series/{T}",json={"first_date":"20270201"}); print("MALF",r.status_code,r.text[:200]); assert r.status_code==422
    # valid later change on TEST: extend to 4 days then restore 3
    r=c.put(f"/api/admin/master/series/{T}",json={"days":4}); print("EDIT",r.status_code,r.text[:200]); assert r.status_code==200
    d=c.get(f"/api/admin/master/series/{T}").json()["data"]; assert d["last_date"]==D[3]
    r=c.put(f"/api/admin/master/series/{T}",json={"days":3}); assert r.status_code==200
    d=c.get(f"/api/admin/master/series/{T}").json()["data"]; assert d["last_date"]==D[2] and d["slots"][0]["set_id"]
def test_real_editor_refusals_no_write():
    c=own(); ed=c.get("/api/admin/master/series/all-india-neet-2026-27/dates").json()["data"]
    v=ed["version"]; dates=[x["date"] for x in ed["days"]]
    print("EDITOR",ed["last_start"] if "last_start" in ed else ed.get("latest_start"),v,dates[:2])
    r=c.put("/api/admin/master/series/all-india-neet-2026-27/dates",json={"dates":dates,"version":v-1}); print("STALE",r.status_code,r.text[:200]); assert r.status_code==409
    r=c.put("/api/admin/master/series/all-india-neet-2026-27/dates",json={"dates":["20270201"]+dates[1:],"version":v}); print("MALF2",r.status_code,r.text[:200]); assert r.status_code==422
    ed2=c.get("/api/admin/master/series/all-india-neet-2026-27/dates").json()["data"]; assert ed2["version"]==v
def test_earlier_gates():
    h=httpx.get(B+"/api/health").json(); print("HEALTH",str(h)[:300]); assert "neetlive.ai" in str(h) and "'storage_root_ok': True" in str(h)
    assert httpx.get(B+"/api/openapi.json").status_code==401
    o=own().get("/api/openapi.json").json(); assert len(o["paths"])>=498
def test_fixture_mock_still_live():
    r=own().get("/api/sets/TEST_NEET_FIXTURE_MOCK_1"); print("MOCK",r.status_code,r.text[:200]); assert r.status_code==200
    assert "180" in r.text
