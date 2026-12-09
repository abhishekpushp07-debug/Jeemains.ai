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
