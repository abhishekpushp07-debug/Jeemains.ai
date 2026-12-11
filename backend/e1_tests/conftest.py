import httpx, pytest
B="http://localhost:8001"
@pytest.fixture(scope="session")
def student():
    c=httpx.Client(base_url=B,timeout=10)
    r=c.post("/api/auth/phone",json={"phone":"6000000933","pin":"4821"})
    assert r.status_code==200, r.text[:200]
    tok=r.json().get("access_token") or r.json().get("token")
    if tok: c.headers["Authorization"]=f"Bearer {tok}"
    c.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items())
    return c
@pytest.fixture(scope="session")
def owner():
    c=httpx.Client(base_url=B,timeout=10)
    r=c.post("/api/auth/login",json={"email":"preview-owner@neetlive.ai","password":"Nl-Z39OpybLpMPfGHFyyN33jAm2"})
    assert r.status_code==200
    c.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items()); return c

import uuid as _uuid
def start_and_submit(student, set_id, answers):
    """answers: {number: letter}. Returns (attempt_id, results_json)."""
    r=student.post(f"/api/sets/{set_id}/start",json={"start_key":"tscheck-"+_uuid.uuid4().hex[:12],"device_checked":True})
    assert r.status_code==200, r.text[:300]
    a=r.json()["data"]; aid=a["id"]; qs={q["number"]:q["id"] for q in a["questions"]}
    if a.get("status")!="active":
        student.post(f"/api/attempts/{aid}/begin",json={})
    for n,v in answers.items():
        rr=student.put(f"/api/attempts/{aid}/answers/{qs[n]}",json={"value":v,"revision":1,"request_id":"tscheck-"+_uuid.uuid4().hex[:12]})
        assert rr.status_code==200, rr.text[:300]
    rs=student.post(f"/api/attempts/{aid}/submit",json={"manual":True})
    assert rs.status_code in (200,202), rs.text[:300]
    return aid, qs, get_results(student, aid)
def get_results(student, aid):
    import time
    for _ in range(30):
        res=student.get(f"/api/attempts/{aid}/results")
        if res.status_code==200: return res.json()["data"]
        time.sleep(1)
    assert False, res.text[:300]
