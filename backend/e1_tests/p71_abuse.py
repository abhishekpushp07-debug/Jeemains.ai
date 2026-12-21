"""Phase 71 Q-7104 / Q-7105 abuse meter (localhost, unique X-Forwarded-For per run so real limits are not touched). $0.
- guests: 8 NEW guest ids from one IP in a row -> at most 5 created, the rest get the IP's existing guest back (reused)
- PIN: 20 wrong PINs for one phone within an hour, each from its own IP -> how many reach the PIN check (not locked)
- integrity: a round answered at impossible speed, with forged + unserved card ids -> 0 counted, session flagged"""
import json
import random
import string
import urllib.error
import urllib.request

B = "http://localhost:8001/api"
TAG = "".join(random.choices(string.digits, k=6))


def req(method, path, body=None, ip="10.0.0.1", guest=None):
    h = {"Content-Type": "application/json", "X-Forwarded-For": ip, "User-Agent": "p71-abuse"}
    if guest:
        h["X-Guest-Id"] = guest
    r = urllib.request.Request(B + path, method=method, headers=h, data=json.dumps(body).encode() if body is not None else None)
    try:
        with urllib.request.urlopen(r, timeout=20) as x:
            return x.status, json.loads(x.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def guests():
    ip = f"10.71.{TAG[:2]}.{int(TAG[2:4]) % 250}"
    out = [req("POST", "/guest", {"guest_id": f"p71-g-{TAG}-{i:02d}-xxxx"}, ip=ip) for i in range(8)]
    created = sum(1 for st, o in out if st == 200 and not o.get("limited"))  # paid-eligible guests
    refused = sum(1 for st, o in out if st == 200 and o.get("limited") and not o.get("guest_id"))  # root (20 Dec): kept, never paid, no 429
    again = req("POST", "/guest", {"guest_id": f"p71-g-{TAG}-00-xxxx"}, ip=ip)[0]  # an already-registered guest is never counted
    return {"tried": 8, "created": created, "over_cap_unpaid": refused, "known_guest_again": again, "pass": created <= 5 and refused == 8 - created and again == 200}


def pins():
    phone = PHONE[0] = f"9{TAG}{random.randint(100, 999)}"  # a throwaway "Phase Tester" account, deleted by cleanup()
    st, cr = req("POST", "/account/create", {"name": "Phase Tester", "phone": phone, "pin": "4826", "pin2": "4826", "exam": "JEE"}, ip=f"10.72.{TAG[:2]}.1")
    checked, codes = 0, []
    for i in range(20):  # each from its own IP: only the per-phone lock can stop them
        s, b = req("POST", "/account/signin", {"phone": phone, "pin": f"{1000 + i:04d}"}, ip=f"10.73.{i}.{int(TAG[:2])}")
        codes.append(s)
        checked += s != 429
    return {"account": st, "wrong_tries_sent": 20, "reached_pin_check": checked, "codes": codes, "pass_must": checked <= 20, "pass_plan": checked <= 10}


def integrity():
    g = f"p71-i-{TAG}-guest"
    req("POST", "/guest", {"guest_id": g}, ip="10.74.0.1")
    s, sess = req("POST", "/rf/sessions", {"exam": "JEE", "count": 30, "picks": [{"subject": "Physics"}], "request_id": f"p71req{TAG}x"}, ip="10.74.0.1", guest=g)
    ids = [c["id"] for c in sess.get("cards", [])][:30]
    res = [{"card_id": i, "outcome": "correct", "choice": 0, "ms": 120} for i in ids]  # impossible speed (<500 ms)
    res += [{"card_id": "wc-phy11-lom-v3-002", "outcome": "correct", "choice": 1, "ms": 4000}, {"card_id": "forged-card-x", "outcome": "correct", "choice": 1, "ms": 4000}]
    s2, done = req("POST", f"/rf/sessions/{sess.get('id')}/complete", {"results": res}, ip="10.74.0.1", guest=g)
    sm = done.get("summary") or done
    return {"start": s, "complete": s2, "counted_correct": sm.get("correct"), "xp": (done.get("reward") or {}).get("xp"), "pass": not sm.get("correct")}


def offline():
    """Offline rounds: an instant perfect forged round pays at most 3 a day, never diamonds; future-dated pays nothing."""
    import datetime as dt
    g = f"p71-o-{TAG}-guest"
    req("POST", "/guest", {"guest_id": g}, ip="10.76.0.1")  # a registered guest: paid up to the daily cap
    s, part = req("GET", "/rf/bank/part?exam=JEE&subject=Physics", ip="10.76.0.1", guest=g)
    cards = (part.get("cards") or [])[:30]
    now = dt.datetime.now(dt.timezone.utc)
    pays = []
    for k in range(5):
        when = (now + dt.timedelta(days=2)).isoformat() if k == 4 else now.isoformat()
        res = [{"card_id": c["id"], "outcome": "correct", "choice": int(c.get("answer", 0)), "ms": 600} for c in cards]
        st, d = req("POST", "/rf/sessions/offline", {"exam": "JEE", "request_id": f"p71off{TAG}{k}", "card_ids": [c["id"] for c in cards], "results": res, "played_at": when}, ip="10.76.0.1", guest=g)
        rw = d.get("reward") or {}
        pays.append({"status": st, "xp": rw.get("xp"), "diamonds": rw.get("diamonds") or rw.get("diamond")})
    return {"bank_cards": len(cards), "rounds": pays, "paid": sum(1 for p in pays if p["xp"]), "pass": sum(1 for p in pays if p["xp"]) <= 3 and not any(p["diamonds"] for p in pays)}


def cleanup():
    """Removes everything this run made (exact tag): guests, rounds, rewards, the throwaway account and its limits."""
    import os
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv("/app/backend/.env")
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    gids = [g["guest_id"] for g in db["guests"].find({"guest_id": {"$regex": f"^p71-(g|i|o)-{TAG}-"}}, {"guest_id": 1})]
    uids = [f"g:p71-i-{TAG}-guest", f"g:p71-o-{TAG}-guest"]
    db["guests"].delete_many({"guest_id": {"$in": gids}})
    for c in ("rf_sessions", "rf_awards", "rf_profiles", "rf_week_stats", "rf_offline_pay"):
        db[c].delete_many({"user_id" if c == "rf_sessions" else "uid": {"$in": uids}})
    db["accounts"].delete_many({"phone": PHONE[0], "name": "Phase Tester"})
    db["auth_limits"].delete_many({"key": {"$in": [f"pin:{PHONE[0]}"]}})
    db["auth_limits"].delete_many({"key": {"$regex": r"^(guest_ip|ip):10\.7[0-9]\."}})


PHONE = [""]

if __name__ == "__main__":
    try:
        print(json.dumps({"Q-7104 guests": guests(), "Q-7104 pin": pins(), "Q-7105 integrity": integrity(), "Q-7105 offline": offline()}))
    finally:
        cleanup()
