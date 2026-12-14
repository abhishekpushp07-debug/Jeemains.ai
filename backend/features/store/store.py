"""Phase 20 Store, Diamond Vault, Diamond Rush, daily quests, names and player profiles (the old app's shop.py / gamify.py /
social.py rules and prices, Wit Cards' own avatar characters). No real money anywhere and no coin packs. Every wallet change
is one conditional write (or a once-only ref), so a double tap or parallel requests never pay or charge twice."""
import re
import time
from pathlib import Path
from typing import Optional

from bson import ObjectId
from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from core.db import get_db
from features.daily.clock import day_ends, day_of, now as clock
from features.duels.gangs import MASKS, _bad, _canon, _words
from features.duels.social import are_friends, by_pid, make_pid, profile
from features.rapid.router import player
from features.rewards.service import DIAMONDS, MILESTONES, crown_of, level_of
from features.store.look import look_of

router = APIRouter(prefix="/rf", tags=["store"])
AFTER = ReturnDocument.AFTER
SHOP = [
    {"id": "streak_freeze", "slot": "powerup", "title": "Streak Freeze", "body": "Protects your streak for one missed day.", "price": 120, "consumable": True},
    {"id": "frame_gold", "slot": "frame", "title": "Gold Frame", "body": "Shining gold ring around your avatar.", "price": 250},
    {"id": "frame_neon", "slot": "frame", "title": "Neon Pulse", "body": "Cyan neon ring that pulses in duels.", "price": 400},
    {"id": "frame_fire", "slot": "frame", "title": "Inferno Frame", "body": "Blazing orange fire ring.", "price": 650},
    {"id": "frame_diamond", "slot": "frame", "title": "Diamond Crown", "body": "The rarest frame in the arena.", "price": 1200},
    {"id": "entry_spark", "slot": "entry", "title": "Neon Spark", "body": "Free for every student. Burst in with neon sparks.", "price": 0},
    {"id": "entry_rocket", "slot": "entry", "title": "Rocket Launch", "body": "Blast into the duel on a rocket trail.", "price": 300},
    {"id": "entry_lightning", "slot": "entry", "title": "Thunder Strike", "body": "Arrive with a lightning storm.", "price": 500},
    {"id": "entry_supercar", "slot": "entry", "title": "Supercar Drift", "body": "Drift in with speed lines and smoke.", "price": 800},
    {"id": "entry_crown", "slot": "entry", "title": "Royal Parade", "body": "A golden crown descends with sparkles.", "price": 1500},
    {"id": "entry_tornado", "slot": "entry", "title": "Cyclone Spin", "body": "Spin in on a roaring tornado.", "price": 600},
    {"id": "entry_meteor", "slot": "entry", "title": "Meteor Crash", "body": "Smash down like a burning meteor.", "price": 900},
    {"id": "entry_dragon", "slot": "entry", "title": "Dragon Inferno", "body": "Ride in on dragon fire and embers.", "price": 1800},
    {"id": "entry_phoenix", "slot": "entry", "title": "Phoenix Rise", "body": "Rise from flames on golden wings.", "price": 2000},
    {"id": "entry_galaxy", "slot": "entry", "title": "Galaxy Warp", "body": "Warp in through a swirling galaxy.", "price": 2500},
    {"id": "entry_blackhole", "slot": "entry", "title": "Black Hole", "body": "Emerge from a black hole. Legendary.", "price": 3000},
    {"id": "theme_inferno", "slot": "theme", "title": "Inferno Arena", "body": "Red-orange battle arena.", "price": 350},
    {"id": "theme_ocean", "slot": "theme", "title": "Deep Ocean", "body": "Calm teal depths.", "price": 350},
    {"id": "theme_gold", "slot": "theme", "title": "Royal Gold", "body": "Champion’s gold arena.", "price": 900},
]
GEM_SHOP = [  # diamond specials: never sold for coins
    {"id": "frame_ruby", "slot": "frame", "title": "Ruby Blaze", "body": "A burning ruby ring around your avatar.", "price": 0, "gems": {"red": 6}},
    {"id": "frame_sapphire", "slot": "frame", "title": "Sapphire Halo", "body": "A royal-blue halo that pulses in matches.", "price": 0, "gems": {"blue": 4}},
    {"id": "frame_emerald", "slot": "frame", "title": "Emerald Aura", "body": "Deep green glow for long streaks.", "price": 0, "gems": {"emerald": 2}},
    {"id": "frame_kohinoor", "slot": "frame", "title": "Kohinoor Crown", "body": "The rarest ring in the arena.", "price": 0, "gems": {"emerald": 3, "gold": 1}},
    {"id": "entry_ruby", "slot": "entry", "title": "Ruby Storm", "body": "Arrive inside a storm of red diamonds.", "price": 0, "gems": {"red": 10}},
    {"id": "entry_sapphire", "slot": "entry", "title": "Sapphire Comet", "body": "Streak in like a blue comet.", "price": 0, "gems": {"blue": 6}},
    {"id": "entry_emerald", "slot": "entry", "title": "Emerald Surge", "body": "Rise on a wave of green light.", "price": 0, "gems": {"emerald": 3}},
    {"id": "entry_kohinoor", "slot": "entry", "title": "Kohinoor Nova", "body": "A white-gold nova. Only for 20-streak legends.", "price": 0, "gems": {"kohinoor": 1}},
]
# Wit Cards' own characters (none from films, cartoons or real people): 4 free, then rare / epic / legendary for coins, 2 for diamonds.
_AV = [("av_topper", "Neon Topper", "common", 0), ("av_scholar", "Cyber Scholar", "common", 0), ("av_robo", "Robo Buddy", "common", 0), ("av_owl", "Owl Scholar", "common", 0),
       ("av_photon", "Photon Girl", "rare", 300), ("av_atom", "Atom Knight", "rare", 300), ("av_ninja", "Quantum Ninja", "rare", 400), ("av_rocket", "Rocket Ranger", "rare", 400),
       ("av_thunder", "Thunder Prince", "epic", 700), ("av_crystal", "Crystal Mage", "epic", 700), ("av_samurai", "Code Samurai", "epic", 800), ("av_ice", "Ice Titan", "epic", 800),
       ("av_phoenix", "Phoenix Warrior", "legendary", 1500), ("av_dragon", "Dragon Master", "legendary", 1500), ("av_galaxy", "Galaxy Queen", "legendary", 2000),
       ("av_nova", "Professor Nova", "legendary", 2000), ("av_ruby", "Ruby Striker", "diamond", 0), ("av_emperor", "Diamond Emperor", "diamond", 0)]
AVATAR_GEMS = {"av_ruby": {"red": 8, "blue": 2}, "av_emperor": {"emerald": 2, "gold": 1}}
AVATARS = [{"id": i, "slot": "avatar", "title": t, "rarity": r, "price": p, **({"gems": AVATAR_GEMS[i]} if i in AVATAR_GEMS else {})} for i, t, r, p in _AV]
BY_ID = {i["id"]: i for i in SHOP + GEM_SHOP + AVATARS}
FREE = {"entry_spark", *(a["id"] for a in AVATARS if not a["price"] and not a.get("gems"))}
QUESTS = [{"id": "q_sprint", "title": "Finish 1 Solo Sprint", "goal": 1, "stat": "sprints", "coins": 30},
          {"id": "q_correct", "title": "Get 25 cards correct", "goal": 25, "stat": "correct", "coins": 40},
          {"id": "q_duel", "title": "Win 1 duel", "goal": 1, "stat": "wins", "coins": 50}]
RUSH = [{"n": 1, "title": "Bronze", "coins": 25}, {"n": 3, "title": "Silver", "coins": 50}, {"n": 6, "title": "Gold", "coins": 80, "freezes": 1},
        {"n": 10, "title": "Royal", "coins": 120, "gems": {"blue": 1}}, {"n": 15, "title": "Phoenix", "coins": 200, "gems": {"gold": 1}}]
LABELS = {"red": "Red", "blue": "Blue", "emerald": "Emerald", "gold": "Gold", "kohinoor": "Kohinoor"}
ART = Path(__file__).resolve().parents[2] / "static" / "avatars"
ART_NAME = re.compile(r"^av_[a-z]+\.webp$")


class ItemIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: Optional[str] = Field(default=None, max_length=24)
    slot: Optional[str] = Field(default=None, max_length=10)  # equip with id null = unequip this slot
    rid: Optional[str] = Field(default=None, max_length=64)  # a retry of the same buy sends the same rid: charged once


class NameIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(max_length=80)


def db():
    return get_db()


async def prof(uid: str) -> dict:
    await profile(uid)  # makes sure the player has a pid and name, so their profile opens from anywhere
    return await db()["rf_profiles"].find_one({"uid": uid}, {"_id": 0}) or {"uid": uid}


def wallet(p: dict) -> dict:
    return {"coins": p.get("coins", 0), "freezes": p.get("freezes", 0), "diamonds": {c: int((p.get("diamonds") or {}).get(c, 0)) for c in DIAMONDS}}


def gem_line(g: dict) -> str:
    return ", ".join(f"{n} {LABELS[c]}" for c, n in g.items())


@router.get("/shop")
async def shop(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    p = await prof(await player(authorization, x_guest_id))
    owned, eq = set(p.get("owned") or []) | FREE, p.get("equipped") or {}
    items = [{**i, "owned": i["id"] in owned and not i.get("consumable"), "equipped": eq.get(i["slot"]) == i["id"] or (i["slot"] == "avatar" and look_of(p)["avatar"] == i["id"])}
             for i in SHOP + GEM_SHOP + AVATARS]
    return {**wallet(p), "items": items, "look": look_of(p), "theme": eq.get("theme")}


@router.post("/shop/buy")
async def buy(data: ItemIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    item = BY_ID.get(data.id or "")
    if not item:
        raise HTTPException(404, "Item not found.")
    if item["id"] in FREE:
        raise HTTPException(409, "You already own this. It is free for everyone.")
    gems, price = item.get("gems") or {}, item["price"]
    q = {"uid": uid, **({"coins": {"$gte": price}} if price else {}), **{f"diamonds.{c}": {"$gte": n} for c, n in gems.items()}}
    inc = {**({"coins": -price} if price else {}), **{f"diamonds.{c}": -n for c, n in gems.items()}, **{f"diamonds_spent.{c}": n for c, n in gems.items()}}
    if item.get("consumable"):
        update = {"$inc": {**inc, "freezes": 1}}
    else:
        q["owned"] = {"$ne": item["id"]}
        update = {"$inc": inc, "$addToSet": {"owned": item["id"]}}
    ref = f"{uid}:buy:{data.rid}" if data.rid else None
    if ref:  # the same buy sent again is never charged again: its once-only claim is taken first
        try:
            await db()["rf_claims"].insert_one({"_id": ref, "ts": time.time()})
        except DuplicateKeyError:
            return await shop(authorization, x_guest_id)
    got = await db()["rf_profiles"].find_one_and_update(q, update, projection={"_id": 0}, return_document=AFTER)
    if not got:
        if ref:
            await db()["rf_claims"].delete_one({"_id": ref})
        p = await prof(uid)
        if item["id"] in (p.get("owned") or []) and not item.get("consumable"):
            raise HTTPException(409, "You already own this.")
        if gems:
            have = wallet(p)["diamonds"]
            raise HTTPException(409, f"Not enough diamonds. You need {gem_line({c: n - have.get(c, 0) for c, n in gems.items() if have.get(c, 0) < n})}. Win them with Phoenix streaks.")
        raise HTTPException(409, f"Not enough coins — you need {price}. Earn more in sprints and duels.")
    return await shop(authorization, x_guest_id)


@router.post("/shop/equip")
async def equip(data: ItemIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    if data.id is None:
        if data.slot not in ("frame", "entry", "theme"):
            raise HTTPException(400, "Pick something to take off.")
        await db()["rf_profiles"].update_one({"uid": uid}, {"$unset": {f"equipped.{data.slot}": ""}}, upsert=True)
        return await shop(authorization, x_guest_id)
    item = BY_ID.get(data.id)
    p = await prof(uid)
    if not item or item.get("consumable"):
        raise HTTPException(404, "Item not found.")
    if item["id"] not in FREE and item["id"] not in (p.get("owned") or []):
        raise HTTPException(409, "Buy this avatar first." if item["slot"] == "avatar" else "Buy this item first.")
    sets = {"avatar": item["id"]} if item["slot"] == "avatar" else {f"equipped.{item['slot']}": item["id"]}
    await db()["rf_profiles"].update_one({"uid": uid}, {"$set": sets}, upsert=True)
    return await shop(authorization, x_guest_id)


@router.post("/profile/name")
async def set_name(data: NameIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    name = re.sub(r"\s+", " ", data.name).strip()[:24].strip()
    if not name:
        raise HTTPException(400, "Name required.")
    masked = re.sub(f"[{re.escape(MASKS)}]", "?", _canon(name))
    if any(_bad(w) for w in _words(masked) | _words(_canon(re.sub(f"[{re.escape(MASKS)}]", "", name)))):  # the Phase 16 filter
        raise HTTPException(400, "Please pick a different name.")
    if uid.startswith("a:") and ObjectId.is_valid(uid[2:]):  # an account's name is its account name everywhere
        await db()["accounts"].update_one({"_id": ObjectId(uid[2:])}, {"$set": {"name": name}})
    await db()["rf_profiles"].update_one({"uid": uid}, {"$set": {"name": name, "name_set": name}}, upsert=True)
    return {"name": name}


@router.get("/vault")
async def vault(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    p = await prof(await player(authorization, x_guest_id))
    held, spent = wallet(p)["diamonds"], p.get("diamonds_spent") or {}
    return {"total": sum(held.values()) + sum(int(v) for v in spent.values()), "best_phoenix": p.get("best_phoenix", 0),
            "rows": [{"colour": c, "label": f"{LABELS[c]} Diamond", "streak": n, "held": held[c]} for n, c in MILESTONES]}


async def today(uid: str) -> tuple:
    now = await clock()
    day = day_of(now)
    s = await db()["rf_day_stats"].find_one({"_id": f"{uid}:{day}"}) or {}
    return day, s, max(0, round(day_ends(day) - now))


@router.get("/rush")
async def rush(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Diamond Rush (REQ-466): chests at 1 / 3 / 6 / 10 / 15 diamonds won today, reset at midnight IST."""
    uid = await player(authorization, x_guest_id)
    day, s, left = await today(uid)
    paid = await claimed(uid, [f"rush:{day}:{c['n']}" for c in RUSH])
    won = int(s.get("gems", 0))
    return {"day": day, "won": won, "resets_in": left,
            "chests": [{**c, "reached": won >= c["n"], "claimed": f"rush:{day}:{c['n']}" in paid} for c in RUSH]}


@router.get("/quests")
async def quests(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    day, s, left = await today(uid)
    paid = await claimed(uid, [f"quest:{day}:{q['id']}" for q in QUESTS])
    return {"day": day, "resets_in": left, "items": [{**q, "progress": min(q["goal"], int(s.get(q["stat"], 0))), "done": int(s.get(q["stat"], 0)) >= q["goal"],
                                                       "claimed": f"quest:{day}:{q['id']}" in paid} for q in QUESTS]}


class ClaimIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(max_length=16)


async def pay_ref(uid: str, ref: str, inc: dict) -> bool:
    """Pays once per ref, ever: the claim is a unique document of its own (never trimmed), then the wallet moves."""
    try:
        await db()["rf_claims"].insert_one({"_id": f"{uid}:{ref}", "ts": time.time()})
    except DuplicateKeyError:
        return False
    await db()["rf_profiles"].update_one({"uid": uid}, {"$inc": inc}, upsert=True)
    return True


async def claimed(uid: str, refs: list) -> set:
    ids = [f"{uid}:{r}" for r in refs]
    return {d["_id"][len(uid) + 1:] async for d in db()["rf_claims"].find({"_id": {"$in": ids}}, {"_id": 1})}


@router.post("/rush/claim")
async def rush_claim(data: ClaimIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    day, s, _ = await today(uid)
    c = next((c for c in RUSH if str(c["n"]) == data.id), None)
    if not c:
        raise HTTPException(404, "Chest not found.")
    if int(s.get("gems", 0)) < c["n"]:
        raise HTTPException(409, f"Win {c['n'] - int(s.get('gems', 0))} more diamonds today to open this chest.")
    inc = {"coins": c["coins"], **({"freezes": c["freezes"]} if c.get("freezes") else {}), **{f"diamonds.{k}": v for k, v in (c.get("gems") or {}).items()}}
    if not await pay_ref(uid, f"rush:{day}:{c['n']}", inc):
        raise HTTPException(409, "You already opened this chest today.")
    return await rush(authorization, x_guest_id)


@router.post("/quests/claim")
async def quest_claim(data: ClaimIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    day, s, _ = await today(uid)
    q = next((q for q in QUESTS if q["id"] == data.id), None)
    if not q:
        raise HTTPException(404, "Quest not found.")
    if int(s.get(q["stat"], 0)) < q["goal"]:
        raise HTTPException(409, "Finish the quest first.")
    if not await pay_ref(uid, f"quest:{day}:{q['id']}", {"coins": q["coins"]}):
        raise HTTPException(409, "You already claimed this quest today.")
    return await quests(authorization, x_guest_id)


@router.get("/players/{pid}")
async def player_profile(pid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """A player's profile (REQ-470–473). Never phone numbers, PINs or anyone else's Friend Code; blocked: "Player not found."."""
    me = await player(authorization, x_guest_id)
    try:
        uid = me if pid == "me" else (await by_pid(pid))["uid"]
    except HTTPException:
        raise HTTPException(404, "Player not found.")
    if await db()["rf_blocks"].find_one({"$or": [{"uid": uid, "bid": me}, {"uid": me, "bid": uid}]}, {"_id": 1}):
        raise HTTPException(404, "Player not found.")
    p = await prof(uid)
    ds = await db()["rf_duels"].find({"status": "finished", "players.uid": uid}, {"_id": 0, "id": 1, "players": 1, "winner": 1, "created_ts": 1, "finished_ts": 1, "label": 1, "picks": 1, "team_mode": 1}).sort("created_ts", 1).to_list(500)
    wins = run = best = right = answered = 0
    h2h = {"you": 0, "them": 0, "played": 0}
    for d in ds:
        won = d.get("winner") == uid
        wins += won
        run = run + 1 if won else 0
        best = max(best, run)
        mine = next(x for x in d["players"] if x["uid"] == uid)
        right += sum(a.get("outcome") == "correct" for a in mine.get("answers", []))
        answered += sum(a.get("outcome") in ("correct", "incorrect") for a in mine.get("answers", []))
        if me != uid and any(x["uid"] == me for x in d["players"]):
            h2h["played"] += 1
            h2h["you"] += d.get("winner") == me
            h2h["them"] += won
    last = [{"label": d.get("label"), "won": d.get("winner") == uid, "tie": d.get("winner") == "tie",
             "vs": ", ".join(x["name"] for x in d["players"] if x["uid"] != uid)[:40], "score": next(x["score"] for x in d["players"] if x["uid"] == uid)} for d in ds[-5:][::-1]]
    held, spent = wallet(p)["diamonds"], p.get("diamonds_spent") or {}
    friend = me != uid and await are_friends(me, uid)
    return {"pid": make_pid(uid), "you": me == uid, "name": p.get("name") or "Player", "level": level_of(p.get("xp", 0)), "title": "Rapid Fire Champion" if p.get("cups_won") else "Rapid Fire Player",
            "crown": crown_of(p), **look_of(p), "friend": friend, "stats": {"matches": len(ds), "wins": wins, "win_rate": round(100 * wins / len(ds)) if ds else 0, "best_run": best,
                                                                              "accuracy": round(100 * right / answered) if answered else 0},
            "h2h": h2h if me != uid else None, "vault": {"total": sum(held.values()) + sum(int(v) for v in spent.values()), "best_phoenix": p.get("best_phoenix", 0)},
            "trophies": {"cups_won": p.get("cups_won", 0), "badges": len(p.get("badges") or []), "best_streak": p.get("best_streak", 0), "count": p.get("cups_won", 0) + len(p.get("badges") or [])},
            "entry_label": BY_ID[look_of(p)["entry"] or "entry_spark"]["title"], "last": last,
            **(await showcase(me, uid, p, ds))}


async def showcase(me: str, uid: str, p: dict, ds: list) -> dict:
    """Phase 25 (REQ-620, REQ-622): the same profile in the field names the arena's profile page reads. Read only."""
    from datetime import datetime, timezone
    from features.cups.squads import squad_of
    from features.duels.social import ONLINE_S, friend_code_of
    from features.rewards.service import BADGES
    iso = lambda ts: datetime.fromtimestamp(ts or 0, timezone.utc).isoformat()  # noqa: E731
    recent = []
    newest = await db()["rf_duels"].find({"status": "finished", "players.uid": uid}, {"_id": 0, "card_ids": 0, "links": 0}).sort("finished_ts", -1).limit(10).to_list(10)
    for d in newest:
        mine = next(x for x in d["players"] if x["uid"] == uid)
        others = [x for x in d["players"] if x["uid"] != uid]
        opp = others[0] if len(others) == 1 else {}
        picks = d.get("picks") or []
        recent.append({"id": d["id"], "subject": picks[0]["subject"] if len({x.get("subject") for x in picks}) == 1 and picks else "Mixed", "chapter": d.get("label") or "Mixed",
                       "label": d.get("label") or "Mixed", "won": d.get("winner") == uid, "tie": d.get("winner") == "tie", "players": len(d["players"]),
                       "score": mine.get("score", 0), "opp_score": opp.get("score", 0), "opp_name": f"{len(others)} players" if len(others) > 1 else opp.get("name") or "Rival",
                       "opp_pid": opp.get("pid") if opp and not str(opp.get("uid", "")).startswith("bot") else None, "opp_bot": str(opp.get("uid", "")).startswith("bot"),
                       "finished_at": iso(d.get("finished_ts") or d.get("created_ts"))})
    held, spent = wallet(p)["diamonds"], p.get("diamonds_spent") or {}
    cups = await db()["rf_cups"].find({"champion": uid, "status": "finished"}, {"_id": 0, "id": 1, "label": 1, "size": 1, "kind": 1, "players.bot": 1, "finished_ts": 1}).sort("finished_ts", -1).limit(5).to_list(5)
    out = {"is_me": me == uid, "online": time.time() - (p.get("seen_ts") or 0) < ONLINE_S, "seen_ts": p.get("seen_ts"),
           "recent": recent, "trophy_list": [{"id": b, "title": BADGES[b][0], "body": BADGES[b][1]} for b in BADGES if b in (p.get("badges") or [])],
           "diamonds": {c: int(held.get(c, 0)) + int(spent.get(c, 0)) for c in held}, "best_phoenix": p.get("best_phoenix", 0),
           "cups": {**(crown_of(p) or {"won": 0, "real": 0}), "played": await db()["rf_cups"].count_documents({"players.uid": uid, "status": "finished"}),
                    "recent": [{"id": c["id"], "label": c.get("label") or "Knockout Cup", "size": c.get("size", 0), "kind": c.get("kind") or "open",
                                "humans": sum(not x.get("bot") for x in c.get("players", [])), "finished_at": iso(c.get("finished_ts"))} for c in cups]}}
    if p.get("cups_won"):
        out["squad"] = squad_of(p)
    if me == uid:
        out["friend_code"] = await friend_code_of(uid)  # Phase 37a: guests have a Friend Code too
        out["friend_count"] = await db()["rf_friends"].count_documents({"uid": uid})
    else:
        out["relation"] = {"friend": await are_friends(me, uid), "follows_you": bool(await db()["rf_friends"].find_one({"uid": uid, "fid": me}, {"_id": 1})),
                           "blocked": bool(await db()["rf_blocks"].find_one({"uid": me, "bid": uid}, {"_id": 1}))}
        both = await db()["rf_duels"].find({"players.uid": {"$all": [me, uid]}, "players": {"$size": 2}, "status": "finished", "team_mode": {"$ne": True}},
                                           {"_id": 0, "id": 1, "winner": 1, "picks": 1, "finished_ts": 1}).sort("finished_ts", -1).to_list(2000)
        last = both[0] if both else None
        out["head_to_head"] = {"you": sum(d.get("winner") == me for d in both), "them": sum(d.get("winner") == uid for d in both), "played": len(both),
                               "last": {"id": last["id"], "won": last.get("winner") == me, "tie": last.get("winner") == "tie", "picks": last.get("picks") or []} if last else None}
    return out


@router.get("/players/{pid}/h2h")
async def head_to_head(pid: str, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Phase 25 (REQ-622): every 1 v 1 match between you and this player, newest first (last 30). Read only."""
    from datetime import datetime, timezone
    me = await player(authorization, x_guest_id)
    try:
        uid = (await by_pid(pid))["uid"]
    except HTTPException:
        raise HTTPException(404, "Player not found.")
    if uid == me or await db()["rf_blocks"].find_one({"$or": [{"uid": uid, "bid": me}, {"uid": me, "bid": uid}]}, {"_id": 1}):
        raise HTTPException(404, "Player not found.")
    docs = await db()["rf_duels"].find({"players.uid": {"$all": [me, uid]}, "players": {"$size": 2}, "status": "finished", "team_mode": {"$ne": True}},
                                       {"_id": 0, "id": 1, "label": 1, "picks": 1, "winner": 1, "finished_ts": 1, "created_ts": 1, "players.uid": 1, "players.score": 1}).sort("finished_ts", -1).limit(30).to_list(30)
    score = lambda d, u: next((x.get("score", 0) for x in d["players"] if x["uid"] == u), 0)  # noqa: E731
    return {"items": [{"id": d["id"], "subject": (d.get("picks") or [{}])[0].get("subject") or "Mixed", "chapter": d.get("label"), "label": d.get("label") or "Mixed",
                       "picks": d.get("picks") or [], "you": score(d, me), "them": score(d, uid), "won": d.get("winner") == me, "tie": d.get("winner") == "tie",
                       "finished_at": datetime.fromtimestamp(d.get("finished_ts") or d.get("created_ts") or 0, timezone.utc).isoformat()} for d in docs]}


@router.get("/art/avatar/{name}")
async def avatar_art(name: str):
    if not ART_NAME.match(name) or not (ART / name).is_file():
        raise HTTPException(404, "Not found.")
    return FileResponse(ART / name, media_type="image/webp", headers={"Cache-Control": "public, max-age=31536000, immutable"})


SCENES = Path(__file__).resolve().parents[2] / "static" / "arena"
SCENE_NAME = re.compile(r"^[a-z0-9_]+\.webp$")


@router.get("/art/arena/{name}")
async def arena_art(name: str):
    """Phase 23: the big arena scenes (stadium, race, space, lion, range backdrops) load lazily, never in the app install."""
    if not SCENE_NAME.match(name) or not (SCENES / name).is_file():
        raise HTTPException(404, "Not found.")
    return FileResponse(SCENES / name, media_type="image/webp", headers={"Cache-Control": "public, max-age=31536000, immutable"})


async def ensure_indexes(d) -> None:
    return None
