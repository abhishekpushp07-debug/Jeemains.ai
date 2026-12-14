import httpx
B="http://localhost:8001"
def test_health():
    r=httpx.get(B+"/api/health"); d=r.json()["data"]
    assert r.status_code==200 and d["service"]=="neetlive.ai" and d["storage_root_ok"] is True
def test_openapi_auth(owner):
    assert httpx.get(B+"/api/openapi.json").status_code==401
    r=owner.get("/api/openapi.json"); assert r.status_code==200
    assert len(r.json()["paths"])>=495
