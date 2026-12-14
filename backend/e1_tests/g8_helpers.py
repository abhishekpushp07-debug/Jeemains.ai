import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
import httpx
B="http://localhost:8001/api"
def owner():
    c=httpx.Client(base_url=B,timeout=30); r=c.post("/auth/login",json={"email":"preview-owner@neetlive.ai","password":os.environ['ADMIN_PASSWORD']}); assert r.status_code==200; c.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items()); return c
def student():
    c=httpx.Client(base_url=B,timeout=30); r=c.post("/auth/phone",json={"phone":"9000062062","pin":"6262"}); assert r.status_code==200; c.headers["Cookie"]="; ".join(f"{k}={v}" for k,v in r.cookies.items()); return c
def anon(): return httpx.Client(base_url=B,timeout=30)
