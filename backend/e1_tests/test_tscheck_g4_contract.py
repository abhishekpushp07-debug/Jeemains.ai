import httpx
def test_health_and_openapi(owner):
    h=httpx.get("http://localhost:8001/api/health").json()["data"]
    assert h["service"]=="neetlive.ai" and h["storage_root_ok"] is True
    assert httpx.get("http://localhost:8001/api/openapi.json").status_code==401
    r=owner.get("/api/openapi.json"); assert r.status_code==200 and len(r.json()["paths"])>=495
