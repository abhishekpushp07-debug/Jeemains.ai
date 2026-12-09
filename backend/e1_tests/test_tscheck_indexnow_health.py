import httpx,re
B="http://localhost:8001"; F="http://localhost:3000"
KEY=re.search(r"^INDEXNOW_KEY=(\S+)",open("/app/backend/.env").read(),re.M).group(1).strip('"')
P="https://neet-mock-live--064ec8ar.preview.emergentagent.com"
def test_key():
    r=httpx.get(f"{P}/{KEY}.txt",timeout=20); assert r.status_code==200 and KEY in r.text
    r=httpx.get(f"{P}/a32d1aaef965f4a45233cd0c11928cf1.txt",timeout=20); assert r.status_code==404 or "a32d1aaef965f4a45233cd0c11928cf1" not in r.text, r.status_code
def test_health_openapi(owner):
    assert httpx.get(B+"/api/health").status_code==200
    assert httpx.get(B+"/api/openapi.json").status_code==401
    assert owner.get("/api/openapi.json").status_code==200
