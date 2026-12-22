"""Phase 98 shared helpers: tscheck-p98t guests over HTTP against the running server (time seam = backdating OUR OWN session rows)."""
import sys, uuid, asyncio
from datetime import datetime, timezone, timedelta
sys.path.insert(0, "/app/backend")
from e1_tests.p97_helpers import db, c, M, CH, botlog, sets_of  # noqa
from features.match import identity, learning as LR

GUESTS = []


def guest(tag="", prefix="tscheck-p98t"):
    g = f"{prefix}{tag}-{uuid.uuid4().hex[:8]}"
    GUESTS.append(g)
    return {"X-Guest-Id": g}


def pid(h):
    return identity.mp_of("g:" + h["X-Guest-Id"])


def ist_today():
    with c() as x:
        return x.get(M + "/learning/due", params={"chapter_ids": CH}, headers={"X-Guest-Id": "tscheck-p98t-clock"}).json()["today"]


def plus(day, n):
    return (datetime.strptime(day, "%Y-%m-%d") + timedelta(days=n)).strftime("%Y-%m-%d")


def start(h, level=60, revise=False):
    with c() as x:
        r = x.post(M + "/sessions", json={"chapter_id": CH, "level": level, "rules_version": "2.0.0", **({"revise": True} if revise else {})}, headers=h)
    return r


def finish(h, s, log):
    back = sum(log["ms"]) / 1000 + 10
    db["match_sessions"].update_one({"session_id": s["session_id"]}, {"$set": {"created_at": datetime.now(timezone.utc) - timedelta(seconds=back)}})
    with c() as x:
        return x.post(f"{M}/sessions/{s['session_id']}/finish", json={"log": log}, headers=h)


def cleanup():
    ids = [identity.mp_of("g:" + g) for g in GUESTS]
    uids = ["g:" + g for g in GUESTS]
    for n in db.list_collection_names():
        if n.startswith("match"):
            db[n].delete_many({"player_id": {"$in": ids}})
    for n in ("rf_profiles", "rf_awards", "rf_week_stats"):
        db[n].delete_many({"uid": {"$in": uids}})
