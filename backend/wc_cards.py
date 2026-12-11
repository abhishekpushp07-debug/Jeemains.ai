"""Witcircle v6 Part 2: NEET cards a student can trust (plan/witcircle/neet_pockets.md, Part 2).

- Held cards are in no NEET deck, daily, offline bank or public list (wc_neet.held). The held set is made of the
  reviewed list (wc_neet_held.json), the findings of the automatic and one-time AI checks (wc_card_findings.json,
  made in development by tools/wc_card_audit.py; kept with every reason) and the holds kept here (wc_card_holds:
  enough student reports, or the owner). The owner releases a card or keeps it held; a release is kept with its
  history, so a released card stays out of every hold list until it is held again.
- The owner can correct a NEET card's answer key or explanation; the card as it was is first copied to
  wc_card_versions (JEE cards are corrected in their card files, which the server syncs).
- "Report this card" (NEET and JEE): one report per student per card (wc_card_reports; a second report replaces the
  words, it is not counted twice). A NEET card that REPORT_HOLD different students report after its last release is
  held until the owner checks it. JEE reports are collected for review only (JEE cards untouched).
- The control room's review list, chapter health and spot-check sample (owner sign-in, writes with the panel's mark).
- The one-time repair of the held cards (apply_fixes, at every start): corrections checked by two models, written into
  any database the server uses, each card once, its old text kept.
Every change is written to wc_card_log. No record is deleted and no expiry (TTL) index is made."""
import hashlib
import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal, Optional

from fastapi import APIRouter, Header, HTTPException, Query, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError

import re

import rf_guest
import wc_neet
from metadata_cache import metadata_cache

NO_STORE = {"Cache-Control": "no-store"}
REPORT_HOLD = 3
REASONS = {"wrong_answer": "The answer looks wrong", "wrong_explanation": "The explanation looks wrong",
           "unclear": "The question is unclear", "typo": "A typing or formula mistake"}
SHOWN = {"_id": 0, "id": 1, "exam": 1, "subject": 1, "chapter": 1, "prompt": 1, "options": 1, "answer": 1, "explain": 1, "formula": 1}


class ReportIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    card_id: str = Field(min_length=8, max_length=80)
    reason: Literal["wrong_answer", "wrong_explanation", "unclear", "typo"]
    note: str = Field("", max_length=300)


class WhyIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    why: str = Field("", max_length=300)


class FixIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    answer: Optional[int] = Field(None, ge=0, le=3)
    explain: Optional[str] = Field(None, min_length=3, max_length=1200)
    why: str = Field(min_length=3, max_length=300)


def _now():
    return datetime.now(timezone.utc)


def _iso(v):
    return v.isoformat() if isinstance(v, datetime) else v


async def set_held(db, cid: str, held: bool, why: str, by: str, refresh: bool = True):
    now = _now()
    await db.wc_card_holds.update_one({"_id": cid}, {"$set": {"held": held, "at": now, "by": by},
                                                     "$push": {"history": {"held": held, "why": why, "by": by, "at": now}}}, upsert=True)
    await db.wc_card_log.insert_one({"card": cid, "did": "held" if held else "released", "why": why, "by": by, "at": now})
    if refresh:
        wc_neet.forget_held()
        await metadata_cache.invalidate_prefix(f"{db.name}:")
        import rf_bank  # this copy's offline bank is made again on the next ask (the others see the hold within a minute)
        rf_bank._built.pop("NEET", None)


def fingerprint(c: dict) -> str:
    """A card's text (the same as tools/wc_card_ai_check.py and tools/wc_card_fix.py)."""
    return hashlib.sha256(json.dumps([c.get("prompt"), c.get("options"), c.get("answer"), c.get("explain")], ensure_ascii=False).encode()).hexdigest()[:20]


FIXES = Path(__file__).resolve().parent / "wc_card_fixes.json"
FIXES_NCERT = Path(__file__).resolve().parent / "wc_card_fixes_ncert.json"  # the third check against NCERT's text (tools/wc_card_ncert.py)
FIXES_ART = Path(__file__).resolve().parent / "wc_card_fixes_art.json"  # figure cards checked on their new pictures (tools/wc_bio_check.py)


async def apply_fixes(db, path: Path = FIXES) -> int:
    """The one-time repair of the held NEET cards (tools/wc_card_fix.py -> wc_card_fixes.json; owner, 11 Dec 2026), on
    whichever database this server uses. A card still exactly as it was checked is corrected, kept or retired (a
    duplicate: it stays in the database, out of every deck) and released from its hold; the card as it was is first kept
    in wc_card_versions. A card changed since is left as it is. Read at every start: a card done before is skipped, and
    of several servers starting at once only one does each card."""
    if not path.exists():
        return 0
    # A card is sent to the app as it is kept, so its fields stay plain JSON: a date is written as text (an older fix
    # wrote a date object; turned into text here, nothing removed).
    await db.rf_cards.update_many({"fixed_at": {"$type": "date"}}, [{"$set": {"fixed_at": {"$dateToString": {"date": "$fixed_at", "format": "%Y-%m-%dT%H:%M:%S.%LZ"}}}}])
    data = json.loads(path.read_text())
    ref, done = data["ref"], 0
    # Every card keeps each file's ref it was done by (fix_refs): an older repair wrote only fix_ref, which a later file
    # overwrote; without this, a start would do the earlier file's card again (and, say, release what a later file held).
    await db.rf_cards.update_many({"fix_ref": {"$exists": True}, "$expr": {"$not": {"$in": ["$fix_ref", {"$ifNull": ["$fix_refs", []]}]}}},
                                  [{"$set": {"fix_refs": {"$setUnion": [{"$ifNull": ["$fix_refs", []]}, ["$fix_ref"]]}}}])
    by = f"one-time repair ({data['editor']}, checked by {' + '.join(data['checkers'])})"
    for f in data["cards"]:
        try:
            done += await _apply_one(db, f, ref, by)
        except Exception:  # noqa: BLE001  (one card's trouble never stops the server; the next start tries it again)
            logging.getLogger("jeelive").exception("NEET card repair failed for %s", f.get("id"))
    if done:
        wc_neet.forget_held()
        await metadata_cache.invalidate_prefix(f"{db.name}:")
        logging.getLogger("jeelive").warning("NEET cards repaired: %s", done)
    return done


async def _apply_one(db, f: dict, ref: str, by: str) -> int:
    """Each file's ref is kept on the card (fix_refs), so a card in two files is done once by each, never again.
    "held" (a figure card whose letter is not yet clear on its new picture) holds the card without changing it."""
    card = await db.rf_cards.find_one({"id": f["id"], "exam": "NEET"}, {"_id": 0})
    if not card or card.get("fix_ref") == ref or ref in (card.get("fix_refs") or []) or fingerprint(card) != f["was"]:
        return 0
    now = _now()
    try:  # the card as it was, first
        n = await db.wc_card_versions.count_documents({"card": f["id"]})
        await db.wc_card_versions.insert_one({"_id": f"{f['id']}:{ref}", "card": f["id"], "version": n + 1, "was": card, "why": f["why"], "by": by, "at": now})
    except DuplicateKeyError:
        pass  # kept already: another server at the same moment, or a start that stopped before the card was changed
    change = {"retired": True, "retired_why": f["why"]} if f["action"] == "retired" else dict(f.get("set") or {})
    res = await db.rf_cards.update_one({"id": f["id"], "fix_ref": {"$ne": ref}, "fix_refs": {"$ne": ref}},
                                       {"$set": {**change, "fix_ref": ref, "fixed_at": now.isoformat(), "fixed_by": by}, "$addToSet": {"fix_refs": ref}})
    if not res.modified_count:
        return 0  # another server changed it first
    await db.wc_card_log.insert_one({"card": f["id"], "did": f["action"], "change": change, "why": f["why"], "by": by, "at": now})
    await set_held(db, f["id"], f["action"] == "held", f"{f['action']}: {f['why']}"[:300], by, refresh=False)
    return 1


async def _reasons(db, cid: str) -> list:
    """Why a card is (or was) held: the reviewed list, the checks, then every hold and release kept here."""
    out = [{"why": r, "by": "review list"} for r in wc_neet.FILE_REASONS.get(cid, [])]
    out += [{"why": f["why"], "by": f["check"]} for f in wc_neet.FINDINGS.get(cid, [])]
    h = await db.wc_card_holds.find_one({"_id": cid}) or {}
    out += [{"why": x.get("why", ""), "by": x.get("by", ""), "held": x.get("held"), "at": _iso(x.get("at"))} for x in h.get("history", [])]
    return out


async def _view(db, card: dict) -> dict:
    cid = card["id"]
    reports = [r async for r in db.wc_card_reports.find({"card": cid}, {"_id": 0, "reason": 1, "note": 1, "at": 1})]
    count = {k: 0 for k in REASONS}
    for r in reports:
        count[r["reason"]] = count.get(r["reason"], 0) + 1
    return {**card, "part": wc_neet.part_of(card.get("subject"), card.get("chapter")), "held": cid in await wc_neet.held(db),
            "reasons": await _reasons(db, cid), "reports": len(reports), "report_reasons": count,
            "notes": [r["note"] for r in reports if r.get("note")][:10],
            "versions": await db.wc_card_versions.count_documents({"card": cid})}


GUEST_UID = re.compile(f"^{re.escape(rf_guest.PREFIX)}")  # older guest reports carry no guest field: the pass itself says so


def make_router(db, rf_user):
    router = APIRouter()

    @router.post("/rf/cards/report")
    async def report(body: ReportIn, x_rf_user: str | None = Header(None)):
        uid = rf_user(x_rf_user)
        guest = uid.startswith(rf_guest.PREFIX)  # a guest's report is kept for review but never holds a card (3 guest passes are easy to make)
        card = await db.rf_cards.find_one({"id": body.card_id}, {"_id": 0, "id": 1, "exam": 1, "subject": 1, "chapter": 1})
        if not card:
            raise HTTPException(404, "No such card.")
        now, note = _now(), " ".join(body.note.split())
        try:
            await db.wc_card_reports.insert_one({"card": card["id"], "uid": uid, "guest": guest, "reason": body.reason, "note": note, "exam": card.get("exam"),
                                                 "subject": card.get("subject"), "chapter": card.get("chapter"), "at": now})
        except DuplicateKeyError:  # the same student again: their newer words, still one report
            await db.wc_card_reports.update_one({"card": card["id"], "uid": uid}, {"$set": {"reason": body.reason, "note": note, "updated_at": now}})
        if card.get("exam") == "NEET" and not guest:
            h = await db.wc_card_holds.find_one({"_id": card["id"]}, {"at": 1, "held": 1}) or {}
            since = h.get("at") if h.get("held") is False else None  # reports after the last release count again
            n = await db.wc_card_reports.count_documents({"card": card["id"], "uid": {"$not": GUEST_UID}, **({"$or": [{"at": {"$gt": since}}, {"updated_at": {"$gt": since}}]} if since else {})})
            if n >= REPORT_HOLD and card["id"] not in await wc_neet.held(db, fresh=True):
                await set_held(db, card["id"], True, f"reported by {n} students", "students")
        return JSONResponse({"ok": True}, headers=NO_STORE)

    async def owner(request: Request, write=False) -> str:
        from owner_panel import owner_session
        return (await owner_session(db, request, write=write)).get("who", "")

    @router.get("/owner/witcircle/cards/review")
    async def review(request: Request, what: Literal["held", "reported", "check"] = "held", chapter: str = Query("", max_length=80)):
        """held: NEET cards held now. reported: cards students reported (NEET and JEE). check: review-only findings."""
        await owner(request)
        if what == "held":
            ids = sorted(await wc_neet.held(db) - wc_neet.waiting_now())  # V8 factory cards wait in the Card factory section
        elif what == "reported":
            ids = [r["_id"] async for r in await db.wc_card_reports.aggregate([{"$group": {"_id": "$card", "n": {"$sum": 1}}}, {"$sort": {"n": -1}}, {"$limit": 200}])]
        else:
            ids = sorted(cid for cid, fs in wc_neet.FINDINGS.items() if all(f["check"] in wc_neet.REVIEW_ONLY for f in fs))
        q = {"id": {"$in": ids}, **({"chapter": chapter} if chapter else {})}
        cards = await db.rf_cards.find(q, SHOWN).to_list(200)
        order = {cid: i for i, cid in enumerate(ids)}
        cards.sort(key=lambda c: order.get(c["id"], 0))
        return JSONResponse({"what": what, "total": len(ids), "cards": [await _view(db, c) for c in cards]}, headers=NO_STORE)

    @router.post("/owner/witcircle/cards/{cid}/release")
    async def release(cid: str, body: WhyIn, request: Request):
        who = await owner(request, write=True)
        card = await db.rf_cards.find_one({"id": cid, "exam": "NEET"}, SHOWN)
        if not card:
            raise HTTPException(404, "No such NEET card.")
        await set_held(db, cid, False, body.why or "checked: the card is right", who)
        return JSONResponse(await _view(db, card), headers=NO_STORE)

    @router.post("/owner/witcircle/cards/{cid}/hold")
    async def hold(cid: str, body: WhyIn, request: Request):
        who = await owner(request, write=True)
        card = await db.rf_cards.find_one({"id": cid, "exam": "NEET"}, SHOWN)
        if not card:
            raise HTTPException(404, "No such NEET card.")
        await set_held(db, cid, True, body.why or "kept held", who)
        return JSONResponse(await _view(db, card), headers=NO_STORE)

    @router.post("/owner/witcircle/cards/{cid}/fix")
    async def fix(cid: str, body: FixIn, request: Request):
        who = await owner(request, write=True)
        if body.answer is None and body.explain is None:
            raise HTTPException(422, "Change the answer, the explanation or both.")
        card = await db.rf_cards.find_one({"id": cid}, {"_id": 0})
        if not card:
            raise HTTPException(404, "No such card.")
        if card.get("exam") != "NEET":
            raise HTTPException(409, "JEE cards are corrected in their card files.")
        if body.answer is not None and body.answer >= len(wc_neet.options_of(card)):
            raise HTTPException(422, "That option does not exist on this card.")
        now = _now()
        n = await db.wc_card_versions.count_documents({"card": cid})
        await db.wc_card_versions.insert_one({"card": cid, "version": n + 1, "was": card, "why": body.why, "by": who, "at": now})
        change = {k: v for k, v in (("answer", body.answer), ("explain", body.explain)) if v is not None}
        await db.rf_cards.update_one({"id": cid}, {"$set": {**change, "fixed_at": now.isoformat(), "fixed_by": who}})  # text: a card goes to the app as kept
        await db.wc_card_log.insert_one({"card": cid, "did": "fixed", "change": change, "why": body.why, "by": who, "at": now})
        await metadata_cache.invalidate_prefix(f"{db.name}:")
        return JSONResponse(await _view(db, await db.rf_cards.find_one({"id": cid}, SHOWN)), headers=NO_STORE)

    @router.get("/owner/witcircle/cards/health")
    async def health(request: Request):
        """Every NEET chapter: live cards, held cards, reported cards and reports."""
        await owner(request)
        held = await wc_neet.held(db) - wc_neet.waiting_now()  # V8 factory cards not approved yet are counted in Card factory
        live, gone = {}, {}
        async for c in db.rf_cards.find({"exam": "NEET", "retired": {"$ne": True}}, {"_id": 0, "id": 1, "subject": 1, "chapter": 1}):
            k = (c["subject"], c["chapter"])
            live[k] = live.get(k, 0) + 1
            if c["id"] in held:
                gone[k] = gone.get(k, 0) + 1
        rep = {}
        async for r in await db.wc_card_reports.aggregate([{"$match": {"exam": "NEET"}}, {"$group": {"_id": {"s": "$subject", "c": "$chapter", "card": "$card"}, "n": {"$sum": 1}}}]):
            k = (r["_id"]["s"], r["_id"]["c"])
            cards, n = rep.get(k, (0, 0))
            rep[k] = (cards + 1, n + r["n"])
        rows = [{"subject": s, "part": wc_neet.part_of(s, ch), "chapter": ch, "class": wc_neet.class_of(s, ch), "cards": live.get((s, ch), 0),
                 "held": gone.get((s, ch), 0), "reported_cards": rep.get((s, ch), (0, 0))[0], "reports": rep.get((s, ch), (0, 0))[1]}
                for s, chs in wc_neet.ORDER.items() for ch in chs]
        return JSONResponse({"chapters": rows, "held": len(held)}, headers=NO_STORE)

    @router.get("/owner/witcircle/cards/sample")
    async def sample(request: Request, subject: str = Query(max_length=20), chapter: str = Query(max_length=80)):
        """Five live cards of a chapter, picked at random, for a person to spot-check."""
        await owner(request)
        held = sorted(await wc_neet.held(db))
        pipe = [{"$match": {"exam": "NEET", "subject": subject, "chapter": chapter, "retired": {"$ne": True}, "id": {"$nin": held}}},
                {"$sample": {"size": 5}}, {"$project": SHOWN}]
        cards = [c async for c in await db.rf_cards.aggregate(pipe)]
        return JSONResponse({"cards": [await _view(db, c) for c in cards]}, headers=NO_STORE)

    return router


async def ensure_indexes(db):
    await db.wc_card_reports.create_index([("card", 1), ("uid", 1)], unique=True)
    await db.wc_card_reports.create_index([("exam", 1), ("chapter", 1)])
    await db.wc_card_versions.create_index([("card", 1), ("version", 1)])
    await db.wc_card_log.create_index("at")
