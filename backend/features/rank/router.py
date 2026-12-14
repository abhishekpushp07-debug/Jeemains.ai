"""Rank routes. Phase 22: JEE Main Rank World (/api/rank/meta, /estimate, /percentile). Phase 28: COLLEGE WORLD, CUT OFF,
saved colleges and their PDFs (/api/rank/predict, /college, /cutoff, /colleges, /pdf/...). Phase 29: TARGET MARKS, COMPARE
(/api/rank/target/jee, /compare, /compare/colleges) and Dream colleges (/api/rank/dream). Meri details on the Wit Cards
account (/api/profile/rank-details). Details follow "newest save wins" by the phone's save time; a removal is a save of
nothing (so an older copy can never bring removed details back). A guest's details move into the account once on sign-up."""
import time
from typing import Literal, Optional

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field, field_validator

from core.db import get_db
from features.accounts.merge import register
from features.rank import bitsat as rb
from features.rank import comedk as ck
from features.rank import dream
from features.rank import jee_cutoff as jc
from features.rank import jee_main as jm
from features.rank import jee_pdf as jp
from features.rank import jee_seats as js
from features.rank import x_seats
from features.rapid.router import player

router = APIRouter(tags=["rank"])


@router.get("/rank/meta")
def meta():
    """Phase 22's meta, plus what COLLEGE WORLD needs (Phase 28): branch groups, last year's round label, data notes."""
    extra = js.meta_extra()
    # Phase 30: the reference meta's BITSAT source and COMEDK block (Rank World / COLLEGE WORLD's COMEDK).
    return {**jm.meta(), **extra, "sources": [*extra["sources"], {"label": "BITS admissions: BITSAT cut-offs", "url": rb.SOURCE}], "comedk": ck.meta()}


# Phase 28: COLLEGE WORLD (list + college sheet), CUT OFF, the college list for pickers, saved colleges and the PDFs.
router.post("/rank/predict")(js.predict)
router.post("/rank/college")(js.college)
router.get("/rank/cutoff/options")(jc.options)
router.post("/rank/cutoff")(jc.cutoff)
router.get("/rank/colleges")(jc.colleges)
router.post("/rank/pdf/jee")(jp.jee)
router.post("/rank/pdf/cutoff")(jp.cutoff)
router.post("/rank/pdf/saved")(jp.saved)
# Phase 29: TARGET MARKS, COLLEGE COMPARE (saved branches, college vs college) and Dream colleges on the account.
router.post("/rank/target/jee")(jc.target_jee)
router.post("/rank/compare")(jc.compare)
router.post("/rank/compare/colleges")(jc.compare_colleges)
router.post("/rank/pdf/target/jee")(jp.target_jee)
router.include_router(dream.router)
# Phase 30: the other exams, the reference routes exactly (BITSAT, COMEDK, JEE Advanced and WBJEE under /rank/x/{adv|wb}/...).
router.post("/rank/bitsat")(rb.predict)
router.post("/rank/comedk")(ck.predict)
router.post("/rank/comedk/college")(ck.college)
router.post("/rank/target/comedk")(jc.target_comedk)
router.get("/rank/target/bitsat")(jc.target_bitsat)
router.post("/rank/pdf/comedk")(jp.comedk)
router.post("/rank/pdf/bitsat")(jp.bitsat)
router.post("/rank/pdf/target/comedk")(jp.target_comedk)
router.post("/rank/pdf/target/bitsat")(jp.target_bitsat)
_x = APIRouter(prefix="/rank")
x_seats.register(_x)
router.include_router(_x)
router.post("/rank/estimate")(jm.estimate)
router.post("/rank/percentile")(jm.percentile)


@router.get("/rank/chart")
def chart(category: Literal["GEN", "EWS", "OBC-NCL", "SC", "ST"] = "GEN", pwd: bool = False):
    """The 50 chart lines with "~ RANK" for the chosen category (and PwD)."""
    return {"category": category, "pwd": pwd, "items": jm.chart(category, pwd)}


class JeeDetails(BaseModel):
    """Meri details, JEE Main part: what the student typed (text, like the form), checked with the form's own limits."""
    marks: str = Field(default="", max_length=4)
    pct: str = Field(default="", max_length=10)
    rank: str = Field(default="", max_length=7)
    level: Literal["tough", "normal", "easy"] = "normal"
    category: Literal["GEN", "EWS", "OBC-NCL", "SC", "ST"] = "GEN"
    female: bool = False
    pwd: bool = False
    state: Optional[str] = None

    @field_validator("marks")
    @classmethod
    def ok_marks(cls, v):
        return _num(v, -75, 300, True, "JEE Main marks −75 se 300 ke beech poore ank mein daalo.")

    @field_validator("pct")
    @classmethod
    def ok_pct(cls, v):
        return _num(v, 0, 100, False, "Percentile 0 se 100 ke beech daalo.")

    @field_validator("rank")
    @classmethod
    def ok_rank(cls, v):
        return _num(v, 1, 2_000_000, True, "JEE Main rank 1 se 20,00,000 ke beech poore ank mein daalo.")

    @field_validator("state")
    @classmethod
    def ok_state(cls, v):
        if v and v not in jm.STATES:
            raise ValueError("Home state list mein se chuno.")
        return v or None


def _num(v: str, lo: float, hi: float, whole: bool, bad: str) -> str:
    v = v.strip()
    if not v:
        return ""
    try:
        n = float(v)
    except ValueError:
        raise ValueError(bad)
    if (whole and not n.is_integer()) or not lo <= n <= hi:
        raise ValueError(bad)
    return v


class ComedkDetails(BaseModel):
    """Phase 30: Meri details, COMEDK part (the reference profile's fields, optional): marks and/or rank, as typed."""
    marks: str = Field(default="", max_length=3)
    rank: str = Field(default="", max_length=6)

    @field_validator("marks")
    @classmethod
    def ok_marks(cls, v):
        return _num(v, 0, 180, True, "COMEDK marks 0 se 180 ke beech poore ank mein daalo.")

    @field_validator("rank")
    @classmethod
    def ok_rank(cls, v):
        return _num(v, 1, 200_000, True, "COMEDK rank 1 se 2,00,000 ke beech poore ank mein daalo.")


class BitsatDetails(BaseModel):
    """Phase 30: Meri details, BITSAT part (the reference profile's field, optional): the score, as typed."""
    score: str = Field(default="", max_length=4)

    @field_validator("score")
    @classmethod
    def ok_score(cls, v):
        return _num(v, -130, 390, True, "BITSAT score −130 se 390 ke beech poore ank mein daalo.")


class DetailsIn(BaseModel):
    jee: Optional[JeeDetails] = None  # None = "Meri details hatao"
    at: float = Field(gt=0)  # when the phone saved it (ms); the newest save wins
    # Phase 30, optional: a phone that does not send them (older app) leaves the saved ones as they are
    comedk: Optional[ComedkDetails] = None
    bitsat: Optional[BitsatDetails] = None


EXTRA = ("comedk", "bitsat")


def view(doc: Optional[dict]) -> dict:
    """The JEE Main answer is exactly as before; COMEDK / BITSAT appear only once saved (old details load as they were)."""
    if not doc:
        return {"jee": None, "at": 0}
    return {"jee": doc.get("jee"), "at": doc.get("at", 0), **{k: doc[k] for k in EXTRA if doc.get(k)}}


@router.get("/profile/rank-details")
async def get_details(authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    return view(await get_db()["rank_details"].find_one({"_id": uid}))


@router.put("/profile/rank-details")
async def put_details(body: DetailsIn, authorization: Optional[str] = Header(None), x_guest_id: Optional[str] = Header(None)):
    uid = await player(authorization, x_guest_id)
    if body.at > (time.time() + 86400) * 1000:
        raise HTTPException(422, "Phone ki ghadi theek karo.")
    doc = {"jee": body.jee.model_dump() if body.jee else None, "at": body.at, "ts": time.time()}
    sent = body.model_fields_set
    for k in EXTRA:
        part = getattr(body, k)
        if k in sent:  # sent: saved as sent (null / all empty = removed)
            doc[k] = part.model_dump() if part and any(part.model_dump().values()) else None
        elif body.jee is None and not (sent & set(EXTRA)):  # an older phone's "Meri details hatao" removes them too
            doc[k] = None
    db = get_db()
    # Only a newer save replaces the stored one (two phones racing: the later save wins, whichever request lands last).
    res = await db["rank_details"].update_one({"_id": uid, "at": {"$lt": body.at}}, {"$set": doc})
    if not res.matched_count:
        try:
            await db["rank_details"].insert_one({"_id": uid, **doc})
        except Exception:  # already there and newer: keep it
            pass
    return view(await db["rank_details"].find_one({"_id": uid}))


async def merge_rank_details(db, account: dict, guest_id: str, payload: dict) -> dict:
    """Once, on sign-up / first sign-in from a guest phone: the guest's details become the account's if it has none newer."""
    g = await db["rank_details"].find_one({"_id": f"g:{guest_id}"})
    if not g or not (g.get("jee") or any(g.get(k) for k in EXTRA)):
        return {"rank_details": "none"}
    uid = f"a:{account['_id']}"
    moved = {"jee": g.get("jee"), **{k: g.get(k) for k in EXTRA}}  # Phase 30: the COMEDK / BITSAT parts move with it
    res = await db["rank_details"].update_one({"_id": uid, "at": {"$lt": g["at"]}}, {"$set": {**moved, "at": g["at"], "ts": time.time()}})
    if res.matched_count:
        return {"rank_details": "moved"}
    if await db["rank_details"].find_one({"_id": uid}):
        return {"rank_details": "kept"}
    await db["rank_details"].insert_one({"_id": uid, **moved, "at": g["at"], "ts": time.time()})
    return {"rank_details": "moved"}


register("rank_details", merge_rank_details)
