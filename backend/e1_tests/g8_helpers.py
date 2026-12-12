import httpx
B="http://localhost:8001/api"
def owner():
    c=httpx.Client(base_url=B,timeout=30); r=c.post("/auth/login",json={"email":"preview-owner@neetlive.ai","password":"Nl-Z39OpybLpMPfGHFyyN33jAm2"}); assert r.status_code==200; c.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items()); return c
def student():
    c=httpx.Client(base_url=B,timeout=30); r=c.post("/auth/phone",json={"phone":"9000062062","pin":"6262"}); assert r.status_code==200; c.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items()); return c
def anon(): return httpx.Client(base_url=B,timeout=30)
