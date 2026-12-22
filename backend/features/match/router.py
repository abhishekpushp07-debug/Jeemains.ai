"""Phase 90 (REQ-9024): Match API v1 - read-only pilot sets. One include in server.py; reads only match_sets."""
from features.match.ceiling import content_ceiling
from fastapi.responses import JSONResponse
from fastapi import APIRouter, HTTPException, Query

from core.db import get_db

router = APIRouter(prefix="/match/v1")  # tags per route: pilot = "match", v1 = "match-v1"
PILOT_CHAPTERS = ("jee-phy-11-laws-of-motion", "jee-chem-11-chemical-bonding-and-molecular-structure")


def learned_line(x: dict) -> str:
    """The one line a completed set teaches: the set's own learned_line, else its anchor's why, else (Q<->A) "question → answer"."""
    if x.get("learned_line"):
        return x["learned_line"]
    if (x.get("anchor") or {}).get("why"):
        return x["anchor"]["why"]
    ans = (x.get("fact_pool") or [{}])[0].get("text", "")
    return f"{x['anchor']['text']} → {ans}".strip(" →")


@router.get("/pilot/sets", tags=["match"], summary="Match pilot sets for one pilot chapter (read-only, schema v0)")
async def pilot_sets(chapter: str | None = Query(None, description="a pilot chapter id (required)")):
    if not chapter:  # iteration_116 note: a clear 400 instead of FastAPI's generic 422
        return JSONResponse({"error": {"code": "chapter_required", "message": "pass ?chapter=<pilot chapter id>"}}, status_code=400)
    if chapter not in PILOT_CHAPTERS:
        raise HTTPException(404, "not a Match pilot chapter")
    sets = await get_db()["match_sets"].find({"chapter_id": chapter, "status": "pilot"}, {"_id": 0}).sort("set_id", 1).to_list(500)
    for x in sets:  # root 20 Dec #5: an explicit learned line (additive; anchor.why stays)
        x["learned_line"] = learned_line(x)
    ceiling = content_ceiling(sets) if sets else None  # root 21 Dec 6a: additive - levels above it deal the top valid window
    return {"chapter": chapter, "schema": "match-set-v0", "count": len(sets), "content_ceiling": ceiling, "sets": sets}


# Phase 91: API v1 (catalog / sets / packs / schema / rules / sessions) rides the same single server.py include.
from features.match import api_v1  # noqa: E402

router.include_router(api_v1.router)
from features.match import portal  # noqa: E402  phase 95: history, events, open card (the portal flag is read by the catalog)

router.include_router(portal.router)
from features.match.duels import api as duels_api  # noqa: E402  phase 96a: live duels (/api/match/v1/duels/*)

router.include_router(duels_api.router)
from features.match.duels import rooms as rooms_api  # noqa: E402  phase 97b: rooms + Gang War (/api/match/v1/rooms/*, /gangwars/*)

router.include_router(rooms_api.rooms_router)
router.include_router(rooms_api.gw_router)
from features.match import boards as boards_api  # noqa: E402  phase 97c: Friends League + All India
from features.match.duels import cups as cups_api  # noqa: E402  phase 97c: Match cups + Cup Night

router.include_router(cups_api.router)
router.include_router(boards_api.router)
from features.match import learning as learning_api  # noqa: E402  phase 98a: outcomes, revision queue, tile reports

router.include_router(learning_api.router)
from features.match import stats as stats_api  # noqa: E402  phase 99a: level band stats (aggregates only)
router.include_router(stats_api.router)
