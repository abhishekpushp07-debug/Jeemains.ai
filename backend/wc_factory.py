"""Witcircle V8 card factory in the app (Parts 4-6): the sourced cards made by plan/witcircle/v8/factory/release.py
(wc_cards_sourced.json, read at every start), their pictures and the owner's switches.

- A batch's cards are held until the owner approves the batch in the control room (the pilot report first); any source
  can be switched off at once. Both are read again within 30 seconds on every copy of the server (wc_neet.held).
- Pictures live in Emergent object storage (witcircle/cards/...); GET /api/rf/pictures/{id}?v=<sha> hands one out and a
  phone keeps it for a year, so the app stays small and a card's picture is fetched only when the card is shown.
- Sourced cards are dealt before the older cards of their chapter (rapid_deck.choose); an older card the factory found
  to be the same question (`twin_of`) is dealt only while its sourced twin is not.
Nothing is deleted: a card changed by a later release keeps its earlier text in wc_card_versions, and every approval or
source switch is in wc_card_log (the control room's history)."""
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

import httpx
from fastapi import APIRouter, HTTPException, Request, Response
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field

SOURCED = Path(__file__).parent / "wc_cards_sourced.json"
STORAGE_URL = ((os.environ.get("INTEGRATION_PROXY_URL") or "").strip() or "https://integrations.emergentagent.com").rstrip("/") + "/objstore/api/v1/storage"
FIELDS = ("subject", "chapter", "topic", "prompt", "options", "answer", "explain", "year", "diagram", "reveal", "source", "provenance")
NO_STORE = {"Cache-Control": "no-store"}
SHOWN = {"_id": 0, "id": 1, "subject": 1, "chapter": 1, "prompt": 1, "options": 1, "answer": 1, "explain": 1, "diagram": 1, "reveal": 1,
         "source": 1, "year": 1, "batch": 1, "sample": 1}


def fingerprint(card: dict) -> str:
    return hashlib.sha256(json.dumps({k: card.get(k) for k in FIELDS}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()


def released() -> dict:
    return json.loads(SOURCED.read_text()) if SOURCED.exists() else {}


async def ensure_indexes(db):
    await db.rf_cards.create_index("batch", sparse=True)
    await db.rf_cards.create_index("twin_of", sparse=True)


async def apply_sourced(db) -> dict:
    """The released cards into rf_cards (new ones added, changed ones updated with the old text kept), at every start."""
    data, now = released(), datetime.now(timezone.utc)
    added = changed = 0
    for b in data.get("batches", []):
        await db.wc_factory_batches.update_one({"_id": b["id"]}, {"$setOnInsert": {"approved": False, "at": now},
                                                                 "$set": {"title": b.get("title"), "made": b.get("made")}}, upsert=True)
    for p in data.get("pictures", []):
        await db.wc_pictures.update_one({"_id": p["id"]}, {"$set": {k: p.get(k) for k in ("path", "sha", "w", "h", "type", "title", "credit")}}, upsert=True)
    for c in data.get("cards", []):
        doc = {**{k: c.get(k) for k in FIELDS}, "id": c["id"], "exam": "NEET", "syllabus": "NEET UG", "batch": c["batch"], "formula": "",
               "review_status": "factory_v8", "sample": bool(c.get("sample")), "factory_fp": fingerprint(c)}
        old = await db.rf_cards.find_one({"id": c["id"]}, {"_id": 0})
        if old is None:
            await db.rf_cards.insert_one({**doc, "retired": False, "added_at": now.isoformat()})  # text: cards are sent as JSON
            added += 1
        elif old.get("factory_fp") != doc["factory_fp"]:
            n = await db.wc_card_versions.count_documents({"card": c["id"]})
            await db.wc_card_versions.insert_one({"card": c["id"], "version": n + 1, "was": old, "why": "card factory: released again", "by": "factory", "at": now})
            await db.rf_cards.update_one({"id": c["id"]}, {"$set": doc})
            changed += 1
        if c.get("twins"):
            await db.rf_cards.update_many({"id": {"$in": c["twins"]}, "exam": "NEET", "batch": {"$exists": False}, "twin_of": {"$exists": False}},
                                          {"$set": {"twin_of": c["id"]}})
    # a sourced card the latest release no longer carries (it waits for its chapter's pictures) is not dealt: marked,
    # never deleted; it is dealt again as soon as a release carries it
    ids = [c["id"] for c in data.get("cards", [])]
    if data:
        out = await db.rf_cards.update_many({"batch": {"$exists": True}, "id": {"$nin": ids}, "factory_out": {"$ne": True}},
                                            {"$set": {"factory_out": True, "factory_out_at": now.isoformat()}})
        back = await db.rf_cards.update_many({"id": {"$in": ids}, "factory_out": True}, {"$unset": {"factory_out": "", "factory_out_at": ""}})
    return {"cards": len(data.get("cards", [])), "added": added, "changed": changed,
            "out": out.modified_count if data else 0, "back": back.modified_count if data else 0}


async def apply_attach(db) -> dict:
    """V8 pictures on existing text cards (released "attach" list): shown while their batch is approved and their
    source is on, taken off again (the card as it was) when the owner holds the batch or switches the source off.
    The card's words never change; each change keeps the card's earlier state in wc_card_versions."""
    data, now = released(), datetime.now(timezone.utc)
    approved = {b["_id"] async for b in db.wc_factory_batches.find({"approved": True}, {"_id": 1})}
    off = set((await db.wc_settings.find_one({"_id": "factory_sources"}) or {}).get("off") or [])
    on = off_ = 0
    for a in data.get("attach", []):
        card = await db.rf_cards.find_one({"id": a["card"], "exam": "NEET"}, {"_id": 0})
        if not card:
            continue
        mine = (card.get("diagram") or {}).get("context") and (card.get("diagram") or {}).get("batch") == a["batch"]
        want = a["batch"] in approved and a.get("source", "wikimedia-commons") not in off
        if want and (not card.get("diagram") or (mine and card["diagram"] != a["diagram"])):
            new = a["diagram"]
        elif not want and mine:
            new = None
        else:
            continue
        n = await db.wc_card_versions.count_documents({"card": a["card"]})
        await db.wc_card_versions.insert_one({"card": a["card"], "version": n + 1, "was": card, "by": "factory", "at": now,
                                              "why": "card factory: picture shown" if new else "card factory: picture taken off (batch held or source off)"})
        await db.rf_cards.update_one({"id": a["card"]}, {"$set": {"diagram": new}})
        on, off_ = on + bool(new), off_ + (not new)
    if data.get("attach"):  # a picture a later check took off the release: the card goes back to how it was (versions keep it);
        # a release without its attach list never strips every picture
        kept = [a["card"] for a in data.get("attach", [])]
        async for card in db.rf_cards.find({"exam": "NEET", "diagram.context": True, "id": {"$nin": kept}}, {"_id": 0}):
            n = await db.wc_card_versions.count_documents({"card": card["id"]})
            await db.wc_card_versions.insert_one({"card": card["id"], "version": n + 1, "was": card, "by": "factory", "at": now,
                                                  "why": "card factory: picture taken off (no longer in the release after a later check)"})
            await db.rf_cards.update_one({"id": card["id"]}, {"$set": {"diagram": None}})
            off_ += 1
    return {"shown": on, "taken_off": off_}


async def waiting(db) -> frozenset:
    """Cards not dealt now because of the factory: sourced cards of a batch not approved yet or of a source switched off,
    and the older twins of the sourced cards that are dealt."""
    approved = {b["_id"] async for b in db.wc_factory_batches.find({"approved": True}, {"_id": 1})}
    off = set((await db.wc_settings.find_one({"_id": "factory_sources"}) or {}).get("off") or [])
    out, live = set(), []
    async for c in db.rf_cards.find({"batch": {"$exists": True}}, {"_id": 0, "id": 1, "batch": 1, "source.id": 1, "factory_out": 1}):
        if c["batch"] in approved and (c.get("source") or {}).get("id") not in off and not c.get("factory_out"):
            live.append(c["id"])
        else:
            out.add(c["id"])
    if live:
        async for c in db.rf_cards.find({"twin_of": {"$in": live}}, {"_id": 0, "id": 1}):
            out.add(c["id"])
    return frozenset(out)


class BatchIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=40)
    approved: bool
    why: str = Field(default="", max_length=300)


class SourceIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    id: str = Field(min_length=1, max_length=40)
    on: bool


def make_router(db):
    router = APIRouter()
    blobs: dict = {}  # storage path -> the picture's bytes (a few hundred small pictures at most)
    storage = {"key": None}

    async def owner(request: Request, write: bool = False) -> str:
        from owner_panel import owner_session
        return (await owner_session(db, request, write=write)).get("who", "")

    async def fetch(path: str) -> bytes:
        key = os.environ.get("EMERGENT_LLM_KEY")
        if not key:
            raise HTTPException(503, "The picture is not available right now.")
        try:
            async with httpx.AsyncClient(timeout=20) as c:
                for attempt in (0, 1):
                    if storage["key"] is None:
                        r = await c.post(f"{STORAGE_URL}/init", json={"emergent_key": key})
                        r.raise_for_status()
                        storage["key"] = r.json()["storage_key"]
                    r = await c.get(f"{STORAGE_URL}/objects/{path}", headers={"X-Storage-Key": storage["key"]})
                    if r.status_code in (401, 403) and attempt == 0:
                        storage["key"] = None
                        continue
                    r.raise_for_status()
                    return r.content
        except (httpx.HTTPError, KeyError, ValueError):
            pass
        raise HTTPException(503, "The picture is not available right now.")

    @router.get("/rf/pictures/{pid}")
    async def picture(pid: str, request: Request, v: str = ""):
        """A card's picture. Asked for with its version (?v=, in the card) it is kept for a year."""
        rec = await db.wc_pictures.find_one({"_id": pid[:120]})
        if not rec:
            raise HTTPException(404, "No such picture.")
        tag = f'"{rec["sha"]}"'
        headers = {"Cache-Control": "public, max-age=31536000, immutable" if v == rec["sha"] else "public, max-age=300",
                   "ETag": tag, "X-Content-Type-Options": "nosniff"}
        asked = [t.strip().removeprefix("W/") for t in request.headers.get("if-none-match", "").split(",")]
        if tag in asked or "*" in asked:
            return Response(status_code=304, headers=headers)
        data = blobs.get(rec["path"])
        if data is None:
            data = blobs[rec["path"]] = await fetch(rec["path"])
        return Response(data, media_type=rec.get("type") or "image/webp", headers=headers)

    async def summary() -> dict:
        import wc_neet
        hidden = await wc_neet.held(db, fresh=True)
        off = set((await db.wc_settings.find_one({"_id": "factory_sources"}) or {}).get("off") or [])
        names = {s["id"]: s["name"] for s in released().get("sources", [])}
        batches = []
        async for b in db.wc_factory_batches.find({}).sort("_id", 1):
            q = {"batch": b["_id"]}
            batches.append({"id": b["_id"], "title": b.get("title") or b["_id"], "made": b.get("made"), "approved": bool(b.get("approved")),
                            "cards": await db.rf_cards.count_documents(q), "sample": await db.rf_cards.count_documents({**q, "sample": True}),
                            "pictures": await db.rf_cards.count_documents({**q, "diagram.kind": "picture"}),
                            "dealt": len({c["id"] async for c in db.rf_cards.find(q, {"_id": 0, "id": 1})} - hidden)})
        sources = []
        for sid in sorted(set(names) | set(await db.rf_cards.distinct("source.id", {"batch": {"$exists": True}}))):
            sources.append({"id": sid, "name": names.get(sid, sid), "on": sid not in off, "cards": await db.rf_cards.count_documents({"source.id": sid, "batch": {"$exists": True}})})
        return {"batches": batches, "sources": sources}

    @router.get("/owner/witcircle/factory")
    async def owner_factory(request: Request, batch: str = "", sample: bool = True):
        """The batches (approved or held), the sources (on or off) and, with ?batch=, that batch's sample cards."""
        await owner(request)
        body = await summary()
        if batch:
            q = {"batch": batch[:40], **({"sample": True} if sample else {})}
            cards = await db.rf_cards.find(q, SHOWN).sort([("chapter", 1), ("id", 1)]).to_list(300)
            body["cards"] = cards
        return JSONResponse(body, headers=NO_STORE)

    @router.post("/owner/witcircle/factory/batch")
    async def owner_batch(body: BatchIn, request: Request):
        """Approve a batch (its cards are dealt, before the older cards of their chapters) or hold it again."""
        who = await owner(request, write=True)
        if not await db.wc_factory_batches.find_one({"_id": body.id}):
            raise HTTPException(404, "No such batch.")
        now = datetime.now(timezone.utc)
        await db.wc_factory_batches.update_one({"_id": body.id}, {"$set": {"approved": body.approved, "by": who, "changed_at": now}})
        await db.wc_card_log.insert_one({"card": f"batch {body.id}", "did": "approved" if body.approved else "held again",
                                         "why": body.why or ("pilot report approved" if body.approved else "held in the control room"), "by": who, "at": now})
        import wc_neet
        wc_neet.forget_held()
        await apply_attach(db)  # pictures on existing cards follow the batch / source switch at once
        return JSONResponse(await summary(), headers=NO_STORE)

    @router.post("/owner/witcircle/factory/source")
    async def owner_source(body: SourceIn, request: Request):
        """Switch one source's cards off (or on again) everywhere at once."""
        who = await owner(request, write=True)
        now = datetime.now(timezone.utc)
        await db.wc_settings.update_one({"_id": "factory_sources"}, {("$pull" if body.on else "$addToSet"): {"off": body.id},
                                                                     "$set": {"updated_at": now, "by": who}}, upsert=True)
        await db.wc_card_log.insert_one({"card": f"source {body.id}", "did": "switched on" if body.on else "switched off", "why": "", "by": who, "at": now})
        import wc_neet
        wc_neet.forget_held()
        await apply_attach(db)  # pictures on existing cards follow the batch / source switch at once
        return JSONResponse(await summary(), headers=NO_STORE)

    return router
