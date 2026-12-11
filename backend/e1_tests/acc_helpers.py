import httpx, random, uuid
from pymongo import MongoClient
import os
API="http://localhost:8001/api"
DB=MongoClient(os.environ.get("MONGO_URL","mongodb://localhost:27017"))[os.environ.get("DB_NAME","test_database")]
def ip(): return f"10.{random.randint(1,250)}.{random.randint(1,250)}.{random.randint(1,250)}"
def c(): return httpx.Client(base_url=API, timeout=30, headers={"X-Forwarded-For": ip()})
def free_phone():
    for _ in range(200):
        p=f"600000{random.randint(2000,9999):04d}"  # 6000002000-6000009999 (widened: 60000002xx ran out)
        if not DB.accounts.find_one({"phone":p,"deleted_at":None}): return p
    raise RuntimeError("no free throwaway number")
def make(cl, pin="1234", **kw):
    p=free_phone()
    r=cl.post("/account/create", json={"name":"Tscheck User","phone":p,"pin":pin,"pin2":pin, **kw})
    assert r.status_code==201, r.text
    d=r.json(); DB.accounts.update_one({"phone":p,"deleted_at":None},{"$set":{"is_test":True}})
    return p, d
def drop(cl, token, pin):
    cl.post("/account/delete", json={"pin":pin,"confirm":"DELETE"}, headers=H(token))
def H(t): return {"Authorization": f"Bearer {t}"}
