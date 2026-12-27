"""Phase 111/112 (REQ-11101..11109, 11201..11209): NEET state quota (85 %) from official 2025 counselling files only.

Data: data/rank/neet_state/index.json (the 9 states: body, official link, release flag + reason) and one compact
<code>.json.gz per state that has passed its validation and 20/20 spot-check. A state that is OFF, or a round / category that
isn't in the official file, answers "not_published" with the official link - never an estimate (REQ-11106).
Rank wording is copied from the source ("AIR" or "State merit rank") and never converted (REQ-11205).
"""
import gzip
import json
from functools import lru_cache
from pathlib import Path

from fastapi import APIRouter, Query

DIR = Path(__file__).resolve().parents[2] / "data" / "rank" / "neet_state"
router = APIRouter(prefix="/rank/neet/state", tags=["rank"])


@lru_cache(maxsize=1)
def index() -> dict:
    return json.loads((DIR / "index.json").read_text())


@lru_cache(maxsize=16)
def state_data(code: str) -> dict | None:
    p = DIR / f"{code}.json.gz"
    return json.loads(gzip.open(p, "rt", encoding="utf-8").read()) if p.exists() else None


def _state(code: str) -> dict | None:
    return next((s for s in index()["states"] if s["code"] == code), None)


def _not_published(s: dict | None, why: str) -> dict:
    return {"status": "not_published", "state": s and s["code"], "name": s and s["name"], "body": s and s["body"],
            "link": s["link"] if s else index()["other_link"], "note": why}


@router.get("/meta")
async def meta():
    """The picker: 9 states + Other, each with its body, official link and whether its data is ON."""
    ix = index()
    return {"year": ix["year"], "label": ix["label"], "other_link": ix["other_link"],
            "states": [{k: s[k] for k in ("code", "name", "body", "link", "on")} | ({"reason": s["reason"]} if not s["on"] else {}) for s in ix["states"]]}


@router.get("")
async def state_quota(state: str = Query(...), course: str = "MBBS", quota: str | None = None, category: str | None = None, round: str | None = None):
    s = _state(state)
    if not s:
        return _not_published(None, "Is state ka State quota data hum nahi dikhate. Official counselling site dekho.")
    d = state_data(state) if s["on"] else None
    if not d:
        return _not_published(s, s.get("reason") or "Official 2025 data abhi verified nahi hai.")
    rounds = [r["key"] for r in d["rounds"]]
    if round and round not in rounds:
        return _not_published(s, f"{round} ka data official file me published nahi hai.")
    rows = [r for r in d["rows"] if r[1] == course and (not quota or r[2] == quota) and (not category or r[3] == category) and (not round or r[4] == round)]
    if category and not rows:
        return _not_published(s, f"'{category}' ke liye official file me koi allotment nahi hai.")
    used = {r[0] for r in rows}
    return {"status": "ok", "state": s["code"], "name": s["name"], "body": s["body"], "year": d["year"], "label": f"State quota 85 % · {s['body']} · {d['year']}",
            "rank_label": d["rank_label"], "rule": d["rule"], "rounds": d["rounds"], "source": d["source"], "domicile": d["domicile"],
            "quotas": d["quotas"], "categories": d["categories"], "cols": ["college", "course", "quota", "category", "round", "close", "open", "allotted"],
            "rows": rows, "colleges": {k: v for k, v in d["colleges"].items() if k in used}}


@router.get("/college/{college_id}")
async def for_college(college_id: str):
    """REQ-11204/11207: every ON state's rows for one of our medical colleges (college page + Compare)."""
    out = []
    for s in index()["states"]:
        d = state_data(s["code"]) if s["on"] else None
        if not d:
            continue
        keys = {k for k, v in d["colleges"].items() if v.get("id") == college_id}
        rows = [r for r in d["rows"] if r[0] in keys]
        if rows:
            out.append({"state": s["code"], "name": s["name"], "label": f"State quota 85 % · {s['body']} · {d['year']}", "rank_label": d["rank_label"],
                        "official_name": d["colleges"][next(iter(keys))]["official"], "rows": rows, "rounds": d["rounds"], "source": d["source"]})
    return {"college_id": college_id, "states": out}
