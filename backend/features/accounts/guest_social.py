"""Phase 37a (REQ-873/874): the guest → account merge for everything a guest can own now that no feature needs signing in.
Each merger runs inside the exactly-once claim of features.accounts.merge (one guest id merges once; a second merge,
or a retry, adds nothing). A guest record that clashes with the account's (same friend, another gang, the same day's
All India run, …) gives way to the account's, silently."""
from pymongo.errors import DuplicateKeyError

from features.accounts.merge import register
from features.duels.social import make_pid


def _ids(account: dict, guest_id: str) -> tuple[str, str]:
    return f"g:{guest_id}", f"a:{account['_id']}"


async def _rekey_pairs(col, g: str, a: str, left: str, right: str) -> int:
    """Both directions of a (left, right) unique pair collection: guest → account, dropping self-pairs and duplicates."""
    moved = 0
    for mine, other in ((left, right), (right, left)):
        async for d in col.find({mine: g}):
            if d.get(other) in (a, g):
                await col.delete_one({"_id": d["_id"]})
                continue
            try:
                await col.update_one({"_id": d["_id"]}, {"$set": {mine: a}})
                moved += 1
            except DuplicateKeyError:  # the account already has this pair: the account's stays
                await col.delete_one({"_id": d["_id"]})
    return moved


async def merge_friends(db, account: dict, guest_id: str, payload: dict) -> dict:
    g, a = _ids(account, guest_id)
    friends = await _rekey_pairs(db["rf_friends"], g, a, "uid", "fid")
    blocks = await _rekey_pairs(db["rf_blocks"], g, a, "uid", "bid")
    await db["rf_friends_ended"].update_many({"uid": g}, {"$set": {"uid": a}})
    await db["rf_friends_ended"].update_many({"fid": g}, {"$set": {"fid": a}})
    return {"friends": friends, "blocks": blocks}


async def merge_gangs(db, account: dict, guest_id: str, payload: dict) -> dict:
    """The guest's gang seat becomes the account's, unless the account is already in a gang: then the account's gang
    wins and the guest leaves its own (leadership passes to the longest member; an empty gang closes)."""
    g, a = _ids(account, guest_id)
    gangs = db["rf_gangs"]
    has_own = await gangs.find_one({"members.uid": a, "closed": False}, {"_id": 1})
    moved = left = 0
    async for gang in gangs.find({"members.uid": g, "closed": False}):
        if has_own:
            rest = sorted((m for m in gang["members"] if m["uid"] != g), key=lambda m: m.get("ts", 0))
            sets = {"members": rest}
            if gang.get("leader_uid") == g:
                sets["leader_uid"] = rest[0]["uid"] if rest else None
            if not rest:
                sets["closed"] = True
            await gangs.update_one({"_id": gang["_id"]}, {"$set": sets})
            left += 1
        else:
            members = [{**m, "uid": a if m["uid"] == g else m["uid"], "by": a if m.get("by") == g else m.get("by")} for m in gang["members"]]
            await gangs.update_one({"_id": gang["_id"]}, {"$set": {"members": members, **({"leader_uid": a} if gang.get("leader_uid") == g else {})}})
            moved += 1
            has_own = True  # one gang seat moves; any other the guest held is left
    await db["rf_gang_reports"].update_many({"uid": g}, {"$set": {"uid": a}})
    return {"gangs_moved": moved, "gangs_left": left}


async def merge_profile_extras(db, account: dict, guest_id: str, payload: dict) -> dict:
    """What the rewards merger does not carry: All India board stats, store items and look, cups won, freezes and spent
    diamonds. Counts add up; owned items join; an equipped item fills only an empty slot of the account's."""
    g, a = _ids(account, guest_id)
    gp = await db["rf_profiles"].find_one({"uid": g})
    if not gp:
        return {"profile": False}
    ap = await db["rf_profiles"].find_one({"uid": a}) or {}
    inc = {f"exam_stats.{e}.{k}": v for e, st in (gp.get("exam_stats") or {}).items() for k, v in (st or {}).items() if isinstance(v, (int, float)) and v}
    inc.update({k: gp[k] for k in ("cups_won", "cups_real", "freezes") if gp.get(k)})
    inc.update({f"diamonds_spent.{c}": n for c, n in (gp.get("diamonds_spent") or {}).items() if n})
    sets = {f"equipped.{slot}": item for slot, item in (gp.get("equipped") or {}).items() if item and not (ap.get("equipped") or {}).get(slot)}
    if gp.get("avatar") and not ap.get("avatar"):
        sets["avatar"] = gp["avatar"]
    update = {"$addToSet": {"owned": {"$each": gp.get("owned") or []}, "paid_refs": {"$each": gp.get("paid_refs") or []}}}
    if inc:
        update["$inc"] = inc
    if sets:
        update["$set"] = sets
    await db["rf_profiles"].update_one({"uid": a}, update, upsert=True)
    await db["rf_profiles"].update_one({"uid": g}, {"$set": {"exam_stats": {}, "cups_won": 0, "cups_real": 0, "freezes": 0, "diamonds_spent": {}, "owned": [], "equipped": {}}})
    return {"profile": True}


async def merge_records(db, account: dict, guest_id: str, payload: dict) -> dict:
    """Cup, room, Cup Night, All India run, notice and board entries move to the account (clashes keep the account's)."""
    g, a = _ids(account, guest_id)
    out = {}
    res = await db["rf_cups"].update_many({"players.uid": g}, {"$set": {"players.$[p].uid": a, "players.$[p].pid": make_pid(a)}}, array_filters=[{"p.uid": g}])
    await db["rf_cups"].update_many({"host_uid": g}, {"$set": {"host_uid": a}})
    await db["rf_cups"].update_many({"champion": g}, {"$set": {"champion": a}})
    out["cups"] = res.modified_count
    await db["rf_challenges"].update_many({"from_uid": g}, {"$set": {"from_uid": a}})
    await db["rf_challenges"].update_many({"invites.uid": g}, {"$set": {"invites.$[i].uid": a}}, array_filters=[{"i.uid": g}])
    await db["rf_notices"].update_many({"uid": g}, {"$set": {"uid": a}})
    moved = 0
    async for s in db["rf_night_seats"].find({"uid": g}):
        if await db["rf_night_seats"].find_one({"uid": a, "night": s.get("night")}, {"_id": 1}):
            await db["rf_night_seats"].delete_one({"_id": s["_id"]})
        else:
            await db["rf_night_seats"].update_one({"_id": s["_id"]}, {"$set": {"uid": a}})
            moved += 1
    out["night_seats"] = moved
    moved = 0
    async for p in db["rf_daily_plays"].find({"uid": g}):
        try:
            await db["rf_daily_plays"].update_one({"_id": p["_id"]}, {"$set": {"uid": a}})
            moved += 1
        except DuplicateKeyError:  # the account already ran that day's All India: the account's run stays
            await db["rf_daily_plays"].delete_one({"_id": p["_id"]})
    out["daily_runs"] = moved
    async for w in db["rf_week_stats"].find({"uid": g}):
        nums = {k: v for k, v in w.items() if k not in ("_id", "uid", "week") and isinstance(v, (int, float))}
        await db["rf_week_stats"].update_one({"uid": a, "week": w["week"]}, {"$inc": nums}, upsert=True)
        await db["rf_week_stats"].delete_one({"_id": w["_id"]})
    async for d in db["rf_day_stats"].find({"_id": {"$regex": f"^{g}:"}}):
        nums = {k: v for k, v in d.items() if k != "_id" and isinstance(v, (int, float)) and not isinstance(v, bool)}
        await db["rf_day_stats"].update_one({"_id": a + d["_id"][len(g):]}, {"$inc": nums}, upsert=True)
        await db["rf_day_stats"].delete_one({"_id": d["_id"]})
    async for w in db["rf_awards"].find({"uid": g}):
        try:
            await db["rf_awards"].update_one({"_id": w["_id"]}, {"$set": {"uid": a}})
        except DuplicateKeyError:
            await db["rf_awards"].delete_one({"_id": w["_id"]})
    return out


register("friends", merge_friends)
register("gangs", merge_gangs)
register("profile_extras", merge_profile_extras)
register("records", merge_records)
