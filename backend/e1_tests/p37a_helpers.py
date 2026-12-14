import os, sys, uuid, httpx
from dotenv import load_dotenv
from pymongo import MongoClient
sys.path.insert(0, "/app/backend/tests")
from phones import free_phone  # noqa
B = "http://localhost:8001/api"
load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
CH = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}
c = httpx.Client(base_url=B, timeout=30)
def guest():
    gid = "tscheck-p37-" + uuid.uuid4().hex[:10]
    return gid, {"X-Guest-Id": gid}
def code_of(h):
    r = c.get("/rf/friends/code", headers=h); assert r.status_code == 200, r.text; return r.json()["code"]
def befriend(a, b):
    r = c.post("/rf/friends", headers=a, json={"code": code_of(b)}); assert r.status_code == 200, r.text
def pid_of(h): return c.get("/rf/players/me", headers=h).json()["pid"]
def gang_id(j): return j.get("id") or j["gang"]["id"]
def account(gid=None):
    for _ in range(5):
        ph = free_phone()
        r = c.post("/account/create", json={"name": "Tscheck Pthree", "phone": ph, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": gid})
        if r.status_code != 409: break
    assert r.status_code in (200, 201), r.text
    acc = DB.accounts.find_one({"phone": ph, "deleted_at": None})
    DB.accounts.update_one({"_id": acc["_id"]}, {"$set": {"is_test": True}})
    return {"Authorization": "Bearer " + r.json()["token"]}, str(acc["_id"])
