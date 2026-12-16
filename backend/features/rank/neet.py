"""Phase 50 (REQ-1172..1175): NEET in Rank, from the versioned MCC 2025 dataset (data/colleges/neet/mcc_2025.json).

    GET  /api/rank/neet/meta                         rounds, every MCC institute (id, name, state), quotas, categories
    GET  /api/rank/neet/cutoff?id=&course=MBBS       one institute: quota -> category rows -> closing rank per round
    POST /api/rank/neet/world {rank, category, pwd}  institutes whose closing rank is at or beyond the rank, by quota

Read-only; every number is a dataset row (its round, year and source PDF kept). The college pages read the same rows
(rows_for_college), so a number on a college tab and in Rank is the same row (REQ-1175)."""
import json
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

DATA = Path(__file__).resolve().parents[2] / "data" / "colleges" / "neet" / "mcc_2025.json"
COPY = Path(__file__).resolve().parents[2] / "data" / "colleges" / "templates" / "medical_copy.json"
CATEGORIES = ["Open", "EWS", "OBC", "SC", "ST"]
QUOTA_ORDER = ["All India", "Open Seat Quota", "Delhi University Quota", "IP University Quota", "Deemed/Paid Seats Quota",
               "Internal -Puducherry UT Domicile", "Employees State Insurance Scheme(ESI)", "Aligarh Muslim University (AMU) Quota",
               "Non-Resident Indian", "Foreign Country Quota"]

router = APIRouter(prefix="/rank/neet", tags=["rank"])


@lru_cache(maxsize=1)
def data() -> dict:
    d = json.loads(DATA.read_text())
    d["by_id"] = {i["id"]: i for i in d["institutes"]}
    d["round_keys"] = [r["key"] for r in d["rounds"]]
    return d


@lru_cache(maxsize=1)
def copy() -> dict:
    return json.loads(COPY.read_text())


def quota_rank(q: str) -> int:
    return QUOTA_ORDER.index(q) if q in QUOTA_ORDER else len(QUOTA_ORDER)


def cat_rank(c: str) -> tuple:
    base, pwd = (c[:-4], 1) if c.endswith("-PwD") else (c, 0)
    return (pwd, CATEGORIES.index(base) if base in CATEGORIES else 9, c)


def table(iid: str, course: str = "MBBS") -> list:
    """quota -> [{category, cells: {round: {close, seats, page}}}] for one institute."""
    d = data()
    by: dict = {}
    for i, crs, q, cat, rnd, close, seats, page in d["rows"]:
        if i == iid and crs == course:
            by.setdefault(q, {}).setdefault(cat, {})[rnd] = {"close": close, "seats": seats, "page": page}
    return [{"quota": q, "rows": [{"category": c, "cells": cells} for c, cells in sorted(cats.items(), key=lambda x: cat_rank(x[0]))]}
            for q, cats in sorted(by.items(), key=lambda x: quota_rank(x[0]))]


def state_quota(inst: dict, college_type: str | None = None) -> dict | None:
    """State quota (85 %) is not MCC data: the line and the state's official counselling site when known (template file)."""
    c = copy()["state_quota"]
    if college_type and college_type not in c["types_with_state_quota"]:
        return None
    st = inst.get("state")
    return {"text": c["text"], "state": st, "url": c["links"].get(st) if st else None}


def round_info() -> list:
    return [{"key": r["key"], "label": r["label"], "source": r["source"]} for r in data()["rounds"]]


def institute_of(college_id: str) -> dict | None:
    iid = data()["colleges"].get(college_id)
    return data()["by_id"].get(iid) if iid else None


def rows_for_college(college_id: str, course: str = "MBBS") -> dict | None:
    inst = institute_of(college_id)
    if not inst:
        return None
    return {"institute": {k: inst[k] for k in ("id", "name", "state")}, "course": course, "year": data()["year"], "rounds": round_info(), "quotas": table(inst["id"], course)}


@router.get("/meta")
async def neet_meta():
    d = data()
    courses: dict = {}
    for i, crs, *_ in d["rows"]:
        courses.setdefault(i, set()).add(crs)
    return {"year": d["year"], "version": d["version"], "rounds": round_info(), "categories": CATEGORIES, "quotas": QUOTA_ORDER,
            "institutes": [{"id": i["id"], "name": i["name"], "state": i["state"], "courses": sorted(courses.get(i["id"], []))} for i in d["institutes"]],
            "notes": copy()["rank"]["notes"]}


@router.get("/cutoff")
async def neet_cutoff(id: str = Query(..., min_length=3, max_length=20), course: str = Query("MBBS", pattern="^(MBBS|BDS)$")):
    inst = data()["by_id"].get(id)
    if not inst:
        raise HTTPException(404, "Ye institute MCC 2025 list mein nahi mila.")
    return {"institute": {k: inst[k] for k in ("id", "name", "full", "state")}, "course": course, "year": data()["year"], "rounds": round_info(),
            "quotas": table(id, course), "state_quota": state_quota(inst), "notes": copy()["rank"]["notes"]}


class WorldIn(BaseModel):
    rank: int = Field(..., ge=1, le=2500000)
    category: str = Field("Open", pattern="^(Open|EWS|OBC|SC|ST)$")
    pwd: bool = False
    course: str = Field("MBBS", pattern="^(MBBS|BDS)$")


@router.post("/world")
async def neet_world(b: WorldIn):
    """Seats the student could have got: the student's own category and Open (PwD: the PwD rows of both), where a round's
    closing rank is at or beyond the rank. Per quota, nearest closing first, 40 each."""
    d = data()
    cats = {b.category, "Open"}
    cats = {f"{c}-PwD" for c in cats} | cats if b.pwd else cats
    best: dict = {}
    for i, crs, q, cat, rnd, close, seats, page in d["rows"]:
        if crs != b.course or cat not in cats:
            continue
        k = (q, i, cat)
        best.setdefault(k, {})[rnd] = close
    groups: dict = {}
    for (q, i, cat), cells in best.items():
        reach = max(cells.values())
        if reach < b.rank:
            continue
        first = next(r for r in d["round_keys"] if r in cells and cells[r] >= b.rank)
        inst = d["by_id"][i]
        groups.setdefault(q, []).append({"id": i, "name": inst["name"], "state": inst["state"], "category": cat, "cells": cells, "first_in": first,
                                         "close": cells[first]})
    out = []
    for q, items in sorted(groups.items(), key=lambda x: quota_rank(x[0])):
        items.sort(key=lambda x: (x["close"], x["name"]))
        out.append({"quota": q, "total": len(items), "items": items[:40]})
    return {"rank": b.rank, "category": b.category, "pwd": b.pwd, "course": b.course, "year": d["year"], "rounds": round_info(), "groups": out,
            "state_quota": copy()["state_quota"]["text"], "notes": copy()["rank"]["notes"]}
