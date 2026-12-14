import time, statistics, httpx
B="http://localhost:8001/api"
def test_openapi():
    r=httpx.get(B+"/openapi.json"); assert r.status_code==200 and "paths" in r.json()
def test_health():
    r=httpx.get(B+"/health"); assert r.status_code==200 and r.json()["status"]=="ok"
def test_home_four_soon():
    r=httpx.get(B+"/app/home"); assert r.status_code==200
    # Phase 2 changed the Stories shape: {"layout", "by_exam": {exam: [items]}} (the old flat "items" list is superseded)
    st=r.json()["stories"]; assert st["layout"]=="scroll" and {"JEE","NEET"} <= set(st["by_exam"])
    assert all(i["state"]=="soon" for items in st["by_exam"].values() for i in items)
def test_p95():
    for p in ("/health","/app/home"):
        t=[]
        for _ in range(50):
            s=time.perf_counter(); assert httpx.get(B+p).status_code==200; t.append((time.perf_counter()-s)*1000)
        t.sort(); assert t[47]<300, (p,t[47])
