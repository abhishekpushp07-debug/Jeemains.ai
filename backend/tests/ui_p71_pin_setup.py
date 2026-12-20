"""UI setup for Phase 71 PIN-notice checks: `setup` makes throwaway accounts + tokens (one revoked by a PIN reset, one by an
ordinary sign-out, one live for forgot-PIN UI); `cleanup <phones...>` removes them by exact id. Localhost + unique XFF."""
import json
import os
import random
import string
import sys

import requests
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv('/app/backend/.env')
LOC = 'http://localhost:8001/api'
DB = MongoClient(os.environ['MONGO_URL'])[os.environ['DB_NAME']]


def make(phone, xff):
    r = requests.post(f"{LOC}/account/create", json={"name": "Phase Tester", "phone": phone, "pin": "4826", "pin2": "4826", "exam": "JEE"},
                      headers={"X-Forwarded-For": xff}, timeout=30)
    assert r.status_code == 201, r.text
    DB["accounts"].update_one({"phone": phone, "deleted_at": None}, {"$set": {"is_test": True}})
    return r.json()["token"]


def setup():
    tag = ''.join(random.choices(string.digits, k=6))
    x = f"10.120.{int(tag[:3]) % 250}.{int(tag[3:]) % 250}"
    p1, p2, p3 = f"8{tag}101", f"8{tag}102", f"8{tag}103"
    t1 = make(p1, x)
    r = requests.post(f"{LOC}/account/forgot-pin", json={"phone": p1, "pin": "5937", "pin2": "5937"}, headers={"X-Forwarded-For": x}, timeout=30)
    assert r.status_code == 200, r.text
    t2 = make(p2, x)
    requests.post(f"{LOC}/account/signout", headers={"Authorization": f"Bearer {t2}", "X-Forwarded-For": x}, timeout=30)
    make(p3, x)
    print(json.dumps({"reset_token": t1, "signout_token": t2, "p1": p1, "p2": p2, "p3": p3, "xff": x}))


def cleanup(phones):
    for ph in phones:
        for a in DB["accounts"].find({"phone": ph, "name": "Phase Tester"}, {"_id": 1}):
            uid = f"a:{a['_id']}"
            for c in ("rf_awards", "rf_profiles", "rf_week_stats"):
                DB[c].delete_many({"uid": uid})
            DB["rf_day_stats"].delete_many({"_id": {"$regex": f"^{uid}:"}})
            DB["sessions"].delete_many({"account_id": a["_id"]})
            DB["accounts"].delete_one({"_id": a["_id"]})
        for k in ("pin", "reset", "code"):
            DB["auth_limits"].delete_one({"key": f"{k}:{ph}"})
    print("cleaned", phones)


if __name__ == "__main__":
    setup() if sys.argv[1] == "setup" else cleanup(sys.argv[2:])
