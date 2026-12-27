"""Phase 91 (REQ-9122): the ONE identity adapter. Maps the app's signed-in account or guest to an opaque Match player id, so the
Match module never stores app ids and can be lifted out (replace this file only). The only import from outside features/match."""
import hashlib
import re
from typing import Optional

from core.db import get_db
from features.accounts.router import current  # app adapter boundary (module-boundary check allows it here only)

GUEST = re.compile(r"[A-Za-z0-9_-]{8,64}")


class NoPlayer(Exception):
    pass


def _mp(app_id: str) -> str:
    return "mp_" + hashlib.sha256(f"witcards:{app_id}".encode()).hexdigest()[:24]


def _register_purge() -> None:  # Phase 109 (REQ-10906): Delete account also erases this player's Match records
    from features.accounts.router import PURGE_ID_HOOKS
    if _mp not in PURGE_ID_HOOKS:
        PURGE_ID_HOOKS.append(_mp)


_register_purge()


async def player(authorization: Optional[str], guest: Optional[str]) -> dict:
    """{"player_id": "mp_…", "kind": "account" | "guest"}; NoPlayer when neither a live session nor a valid guest id."""
    if authorization:
        acc, _ = await current(get_db(), authorization)
        if acc:
            return {"player_id": _mp(f"a:{acc['_id']}"), "kind": "account", "uid": f"a:{acc['_id']}"}
    if guest and GUEST.fullmatch(guest):
        return {"player_id": _mp(f"g:{guest}"), "kind": "guest", "uid": f"g:{guest}"}
    raise NoPlayer()


# ---- phase 96 (REQ-9611): the shared social graph, READ-ONLY through this adapter (one list with Rapid Fire, no copy, no sync).
# "uid" is the app's social id (the same one Rapid Fire keys rf_friends / rf_blocks / rf_profiles by); duels keep it on a seat only to
# answer friends / blocks / spectate questions.
def mp_of(uid: str) -> str:
    return _mp(uid)


async def friends(uid: str) -> list:
    db = get_db()
    blocks = await db["rf_blocks"].find({"$or": [{"uid": uid}, {"bid": uid}]}, {"_id": 0}).to_list(500)
    hidden = {b["bid"] for b in blocks} | {b["uid"] for b in blocks}
    return [f["fid"] for f in await db["rf_friends"].find({"uid": uid}, {"_id": 0, "fid": 1}).to_list(500) if f["fid"] not in hidden]


async def blocked(a: str, b: str) -> bool:
    from features.duels.social import blocked_between
    return await blocked_between(a, b)


async def can_watch(viewer: str, seat_uids: list) -> bool:
    """Rapid Fire's own can_watch rule, on a duel-shaped view of the seats (no Rapid Fire code changes)."""
    from features.duels.duels import can_watch as rf_can_watch
    return await rf_can_watch({"players": [{"uid": u} for u in seat_uids]}, viewer)


async def names(uids: list) -> dict:
    rows = await get_db()["rf_profiles"].find({"uid": {"$in": list(uids)}}, {"_id": 0, "uid": 1, "name": 1, "pid": 1}).to_list(len(uids) or 1)
    return {r["uid"]: {"name": r.get("name") or "Player", "pid": r.get("pid")} for r in rows}


async def uid_of_pid(pid: str):
    r = await get_db()["rf_profiles"].find_one({"pid": str(pid).upper()}, {"_id": 0, "uid": 1})
    return r["uid"] if r else None


async def gang_of(uid: str) -> dict | None:
    """phase 97b, read-only: the shared Rapid Fire gang this player belongs to (rf_gangs membership; never written by Match)"""
    g = await get_db()["rf_gangs"].find_one({"kind": "gang", "closed": {"$ne": True}, "members.uid": uid}, {"_id": 0, "id": 1, "name": 1, "members.uid": 1})
    return {"id": g["id"], "name": g.get("name"), "members": [m["uid"] for m in g.get("members", [])]} if g else None


async def gang(gid: str) -> dict | None:
    g = await get_db()["rf_gangs"].find_one({"id": gid, "kind": "gang", "closed": {"$ne": True}}, {"_id": 0, "id": 1, "name": 1, "members.uid": 1})
    return {"id": g["id"], "name": g.get("name"), "members": [m["uid"] for m in g.get("members", [])]} if g else None


async def gangs_of(uid: str) -> list:
    """phase 97u, read-only: every open rf_gangs gang this player belongs to, sorted by name"""
    rows = get_db()["rf_gangs"].find({"kind": "gang", "closed": {"$ne": True}, "members.uid": uid}, {"_id": 0, "id": 1, "name": 1, "members.uid": 1})
    return sorted([{"id": g["id"], "name": g.get("name"), "members": [m["uid"] for m in g.get("members", [])]} async for g in rows], key=lambda g: (g["name"] or "", g["id"]))
