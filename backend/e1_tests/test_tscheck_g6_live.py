import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
import httpx, uuid
from conftest import B, get_results
def _day1():
    """Day 1 of the rolling G6 TEST series (a fresh paper each new IST day, made by scripts/neetlive/seed_preview_g6.py)."""
    o=httpx.Client(base_url=B,timeout=20); r=o.post("/api/auth/login",json={"email":"preview-owner@neetlive.ai","password":os.environ['ADMIN_PASSWORD']})
    o.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items())
    s=o.get("/api/admin/master/series/TEST-neet-g6-series").json()["data"]["slots"][0]
    assert s["set_id"] and s["opened"], ("re-run seed_preview_g6.py", s)
    return s["set_id"]
SET=_day1()
def login(p,pin):
    c=httpx.Client(base_url=B,timeout=20); r=c.post("/api/auth/phone",json={"phone":p,"pin":pin}); assert r.status_code==200,r.text[:200]
    c.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items()); return c
def test_outsider_refused():
    c=login("9000062999","6299")
    r=c.post(f"/api/sets/{SET}/start",json={"start_key":"tscheck-"+uuid.uuid4().hex[:12],"device_checked":True})
    print("OUTSIDER",r.status_code,r.text[:200]); assert r.status_code in (403,404)
def test_start_submit():
    c=login("9000062062","6262")
    r=c.post(f"/api/sets/{SET}/start",json={"start_key":"tscheck-"+uuid.uuid4().hex[:12],"device_checked":True})
    print("START",r.status_code,r.text[:300]); assert r.status_code==200
    a=r.json()["data"]; aid=a["id"]
    print("MODE",{k:a.get(k) for k in ("mode","duration_minutes","status","total_minutes")},len(a["questions"]))
    assert len(a["questions"])==180
    assert a["mode"]=="series_live" and a["rules"]["minutes"]==180
    qs={q["number"]:q["id"] for q in a["questions"]}
    if a["status"]=="completed":
        res=get_results(c,aid); import json; print("AID",aid,"RES",json.dumps(res)[:2500]); check(res); return
    if a.get("status")!="active": c.post(f"/api/attempts/{aid}/begin",json={})
    ans={n:"ABCD"[(n-1)%4] for n in range(1,11)}; ans.update({n:"ABCD"[n%4] for n in range(11,15)})
    for n,v in ans.items():
        rr=c.put(f"/api/attempts/{aid}/answers/{qs[n]}",json={"value":v,"revision":1,"request_id":"tscheck-"+uuid.uuid4().hex[:12]}); assert rr.status_code==200,rr.text[:200]
    rs=c.post(f"/api/attempts/{aid}/submit",json={"manual":True}); assert rs.status_code in (200,202),rs.text[:200]
    res=get_results(c,aid); import json; s=json.dumps(res)
    print("AID",aid,"RES",s[:1500])
    open("/tmp/g6aid","w").write(aid); check(res)
def check(res):
    import json; s=json.dumps(res)
    sm=res["summary"]; assert sm["maximum"]==720 and sm["score"]==4*sm["correct"]-sm["incorrect"]; assert set(sm["subjects"])=={"Physics","Chemistry","Botany","Zoology"}

