"""Phase 106 (REQ-10601…10604): the real-phone speed meter's backend.

POST /api/perf/v1/beacon   a batch of anonymous speed samples from one app session. No name, phone, email, guest id or
                           answers are accepted (unknown keys are dropped), each batch is capped, and the endpoint never
                           fails loudly: any problem is a 204 and the batch is dropped.
GET  /api/perf/v1/sessions recent sessions with the 8 Speed Score metrics (S1-S8) and the score. Preview servers only
                           (404 on production), for the dev page behind the dev routes.
Collection `perf_beacons`, TTL 30 days on `at`.
"""
import logging
import time
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Request, Response

from core.db import get_db
from features.colleges import mode

log = logging.getLogger(__name__)
router = APIRouter(prefix="/perf/v1", tags=["perf"])
COL = "perf_beacons"
TTL_DAYS = 30
MAX_BODY = 32_000
MAX_LIST = 200
_indexed = False

PLAN = {"S1": 2000, "S2": 1000, "S3": 50, "S4": 400, "S5": 59, "S6": 100, "S7": 2, "S8": 100}
MUST = {"S1": 4000, "S2": 2000, "S3": 150, "S4": 1000, "S5": 50, "S6": 250, "S7": 10, "S8": 300}


def metric_score(k: str, v) -> float | None:
    """requirement.md: 100 at Plan, 60 at Must, linear; 0 at 2x Must (S5, higher is better: 0 at 25 fps)."""
    if v is None:
        return None
    if k == "S5":
        if v >= PLAN[k]:
            return 100.0
        if v >= MUST[k]:
            return 60 + 40 * (v - MUST[k]) / (PLAN[k] - MUST[k])
        return max(0.0, 60 * (v - 25) / (MUST[k] - 25))
    if v <= PLAN[k]:
        return 100.0
    if v <= MUST[k]:
        return 100 - 40 * (v - PLAN[k]) / (MUST[k] - PLAN[k])
    return max(0.0, 60 * (2 * MUST[k] - v) / MUST[k])


def _num(x, lo=0.0, hi=600_000.0):
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return round(v, 1) if lo <= v <= hi else None


def _nums(xs, n=200):
    out = [_num(x) for x in (xs if isinstance(xs, list) else [])[:n]]
    return [v for v in out if v is not None]


def _txt(x, n=60):
    return str(x)[:n] if isinstance(x, (str, int, float)) else None


def clean(body: dict) -> dict | None:
    """only the meter's own fields, bounded; anything else is dropped"""
    if not isinstance(body, dict):
        return None
    sid = _txt(body.get("session"), 40)
    if not sid:
        return None
    dev = body.get("device") if isinstance(body.get("device"), dict) else {}
    return {
        "session": sid,
        "surface": "native" if body.get("surface") == "native" else "web",
        "channel": "production" if mode.production() else "preview",  # the server knows where it runs; the client's claim is ignored
        "build": _txt(body.get("build"), 40),
        "device": {"model": _txt(dev.get("model"), 60), "os": _txt(dev.get("os"), 30), "memory_gb": _num(dev.get("memory_gb"), 0, 64),
                   "cores": _num(dev.get("cores"), 0, 128), "width": _num(dev.get("width"), 0, 5000)},
        "start": {"kind": "warm" if (body.get("start") or {}).get("kind") == "warm" else "cold", "ms": _num((body.get("start") or {}).get("ms"))} if isinstance(body.get("start"), dict) else None,
        "taps": _nums(body.get("taps")),
        "opens": _nums(body.get("opens")),
        "frames": {"total": _num((body.get("frames") or {}).get("total"), 0, 10_000_000), "janky": _num((body.get("frames") or {}).get("janky"), 0, 10_000_000),
                   "scroll_fps": _nums((body.get("frames") or {}).get("scroll_fps"), 50)} if isinstance(body.get("frames"), dict) else None,
        "longest": _num(body.get("longest")),
        "api": _nums(body.get("api")),
    }


async def _ensure_index(db):
    global _indexed
    if not _indexed:
        await db[COL].create_index("at", expireAfterSeconds=TTL_DAYS * 86400)
        await db[COL].create_index([("session", 1), ("at", -1)])
        _indexed = True


@router.post("/beacon", status_code=204)
async def beacon(request: Request) -> Response:
    try:
        raw = await request.body()
        if len(raw) > MAX_BODY:
            return Response(status_code=204)
        import json
        doc = clean(json.loads(raw or b"{}"))
        if doc:
            db = get_db()
            await _ensure_index(db)
            doc["at"] = datetime.now(timezone.utc)
            await db[COL].insert_one(doc)
    except Exception:  # REQ-10604: a meter problem is never the student's problem
        log.debug("perf beacon dropped", exc_info=True)
    return Response(status_code=204)


def _p95(xs):
    s = sorted(xs)
    return s[min(len(s) - 1, int(0.95 * (len(s) - 1) + 0.5))] if s else None


def summarise(docs: list) -> dict:
    cold = [d["start"]["ms"] for d in docs if d.get("start") and d["start"]["kind"] == "cold" and d["start"]["ms"]]
    warm = [d["start"]["ms"] for d in docs if d.get("start") and d["start"]["kind"] == "warm" and d["start"]["ms"]]
    taps = [x for d in docs for x in d.get("taps") or []]
    opens = [x for d in docs for x in d.get("opens") or []]
    fps = [x for d in docs for x in ((d.get("frames") or {}).get("scroll_fps") or [])]
    tot = sum((d.get("frames") or {}).get("total") or 0 for d in docs)
    jank = sum((d.get("frames") or {}).get("janky") or 0 for d in docs)
    longest = max([d.get("longest") or 0 for d in docs] or [0]) or None
    api = [x for d in docs for x in d.get("api") or []]
    m = {"S1": min(cold) if cold else None, "S2": min(warm) if warm else None, "S3": _p95(taps), "S4": _p95(opens),
         "S5": min(fps) if fps else None, "S6": longest, "S7": round(100 * jank / tot, 1) if tot else None, "S8": _p95(api)}
    scores = {k: (round(metric_score(k, v)) if v is not None else None) for k, v in m.items()}
    have = [v for v in scores.values() if v is not None]
    return {"metrics": m, "scores": scores, "speed_score": round(sum(have) / len(have)) if have else None, "measured": len(have)}


@router.get("/sessions")
async def sessions(hours: int = 72):
    if mode.production():
        return Response(status_code=404)
    since = datetime.now(timezone.utc) - timedelta(hours=max(1, min(hours, 24 * TTL_DAYS)))
    t0 = time.monotonic()
    docs = await get_db()[COL].find({"at": {"$gte": since}}, {"_id": 0}).sort("at", -1).to_list(5000)
    by: dict = {}
    for d in docs:
        by.setdefault(d["session"], []).append(d)
    rows = []
    for sid, ds in list(by.items())[:MAX_LIST]:
        first = ds[-1]
        rows.append({"session": sid, "surface": first["surface"], "channel": first["channel"], "build": first.get("build"),
                     "device": first.get("device"), "last": ds[0]["at"].replace(tzinfo=timezone.utc).isoformat(), "batches": len(ds), **summarise(ds)})
    return {"sessions": rows, "count": len(rows), "ms": round((time.monotonic() - t0) * 1000)}
