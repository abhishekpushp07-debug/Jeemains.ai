import json, os, re, sys, unicodedata, uuid
import httpx
from pymongo import MongoClient

sys.path.insert(0, "/app/backend")
API = "http://localhost:8001/api"
REL = "/app/memory/product/phase110/releases/"
DB = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database").strip('"')]


def guest():
    return {"X-Guest-Id": "qa_tscheck_p124_" + uuid.uuid4().hex[:10]}


def rel(name):
    return json.load(open(REL + name + ".json"))


def qids(name):
    return {q["id"] for q in rel(name).get("quarantine") or []}


def sq(s):
    return re.sub(r"[^0-9a-zα-ω]+", "", unicodedata.normalize("NFKC", str(s or "")).casefold())


def session(exam, picks, count=30, h=None):
    r = httpx.post(API + "/rf/sessions", json={"exam": exam, "picks": picks, "count": count, "request_id": uuid.uuid4().hex},
                   headers=h or guest(), timeout=60)
    assert r.status_code == 200, r.text[:200]
    return r.json()
