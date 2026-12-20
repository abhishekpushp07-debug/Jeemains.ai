"""Root (Phase 71) PIN-reset hardening check ($0, localhost, unique X-Forwarded-For; cleans up after itself).
- reset signs out every device, and each is told "Your PIN was changed" on its next /me
- <= 3 resets a number a day, <= 10 a network a day (429 after)
- for 24 h after a reset: nothing counts on the leaderboards, duel (battle) rewards pay 0"""
import asyncio
import json
import os
import random
import string
import time
import urllib.error
import urllib.request

from dotenv import load_dotenv

load_dotenv("/app/backend/.env")
B = "http://localhost:8001/api"
TAG = "".join(random.choices(string.digits, k=6))
NET = f"10.77.{int(TAG[:2]) % 250}.{int(TAG[2:4]) % 250}"
PHONES = []


def req(method, path, body=None, ip=NET, token=None, guest=None):
    h = {"Content-Type": "application/json", "X-Forwarded-For": ip, "User-Agent": "p71-pin"}
    if token:
        h["Authorization"] = f"Bearer {token}"
    if guest:
        h["X-Guest-Id"] = guest
    r = urllib.request.Request(B + path, method=method, headers=h, data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(r, timeout=20) as x:
            return x.status, json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def account():
    phone = f"8{TAG}{random.randint(100, 999)}"
    PHONES.append(phone)
    st, _ = req("POST", "/account/create", {"name": "Phase Tester", "phone": phone, "pin": "4826", "pin2": "4826", "exam": "JEE"}, ip=f"10.78.{len(PHONES)}.{int(TAG[:2])}")
    return phone, st


def main():
    out = {}
    phone, st = account()
    t1 = req("POST", "/account/signin", {"phone": phone, "pin": "4826"}, ip="10.79.1.1")[1].get("token")
    t2 = req("POST", "/account/signin", {"phone": phone, "pin": "4826"}, ip="10.79.1.2")[1].get("token")
    s, r = req("POST", "/account/forgot-pin", {"phone": phone, "pin": "5937", "pin2": "5937"})
    m1, m2 = req("GET", "/me", token=t1), req("GET", "/me", token=t2)
    out["reset_signs_out_all"] = {"created": st, "reset": s, "msg": r.get("message"), "device1": m1[0], "device2": m2[0],
                                  "told_why": all(m[1].get("detail", "").startswith("Your PIN was changed") for m in (m1, m2))}
    codes = [req("POST", "/account/forgot-pin", {"phone": phone, "pin": "5937", "pin2": "5937"}, ip=f"10.80.{i}.1")[0] for i in range(3)]
    out["per_number_3_a_day"] = {"resets_2_to_4": codes, "pass": codes[:2] == [200, 200] and codes[2] == 429}
    ip_codes = [req("POST", "/account/forgot-pin", {"phone": f"7{TAG}{i:03d}", "pin": "5937", "pin2": "5937"}, ip=f"10.81.{TAG[:2]}.9")[0] for i in range(11)]
    out["per_network_10_a_day"] = {"codes": ip_codes, "pass": 429 not in ip_codes[:10] and ip_codes[10] == 429}
    t3 = req("POST", "/account/signin", {"phone": phone, "pin": "5937"}, ip="10.79.1.3")[1].get("token")
    out["hold"] = asyncio.run(hold(t3))
    return out


async def hold(token):
    from motor.motor_asyncio import AsyncIOMotorClient
    from features.accounts.router import current
    from features.rewards.service import award
    db = AsyncIOMotorClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    acc, _ = await current(db, f"Bearer {token}")
    uid = f"a:{acc['_id']}"
    week_before = await db["rf_week_stats"].count_documents({"uid": uid})
    solo = await award(db, uid, f"p71pin-solo-{TAG}", "solo", ["correct"] * 8 + ["incorrect"] * 2, exam="JEE")
    duel = await award(db, uid, f"p71pin-duel-{TAG}", "duel", ["correct"] * 9 + ["incorrect"], won=True, exam="JEE")
    week_after = await db["rf_week_stats"].count_documents({"uid": uid})
    await db["accounts"].update_one({"_id": acc["_id"]}, {"$set": {"rewards_hold_until": acc["rewards_hold_until"].replace(year=2020)}})
    free = await award(db, uid, f"p71pin-duel2-{TAG}", "duel", ["correct"] * 9 + ["incorrect"], won=True, exam="JEE", now=time.time())
    return {"solo_xp": solo["xp"], "solo_note": (solo.get("note") or "")[:40], "duel_xp": duel["xp"], "duel_coins": duel["coins"],
            "leaderboard_rows_added_during_hold": week_after - week_before, "duel_after_hold_xp": free["xp"],
            "pass": duel["xp"] == 0 and duel["coins"] == 0 and week_after == week_before and free["xp"] > 0 and bool(solo.get("held_until"))}


def cleanup():
    from pymongo import MongoClient
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    accs = [a["_id"] for a in db["accounts"].find({"phone": {"$in": PHONES}, "name": "Phase Tester"}, {"_id": 1})]
    uids = [f"a:{a}" for a in accs]
    for c in ("rf_awards", "rf_profiles", "rf_week_stats", "rf_day_stats"):
        db[c].delete_many({"uid": {"$in": uids}})
    db["rf_day_stats"].delete_many({"_id": {"$regex": "^(" + "|".join(uids) + "):"}} if uids else {"_id": None})
    db["sessions"].delete_many({"account_id": {"$in": accs}})
    db["accounts"].delete_many({"_id": {"$in": accs}})
    db["auth_limits"].delete_many({"key": {"$regex": r"^(reset|reset_ip|ip|pin|guest_ip):(10\.(7[7-9]|8[01])\.|[78]" + TAG + ")"}})


if __name__ == "__main__":
    try:
        print(json.dumps(main()))
    finally:
        cleanup()
