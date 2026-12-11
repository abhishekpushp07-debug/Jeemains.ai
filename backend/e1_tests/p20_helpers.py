"""Phase 20 helpers: throwaway guests/accounts, direct grants on OUR fixture profiles only."""
import random
import uuid

import httpx
import pymongo
from dotenv import dotenv_values

ENV = dotenv_values("/app/backend/.env")
M = pymongo.MongoClient(ENV["MONGO_URL"])[ENV["DB_NAME"]]
B = "http://localhost:8001/api"
C = httpx.Client(timeout=30)


def guest():
    g = "tscheck-p20-" + uuid.uuid4().hex[:10]
    h = {"X-Guest-Id": g}
    C.get(f"{B}/rf/profile", headers=h)
    return h, "g:" + g


def account():
    for _ in range(20):
        phone = "600000" + "6" + f"{random.randint(0, 999):03d}"
        r = C.post(f"{B}/account/create", json={"name": "TEST Merge", "phone": phone, "pin": "5172", "pin2": "5172"})
        if r.status_code in (200, 201):
            d = r.json()
            M.accounts.update_one({"phone": phone}, {"$set": {"is_test": True}})
            h = {"Authorization": f"Bearer {d['token']}"}
            C.get(f"{B}/rf/profile", headers=h)
            return h, phone
    raise RuntimeError("no throwaway number")


def grant(uid, **inc):
    M.rf_profiles.update_one({"uid": uid}, {"$inc": inc}, upsert=True)


def shop(h):
    return C.get(f"{B}/rf/shop", headers=h).json()


def buy(h, i, **kw):
    return C.post(f"{B}/rf/shop/buy", headers=h, json={"id": i, **kw})


def equip(h, i):
    return C.post(f"{B}/rf/shop/equip", headers=h, json={"id": i})


def me(h):
    return C.get(f"{B}/rf/players/me", headers=h).json()
