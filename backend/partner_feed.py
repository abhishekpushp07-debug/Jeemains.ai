"""Live data feed for the partner app (its Rank and Rapid Fire data; its Stories content is its own; plan.md section 3).

The partner's server reads JEELIVE's Rapid Fire and Rank data with its own partner key (server to server, read-only):
  GET  /api/partner/v1/feed/versions                      every dataset's version, item count and set hash
  GET  /api/partner/v1/feed/{dataset}/changes?since=N     what was added, changed or retired after version N (pages)
  GET  /api/partner/v1/feed/{dataset}/file?id=...         the bytes of a file item (Rank tables, pictures, sounds)
  GET  /api/partner/v1/feed/log                           the change log people can read
  POST /api/partner/v1/feed/applied   {dataset, version}  "applied version N"
  POST /api/partner/v1/feed/failed    {dataset, version, message}

How a change reaches them: while the feed is on, every dataset is compared with its last snapshot every 4 minutes
(scan below). Any difference raises that dataset's version by one, keeps each changed item as it is now (so a version
is one consistent snapshot), writes a log line and queues a signed "data.changed" message to the partner's address,
repeated with growing gaps for 24 hours until their server answers 2xx (deliver below). Their own 15-minute check of
/versions covers a lost message. Nothing is ever deleted: an item that went away, or a card marked retired, stays as
state "retired". While a scan is writing, /changes answers 503 (Retry-After) so nobody reads half a version; a client
that pages with &version=V gets 409 once V has moved on and starts again, so it applies all of V or nothing.

Never in the feed: any student's data, keys or passwords. The feed is off until the owner switches it on in the
"Partner app" panel (partner_panel.py); off, every route answers 503 and nothing is scanned or sent."""
import asyncio
import hashlib
import hmac
import json
import logging
import secrets
import time
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import urlparse

import httpx
from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, ConfigDict, Field
from pymongo import UpdateOne
from pymongo.errors import DuplicateKeyError

import health_stats
from database import take_turn

logger = logging.getLogger("jeelive")
CONTRACT = "jeelive.partner.feed.v1"
BACKEND = Path(__file__).resolve().parent
FRONT_ASSETS = BACKEND.parent / "frontend" / "assets"
RF_ART = BACKEND / "rf_art"
RANK_DATA = BACKEND / "rank_data"
CHAPTERS = (BACKEND / "rapidfire" / "chapters.json", BACKEND / "rapidfire" / "neet_chapters.json")
DATASETS = {
    "rf_cards": "Rapid Fire question cards (JEE and NEET): subject, chapter, prompt, options, answer, explanation, diagram",
    "rf_chapters": "Rapid Fire chapter lists per exam",
    "rf_daily": "All India Rapid daily sets (the cards of each exam and day)",
    "rf_rules": "Rapid Fire tables: store, gem store, avatars, quests, badges, diamond milestones, rush tiers, cups, leagues, duels, rooms, gangs, squads, bot names",
    "rank_tables": "Rank data files: JEE Main marks/percentile/rank, colleges, programs, seats and closing ranks; BITSAT; COMEDK; WBJEE; JEE Advanced",
    "assets": "Every icon, avatar, frame, gem, crown, badge, picture, sound and font of Rank and Rapid Fire",
}
SCAN_EVERY = 240          # seconds between two scans while the feed is on (a change is seen within about 5 minutes)
INLINE_MAX = 256 * 1024   # a JSON item bigger than this is fetched with /file like a file item
PAGE = 500
RETRY = (0, 60, 120, 300, 600, 1800, 3600)  # seconds before attempt 1, 2, 3, ...; then hourly, for 24 hours
GIVE_UP = 24 * 3600
NO_STORE = {"Cache-Control": "no-store"}
FILE_KINDS = {".webp": "image/webp", ".png": "image/png", ".m4a": "audio/mp4", ".ttf": "font/ttf", ".json": "application/json",
              ".gz": "application/gzip", ".txt": "text/plain"}


def _now():
    return datetime.now(timezone.utc)


def _iso(value):
    return value.replace(tzinfo=timezone.utc).isoformat() if isinstance(value, datetime) else None


def canonical(data) -> bytes:
    return json.dumps(data, sort_keys=True, separators=(",", ":"), ensure_ascii=False, default=list).encode()


def digest(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _json_item(data, retired=False) -> dict:
    raw = canonical(data)
    # Kept as its JSON form (number keys such as a cup's round names become text, as every partner reads them).
    return {"kind": "json", "hash": digest(raw), "size": len(raw), "state": "retired" if retired else "live", "data": json.loads(raw)}


def _file_item(path: Path, root: Path, prefix: str) -> tuple:
    raw = path.read_bytes()
    return f"{prefix}/{path.relative_to(root).as_posix()}", {"kind": "file", "hash": digest(raw), "size": len(raw), "state": "live",
                                                             "path": str(path)}


def rules() -> dict:
    """The Rapid Fire tables kept in code, one item each (read here so the feed and the book use the same values)."""
    import cups, daily, duels, gamify, gangs, leagues, rooms, shop, social, squads
    return {
        "store": shop.SHOP, "gem_store": shop.GEM_SHOP, "free_entry": shop.FREE_ENTRY,
        "avatars": [{k: v for k, v in a.items() if k != "prompt"} for a in shop.AVATAR_ITEMS],
        "quests": shop.QUESTS, "bot_names": shop.RIVAL_NAMES,
        "badges": {k: {"title": v[0], "body": v[1]} for k, v in gamify.BADGES.items()},
        # A diamond is won at 3, 5, 10, 15 and 20 right answers in a row inside one match (gamify.phoenix);
        # a Diamond Rush chest opens at that many diamonds won today (gamify.rush_of).
        "diamond_milestones": [{"correct_in_a_row": d, "diamond": c} for d, c in gamify.MILESTONES],
        "rush_tiers": [{"diamonds_today": w, "chest": n, "coins": c, "extra": x} for w, n, c, x in gamify.RUSH],
        "cups": {"cards": cups.CUP_CARDS, "lobby_seconds": cups.LOBBY_SECONDS, "break_seconds": cups.BREAK_SECONDS,
                 "round_names": cups.ROUND_NAMES, "max_spectators": cups.MAX_SPECTATORS, "night_seats": cups.NIGHT_SEATS,
                 "night_lead_seconds": cups.NIGHT_LEAD, "night_guard_seconds": cups.NIGHT_GUARD, "night_remind_seconds": cups.NIGHT_REMIND,
                 "night_picks": cups.NIGHT_PICKS, "doors_seconds": cups.DOORS_SECONDS,
                 "gems_by_size": {str(k): {"winner": w, "runner_up": r} for k, (w, r) in cups.CUP_GEMS.items()}},
        "leagues": {"friend_prizes": leagues.FRIEND_PRIZES, "board_size": leagues.BOARD_SIZE},
        "duels": {"cards": duels.DUEL_CARDS, "wait_seconds": duels.WAIT_SECONDS, "max_players": duels.MAX_PLAYERS, "max_watchers": duels.MAX_WATCHERS},
        "daily": {"subjects": daily.SUBJECTS, "per_subject": daily.PER_SUBJECT, "grace_seconds": daily.GRACE, "start_in_seconds": daily.START_IN,
                  "reveal_seconds": daily.REVEAL},
        "rooms": {"room_seconds": rooms.ROOM_SECONDS, "seats": rooms.SEATS, "max_invites": rooms.MAX_INVITES},
        "gangs": {"emblems": gangs.EMBLEMS, "batch_members": gangs.BATCH_MEMBERS},
        "squads": squads.SQUADS,
        "social": {"online_seconds": social.ONLINE_SECONDS, "badla_max": social.BADLA_MAX, "titles": social.TITLES, "max_friends": social.MAX_FRIENDS,
                   "friend_code_alphabet": social.CODE_ALPHABET},
    }


def _files(root: Path, prefix: str) -> dict:
    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file():
            key, item = _file_item(p, root, prefix)
            out[key] = item
    return out


async def current_items(db, name: str) -> dict:
    """Every item of a dataset as it is right now: {id: {kind, hash, size, state, data | path}}."""
    if name == "rf_cards":
        rows = await db.rf_cards.find({}, {"_id": 0}).to_list(None)
        return {r["id"]: _json_item(r, bool(r.get("retired"))) for r in rows if r.get("id")}
    if name == "rf_daily":
        rows = await db.rf_daily.find({}, {"_id": 0}).to_list(None)
        return {f'{r.get("exam", "JEE")}:{r["day"]}': _json_item(r) for r in rows if r.get("day")}
    if name == "rf_chapters":
        return {p.stem: _json_item(json.loads(p.read_text())) for p in CHAPTERS if p.exists()}
    if name == "rf_rules":
        return {k: _json_item(v) for k, v in rules().items()}
    if name == "rank_tables":
        return await asyncio.to_thread(_files, RANK_DATA, "rank_data")
    if name == "assets":
        # Everything, the fonts, their licences and the design tokens in website-2026-10-26 too (the same look in both apps).
        return await asyncio.to_thread(lambda: {**_files(FRONT_ASSETS, "app"), **_files(RF_ART, "rf_art")})
    raise KeyError(name)


def set_hash(items: dict) -> str:
    return digest("\n".join(f"{k} {v['hash']} {v['state']}" for k, v in sorted(items.items())).encode())


async def settings(db) -> dict:
    return await db.partner_settings.find_one({"_id": "feed"}) or {"_id": "feed", "on": False}


LOCK_STALE = 900  # seconds: a scan lock older than this was left by a server copy that stopped
SEND_LEASE = 60  # seconds a message is taken by the server copy sending it


async def claim(db, name: str, who: str) -> bool:
    """One scan of a dataset at a time: the 4-minute loop, Send now and a package build may meet."""
    try:
        await db.partner_feed_versions.find_one_and_update(
            {"_id": name, "$or": [{"lock_by": {"$in": [None, who]}}, {"lock_at": {"$lt": time.time() - LOCK_STALE}}]},
            {"$set": {"lock_by": who, "lock_at": time.time()}}, upsert=True)
    except DuplicateKeyError:  # held by another scan: the filter missed it and the upsert met the existing row
        return False
    return True


async def release(db, name: str, who: str):
    await db.partner_feed_versions.update_one({"_id": name, "lock_by": who}, {"$set": {"lock_by": None}})


async def scan(db, name: str, held: str | None = None) -> dict | None:
    """Compare a dataset with its snapshot; on any difference raise its version and queue the message. None: no change,
    or another scan of it is running (the next round catches up). `held`: the caller already holds the lock."""
    who = held or uuid.uuid4().hex
    if not held and not await claim(db, name, who):
        return None
    try:
        return await _scan(db, name)
    finally:
        if not held:
            await release(db, name, who)


async def _scan(db, name: str) -> dict | None:
    items = await current_items(db, name)
    stored = {d["id"]: d for d in await db.partner_feed_items.find({"dataset": name}, {"_id": 0, "id": 1, "hash": 1, "state": 1}).to_list(None)}
    added = [k for k in items if k not in stored]
    changed = [k for k in items if k in stored and (stored[k]["hash"], stored[k]["state"]) != (items[k]["hash"], items[k]["state"])]
    gone = [k for k, s in stored.items() if k not in items and s["state"] != "retired"]
    head = await db.partner_feed_versions.find_one({"_id": name}) or {}
    current = int(head.get("version") or 0)
    # Items a scan that failed half-way wrote for a version that never came out: the next version carries them.
    stranded = [d["id"] for d in await db.partner_feed_items.find({"dataset": name, "v": {"$gt": current}}, {"_id": 0, "id": 1}).to_list(None)]
    if not (added or changed or gone or stranded):
        if head.get("scanning"):  # left by a scan whose server stopped half-way: this one holds the lock, so nobody is writing
            await db.partner_feed_versions.update_one({"_id": name}, {"$set": {"scanning": False}})
            v = int(head.get("version") or 0)
            if v >= 1 and not await db.partner_feed_deliveries.find_one({"dataset": name, "version": {"$gte": v}}, {"_id": 1}):
                await queue(db, name, v, head.get("changed_at"))  # the stopped scan never queued its message
        return None
    version = current + 1
    await db.partner_feed_versions.update_one({"_id": name}, {"$set": {"scanning": True, "scan_started": time.time()}}, upsert=True)
    try:
        ops = []
        for k in added + changed:
            it = items[k]
            doc = {"hash": it["hash"], "size": it["size"], "state": it["state"], "kind": it["kind"], "v": version}
            if it["kind"] == "json":
                doc["data"] = it["data"]
            else:
                doc["path"] = it["path"]
            ops.append(UpdateOne({"dataset": name, "id": k}, {"$set": doc, "$setOnInsert": {"first_v": version}}, upsert=True))
        ops += [UpdateOne({"dataset": name, "id": k}, {"$set": {"state": "retired", "v": version}}) for k in gone]
        for i in range(0, len(ops), 1000):
            await db.partner_feed_items.bulk_write(ops[i:i + 1000], ordered=False)
        if stranded:
            await db.partner_feed_items.update_many({"dataset": name, "v": {"$gt": current}}, {"$set": {"v": version}})
        retired_now = [k for k in changed if items[k]["state"] == "retired" and stored[k]["state"] != "retired"] + gone
        counts = {"added": len(added), "changed": len([k for k in changed if k not in retired_now]) + len(set(stranded) - set(added + changed + gone)),
                  "retired": len(retired_now)}
        live = sum(1 for v in items.values() if v["state"] == "live")
        all_rows = {**{k: {"hash": s["hash"], "state": "retired" if k in gone else s["state"]} for k, s in stored.items()},
                    **{k: {"hash": v["hash"], "state": v["state"]} for k, v in items.items()}}
        at = _now()
        await db.partner_feed_log.insert_one({"dataset": name, "version": version, "at": at, **counts})
        await db.partner_feed_versions.update_one({"_id": name}, {"$set": {"version": version, "changed_at": at, "items": live,
                                                                           "retired": len(all_rows) - live, "hash": set_hash(all_rows)}})
        await queue(db, name, version, at)
        return {"dataset": name, "version": version, **counts}
    finally:
        await db.partner_feed_versions.update_one({"_id": name}, {"$set": {"scanning": False}})


async def scan_all(db, held: str | None = None) -> list:
    out = []
    for name in DATASETS:
        try:
            r = await scan(db, name, held)
        except Exception:  # noqa: BLE001 - one dataset failing must not stop the others
            logger.exception("partner feed scan failed: %s", name)
            await db.partner_feed_errors.insert_one({"at": _now(), "side": "jeelive", "dataset": name, "message": "scan failed"})
            continue
        if r:
            out.append(r)
    await db.rf_meta.update_one({"_id": "partner_scan_at"}, {"$set": {"ts": time.time()}}, upsert=True)
    return out


async def queue(db, name: str, version: int, at=None):
    """One message per dataset at a time: a newer version replaces a message still waiting for an older one, never the
    other way round."""
    now = _now()
    if await db.partner_feed_deliveries.find_one({"dataset": name, "state": "pending", "version": {"$gt": version}}, {"_id": 1}):
        return
    await db.partner_feed_deliveries.update_many({"dataset": name, "state": "pending", "version": {"$lte": version}},
                                                 {"$set": {"state": "superseded", "ended_at": now}})
    await db.partner_feed_deliveries.insert_one({"id": str(uuid.uuid4()), "dataset": name, "version": version, "changed_at": at or now,
                                                 "created_at": now, "next_at": now, "attempts": 0, "state": "pending", "last": None})


async def requeue(db, name: str) -> bool:
    """Send now: the dataset's current version once more, under its scan lock, so a scan's newer message is never
    replaced by an older one. False: nothing to send, or a scan is running (it queues its own message)."""
    who = uuid.uuid4().hex
    if not await claim(db, name, who):
        return False
    try:
        head = await db.partner_feed_versions.find_one({"_id": name}) or {}
        version = int(head.get("version") or 0)
        if version >= 1:
            await queue(db, name, version, head.get("changed_at"))
        return version >= 1
    finally:
        await release(db, name, who)


def signature(secret: str, ts: int, body: bytes) -> str:
    return "t=%d,v1=%s" % (ts, hmac.new(secret.encode(), str(ts).encode() + b"." + body, hashlib.sha256).hexdigest())


def webhook_ok(url: str) -> bool:
    """https only; http only for a stand-in partner on this machine (tests)."""
    u = urlparse(url or "")
    return bool(u.netloc) and (u.scheme == "https" or (u.scheme == "http" and u.hostname in ("127.0.0.1", "localhost")))


async def deliver(db, client: httpx.AsyncClient | None = None) -> int:
    """Send every message that is due. Returns how many were sent (any answer)."""
    s = await settings(db)
    if not s.get("on") or not webhook_ok(s.get("webhook_url", "")) or not s.get("secret"):
        return 0
    now = _now()
    due = await db.partner_feed_deliveries.find({"state": "pending", "next_at": {"$lte": now}}).sort("created_at", 1).to_list(50)
    own = client is None
    client = client or httpx.AsyncClient(timeout=10, follow_redirects=False)
    sent = 0
    try:
        for d in due:
            created = d["created_at"].replace(tzinfo=timezone.utc)
            if (now - created).total_seconds() > GIVE_UP:
                await db.partner_feed_deliveries.update_one({"id": d["id"]}, {"$set": {"state": "gave_up", "ended_at": now}})
                continue
            # One sender per message (the loop and Send now may meet): it is taken for a minute while it is sent.
            if not await db.partner_feed_deliveries.find_one_and_update({"id": d["id"], "state": "pending", "next_at": d["next_at"]},
                                                                        {"$set": {"next_at": _now() + timedelta(seconds=SEND_LEASE)}}):  # held from the moment it is taken
                continue
            body = canonical({"contract_version": CONTRACT, "event": "data.changed", "delivery_id": d["id"], "dataset": d["dataset"],
                              "version": d["version"], "changed_at": _iso(d["changed_at"])})
            ts = int(time.time())
            try:
                r = await client.post(s["webhook_url"], content=body, headers={
                    "Content-Type": "application/json", "User-Agent": "JEELIVE-Partner-Feed/1",
                    "X-JEELIVE-Signature": signature(s["secret"], ts, body), "X-JEELIVE-Delivery": d["id"]})
                status, ok = r.status_code, 200 <= r.status_code < 300
            except httpx.HTTPError as e:
                status, ok = type(e).__name__, False
            sent += 1
            attempts = d["attempts"] + 1
            if ok:
                await db.partner_feed_deliveries.update_one({"id": d["id"]}, {"$set": {"state": "confirmed", "attempts": attempts, "last": status, "ended_at": _now()}})
                continue
            wait = RETRY[attempts] if attempts < len(RETRY) else 3600
            await db.partner_feed_deliveries.update_one({"id": d["id"]}, {"$set": {"attempts": attempts, "last": status,
                                                                                   "next_at": datetime.fromtimestamp(time.time() + wait, timezone.utc)}})
            await db.partner_feed_errors.insert_one({"at": _now(), "side": "message", "dataset": d["dataset"], "version": d["version"],
                                                     "message": f"their server answered {status}"})
    finally:
        if own:
            await client.aclose()
    return sent


async def loop(db):
    """Every 30 seconds while the feed is on: a scan when 4 minutes have passed (one server copy), then the messages due."""
    while True:
        await asyncio.sleep(30)
        began, ok, worked = time.monotonic(), True, False
        try:
            if (await settings(db)).get("on"):
                last = (await db.rf_meta.find_one({"_id": "partner_scan_at"}) or {}).get("ts", 0)
                if time.time() - last >= SCAN_EVERY and await take_turn(db, "partner_scan", 200):
                    worked = True
                    await scan_all(db)
                if await take_turn(db, "partner_send", 25):
                    worked = bool(await deliver(db)) or worked
        except Exception:  # noqa: BLE001 - the next round must still come
            ok = False
            logger.exception("partner feed round failed")
        if worked or not ok:
            await health_stats.job("partner_feed", ok, time.monotonic() - began, db)


def new_key() -> str:
    return "jlp_" + secrets.token_urlsafe(32)


class Applied(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dataset: str = Field(max_length=40)
    version: int = Field(ge=1)


class Failed(Applied):
    message: str = Field(default="", max_length=500)


def make_router(db):
    router = APIRouter(prefix="/partner/v1/feed")

    async def partner(request: Request) -> dict:
        s = await settings(db)
        if not s.get("on"):
            raise HTTPException(503, "The partner feed is switched off.", headers=NO_STORE)
        token = request.headers.get("authorization", "").removeprefix("Bearer ").strip()
        h = digest(token.encode()) if 20 <= len(token) <= 200 else ""
        prev_ok = s.get("prev_key_sha256") and s.get("prev_until", 0) > time.time() and hmac.compare_digest(h, s["prev_key_sha256"])
        if not h or not (hmac.compare_digest(h, s.get("key_sha256") or "") or prev_ok):
            raise HTTPException(401, "Wrong or missing partner key.", headers=NO_STORE)
        await db.partner_settings.update_one({"_id": "feed"}, {"$set": {"last_seen": _now()}})
        return s

    def known(dataset: str):
        if dataset not in DATASETS:
            raise HTTPException(404, "No such dataset.", headers=NO_STORE)

    def envelope(data: dict) -> JSONResponse:
        return JSONResponse({"contract_version": CONTRACT, "generated_at_utc": _iso(_now()), **data}, headers=NO_STORE)

    @router.get("/versions")
    async def versions(request: Request):
        await partner(request)
        heads = {d["_id"]: d for d in await db.partner_feed_versions.find({}).to_list(None)}
        return envelope({"datasets": [{"dataset": n, "about": about, "version": heads.get(n, {}).get("version", 0),
                                       "changed_at": _iso(heads.get(n, {}).get("changed_at")), "items": heads.get(n, {}).get("items", 0),
                                       "retired": heads.get(n, {}).get("retired", 0), "hash": heads.get(n, {}).get("hash")}
                                      for n, about in DATASETS.items()]})

    @router.get("/{dataset}/changes")
    async def changes(dataset: str, request: Request, since: int = Query(0, ge=0), version: int | None = Query(None, ge=1),
                      after: str = Query("", max_length=300), limit: int = Query(PAGE, ge=1, le=1000)):
        await partner(request)
        known(dataset)
        head = await db.partner_feed_versions.find_one({"_id": dataset}) or {}
        if head.get("scanning"):
            raise HTTPException(503, "A new version is being written. Try again in 30 seconds.", headers={**NO_STORE, "Retry-After": "30"})
        current = int(head.get("version") or 0)
        if version is not None and version != current:
            raise HTTPException(409, f"Version {version} has moved on to {current}. Start again from since={since}.", headers=NO_STORE)
        q = {"dataset": dataset, "v": {"$gt": since, "$lte": current}}
        if after:
            q["id"] = {"$gt": after}
        rows = await db.partner_feed_items.find(q, {"_id": 0, "dataset": 0, "path": 0}).sort("id", 1).limit(limit + 1).to_list(limit + 1)
        more = len(rows) > limit
        rows = rows[:limit]
        items = []
        for r in rows:
            it = {"id": r["id"], "state": r["state"], "kind": r["kind"], "hash": r["hash"], "size": r["size"], "version": r["v"]}
            if r["kind"] == "json" and r["size"] <= INLINE_MAX:
                it["data"] = r.get("data")
            else:
                it["file"] = f"/api/partner/v1/feed/{dataset}/file?id={r['id']}"
            items.append(it)
        return envelope({"dataset": dataset, "since": since, "version": current, "items": items,
                         "next_after": rows[-1]["id"] if more and rows else None})

    @router.get("/{dataset}/file")
    async def file(dataset: str, request: Request, id: str = Query(..., max_length=300)):
        await partner(request)
        known(dataset)
        r = await db.partner_feed_items.find_one({"dataset": dataset, "id": id}, {"_id": 0})
        if not r:
            raise HTTPException(404, "No such item.", headers=NO_STORE)
        if r["kind"] == "json":
            raw = canonical(r.get("data"))
            kind = "application/json"
        else:
            path = Path(r["path"])
            try:
                raw = await asyncio.to_thread(path.read_bytes)
            except OSError:
                raise HTTPException(409, "This file has changed since the last version. Read /changes again.", headers=NO_STORE)
            kind = FILE_KINDS.get(path.suffix, "application/octet-stream")
        if not hmac.compare_digest(digest(raw), r["hash"]):
            raise HTTPException(409, "This file has changed since the last version. Read /changes again.", headers=NO_STORE)
        return Response(raw, media_type=kind, headers={**NO_STORE, "X-Content-SHA256": r["hash"], "X-Item-Version": str(r["v"])})

    @router.get("/log")
    async def log(request: Request, limit: int = Query(100, ge=1, le=1000)):
        await partner(request)
        rows = await db.partner_feed_log.find({}, {"_id": 0}).sort("at", -1).limit(limit).to_list(limit)
        return envelope({"entries": [{**r, "at": _iso(r["at"])} for r in rows]})

    @router.post("/applied")
    async def applied(data: Applied, request: Request):
        await partner(request)
        known(data.dataset)
        head = await db.partner_feed_versions.find_one({"_id": data.dataset}, {"version": 1}) or {}
        if data.version > int(head.get("version") or 0):
            raise HTTPException(409, "JEELIVE has not made this version yet. Read /versions.", headers=NO_STORE)
        await db.partner_feed_applied.update_one({"_id": data.dataset}, {"$set": {"version": data.version, "at": _now()}}, upsert=True)
        return envelope({"ok": True})

    @router.post("/failed")
    async def failed(data: Failed, request: Request):
        await partner(request)
        known(data.dataset)
        await db.partner_feed_errors.insert_one({"at": _now(), "side": "partner", "dataset": data.dataset, "version": data.version,
                                                 "message": data.message})
        return envelope({"ok": True})

    return router


async def ensure_indexes(db):
    await db.partner_feed_items.create_index([("dataset", 1), ("id", 1)], unique=True)
    await db.partner_feed_items.create_index([("dataset", 1), ("v", 1), ("id", 1)])
    await db.partner_feed_log.create_index([("at", -1)])
    await db.partner_feed_log.create_index([("dataset", 1), ("version", 1)])
    await db.partner_feed_deliveries.create_index("id", unique=True)
    await db.partner_feed_deliveries.create_index([("state", 1), ("next_at", 1)])
    await db.partner_feed_errors.create_index([("at", -1)])
