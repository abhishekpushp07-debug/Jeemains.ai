"""Shared helpers for phase-74 storage tests. Keys come from env; never printed."""
import os
import httpx
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
URL = os.environ.get("SUPABASE_URL", "").rstrip("/")
KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
ST = URL + "/storage/v1"
API = "http://localhost:8001/api"


def svc():
    return httpx.Client(base_url=ST, headers={"Authorization": f"Bearer {KEY}", "apikey": KEY}, timeout=60)


def anon():
    return httpx.Client(base_url=ST, timeout=30)


def live():
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def ls(c, bucket, prefix, limit=1000):
    out, off = [], 0
    while True:
        r = c.post(f"/object/list/{bucket}", json={"prefix": prefix, "limit": limit, "offset": off})
        assert r.status_code == 200, r.status_code
        page = r.json()
        out += page
        if len(page) < limit:
            return out
        off += limit
