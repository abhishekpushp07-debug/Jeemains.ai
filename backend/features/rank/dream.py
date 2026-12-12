"""Phase 29 (REQ-733): Dream colleges (up to 5), kept with the student's Wit Cards account, so every phone and the browser
show the same list (the reference dream.py rule). A phone sends its list together with the account list it was edited
from, so a change made on one device never wipes one made on another. A guest's list lives under the guest id and moves
into the account once, on sign-up, with the other guest progress (accounts/merge.py).
Phase 30: COMEDK and BITSAT too. Their scores: Rank World COMEDK marks and COLLEGE WORLD BITSAT scores (root's rule),
kept in their own point lists so the JEE Main list behaves exactly as before.
Phase 29 follow-up (root's Dream decision): Wit Cards has no full mock tests, so once a dream is set the student's latest
saved marks (Meri details / Rank World) are the score. Each save is one point on the progress chart (`mocks`, newest
first, an estimate), and a dream is celebrated ("Dream Unlocked") once, the first time a saved score reaches its marks."""
import time
from typing import Annotated, List, Literal, Optional

from pathlib import Path

from fastapi import APIRouter, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field
from pymongo.errors import DuplicateKeyError

from core.db import get_db
from features.accounts.merge import register
from features.rapid.router import player

DreamExam = Literal["jee", "comedk", "bitsat"]
MAX_DREAMS = 5
COLL = "rank_dreams"  # _id = the player id ("a:<account>" or "g:<guest>"), so one document per student
FULL = 300  # JEE Main full marks
MAX_POINTS = 30  # progress-chart points kept
SCORE_TITLE = "Saved marks (estimate)"
# Phase 30: each exam's full marks, lowest score and point list (JEE Main keeps "mocks" and its ids, unchanged).
FULL_OF = {"jee": FULL, "comedk": 180, "bitsat": 390}
LOW_OF = {"jee": -75, "comedk": 0, "bitsat": -130}
FIELD = {"jee": "mocks", "comedk": "mocks_comedk", "bitsat": "mocks_bitsat"}
TITLE_OF = {"jee": SCORE_TITLE, "comedk": "Rank World COMEDK marks (estimate)", "bitsat": "COLLEGE WORLD BITSAT score (estimate)"}


def points_of(doc: dict) -> list:
    """Every exam's chart points in one list (each point names its exam), newest first per exam."""
    return [m for f in FIELD.values() for m in doc.get(f, [])]
CHEER_TRACK = Path(__file__).resolve().parents[2] / "data" / "rapidfire" / "art" / "sound" / "dream_cheer.m4a"


class Dream(BaseModel):
    model_config = ConfigDict(extra="ignore")
    id: str = Field(min_length=1, max_length=80)
    exam: DreamExam
    college: str = Field(max_length=160)
    branch: str = Field(max_length=200)
    need: float = Field(ge=-100, le=400)
    range: Optional[List[float]] = Field(default=None, min_length=2, max_length=2)
    note: str = Field(default="", max_length=200)
    at: float


class DreamsIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    dreams: List[Dream] = Field(max_length=MAX_DREAMS)
    # ids of the account's list the phone made its changes on ([] = the phone had not seen the account's list yet:
    # then its dreams are only added, never removed)
    base: List[str] = Field(default_factory=list, max_length=MAX_DREAMS * 3)


def merge(current: list, base: List[str], mine: list) -> list:
    """The phone's changes applied to the account's current list: dreams it removed (in `base`, not in `mine`) go,
    dreams it added (not in `base`) join while that exam has a free slot, dreams added elsewhere stay."""
    had, here = set(base), {d["id"]: d for d in mine}
    out = [here.get(d["id"], d) for d in current if d["id"] not in had or d["id"] in here]
    for d in mine:
        if d["id"] not in had and all(x["id"] != d["id"] for x in out) and sum(x["exam"] == d["exam"] for x in out) < MAX_DREAMS:
            out.append(d)
    return out


class CheeredIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ids: List[Annotated[str, Field(min_length=1, max_length=80)]] = Field(min_length=1, max_length=MAX_DREAMS * 3)


router = APIRouter(prefix="/rank/dream", tags=["rank"])


@router.get("")
async def read(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    doc = await get_db()[COLL].find_one({"_id": uid}, {"dreams": 1, "cheered": 1, **{f: 1 for f in FIELD.values()}}) or {}
    return {"dreams": doc.get("dreams", []), "mocks": points_of(doc), "cheered": doc.get("cheered", [])}


@router.put("/dreams")
async def save_dreams(data: DreamsIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """The phone's list after its changes, merged into the account's current list; returns the account's list."""
    uid = await player(authorization, x_guest_id)
    ids = [d.id for d in data.dreams]
    if len(ids) != len(set(ids)):
        raise HTTPException(400, "Ek college do baar hai.")
    mine = [d.model_dump() for d in data.dreams]
    db = get_db()
    # Two saves at the same moment (two phones): each write only lands on the revision it merged with, else again.
    for _ in range(10):
        doc = await db[COLL].find_one({"_id": uid}, {"dreams": 1, "rev": 1}) or {}
        rev = doc.get("rev")
        dreams = merge(doc.get("dreams", []), data.base, mine)
        try:
            res = await db[COLL].update_one({"_id": uid, "rev": rev}, {"$set": {"dreams": dreams, "rev": (rev or 0) + 1, "ts": time.time()}}, upsert=True)
        except DuplicateKeyError:  # the list changed meanwhile (the _id blocks a second document)
            continue
        if res.matched_count or res.upserted_id is not None:
            return {"dreams": dreams}
    raise HTTPException(503, "Abhi bahut badlav ek saath aa rahe hain. Thodi der mein phir try hoga.")


@router.post("/cheered")
async def cheered(data: CheeredIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """Dreams whose "Dream Unlocked" celebration has played, so no device plays it again."""
    uid = await player(authorization, x_guest_id)
    change = {"$addToSet": {"cheered": {"$each": list(dict.fromkeys(data.ids))}}, "$set": {"ts": time.time()}}
    try:
        await get_db()[COLL].update_one({"_id": uid}, change, upsert=True)
    except DuplicateKeyError:  # the first document was created at the same moment by another save
        await get_db()[COLL].update_one({"_id": uid}, change)
    return {"ok": True}


class ScoreIn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    marks: float = Field(ge=-130, le=390)  # the score just saved; its exam's own range is checked below
    at: float = Field(gt=0)  # when it was saved (ms), also the point's id
    exam: DreamExam = "jee"  # JEE Main: Meri details / Rank World; COMEDK: Rank World; BITSAT: COLLEGE WORLD


def point(marks: float, at: float, exam: str = "jee") -> dict:
    """One progress-chart point: a saved score, shown like a mock (out of the exam's full marks) and named an estimate."""
    m, full = round(float(marks), 1), FULL_OF[exam]
    pid = f"s{int(at)}" if exam == "jee" else f"{exam}-s{int(at)}"
    return {"id": pid, "exam": exam, "score": m, "max": full, "raw": m, "rawMax": full, "title": TITLE_OF[exam], "at": float(at)}


def crossed(dreams: list, cheered: list, marks: float, at: float) -> list:
    """Dreams this score reaches for the first time: picked before the score was saved, marks >= need, not yet
    celebrated. Hardest first (the reference cheer order)."""
    done = set(cheered)
    return sorted((d for d in dreams if d["id"] not in done and d["at"] <= at and marks >= d["need"]), key=lambda d: -d["need"])


@router.post("/score")
async def score(data: ScoreIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    """A saved score. Counts only once a dream is set. Returns the chart points and the dreams to celebrate now: each
    dream is claimed atomically, so it is celebrated once (on any device), however many saves arrive together."""
    if not LOW_OF[data.exam] <= data.marks <= FULL_OF[data.exam]:
        raise HTTPException(422, f"Score {LOW_OF[data.exam]} se {FULL_OF[data.exam]} ke beech hona chahiye.")
    uid = await player(authorization, x_guest_id)
    db = get_db()
    f = FIELD[data.exam]
    doc = await db[COLL].find_one({"_id": uid}, {"dreams": 1, "cheered": 1, **{k: 1 for k in FIELD.values()}}) or {}
    dreams = [d for d in doc.get("dreams", []) if d["exam"] == data.exam]
    if not dreams:
        return {"mocks": points_of(doc), "cheer": []}
    p = point(data.marks, data.at, data.exam)
    await db[COLL].update_one({"_id": uid}, {"$pull": {f: {"id": p["id"]}}})
    await db[COLL].update_one({"_id": uid}, {"$push": {f: {"$each": [p], "$position": 0, "$slice": MAX_POINTS}}, "$set": {"ts": time.time()}})
    won = []
    for d in crossed(dreams, doc.get("cheered", []), p["score"], p["at"]):
        res = await db[COLL].update_one({"_id": uid, "cheered": {"$ne": d["id"]}}, {"$addToSet": {"cheered": d["id"]}})
        if res.modified_count:
            won.append(d)
    got = await db[COLL].find_one({"_id": uid}, {k: 1 for k in FIELD.values()}) or {}
    return {"mocks": points_of(got), "cheer": won}


@router.get("/cheer.m4a")
async def cheer_track():
    """The "Dream Unlocked" music (the reference cheer track, our copy)."""
    return FileResponse(CHEER_TRACK, media_type="audio/mp4", headers={"Cache-Control": "public, max-age=31536000, immutable"})


async def merge_dreams(db, account: dict, guest_id: str, payload: dict) -> dict:
    """Once, on sign-up / first sign-in from a guest phone: the guest's dreams join the account's (while slots are free)."""
    g = await db[COLL].find_one({"_id": f"g:{guest_id}"})
    if not g or not (g.get("dreams") or g.get("cheered") or any(g.get(f) for f in FIELD.values())):
        return {"dreams": "none"}
    uid = f"a:{account['_id']}"
    for _ in range(10):
        doc = await db[COLL].find_one({"_id": uid}, {"dreams": 1, "rev": 1, **{f: 1 for f in FIELD.values()}}) or {}
        rev = doc.get("rev")
        dreams = merge(doc.get("dreams", []), [], g.get("dreams", []))
        lists = {}
        for f in FIELD.values():  # per exam: the account's own points win over the guest's copy
            mine = {m["id"]: m for m in doc.get(f, [])}
            lists[f] = sorted({**{m["id"]: m for m in g.get(f, [])}, **mine}.values(), key=lambda m: -m["at"])[:MAX_POINTS]
        try:
            res = await db[COLL].update_one({"_id": uid, "rev": rev}, {"$set": {"dreams": dreams, **lists, "rev": (rev or 0) + 1, "ts": time.time()},
                                                                       "$addToSet": {"cheered": {"$each": g.get("cheered", [])}}}, upsert=True)
        except DuplicateKeyError:
            continue
        if res.matched_count or res.upserted_id is not None:
            return {"dreams": len(dreams)}
    return {"dreams": "busy"}


register("dreams", merge_dreams)
