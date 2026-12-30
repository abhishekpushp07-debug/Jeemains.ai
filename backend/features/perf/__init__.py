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
        "screens": _screens(body.get("screens")),
    }


def _screens(xs) -> list:
    """Phase 133b (REQ-13322): per screen open - the route's first segment, open ms, API wait ms, API KB. Nothing else."""
    out = []
    for x in (xs if isinstance(xs, list) else [])[:50]:
        if not isinstance(x, dict) or not isinstance(x.get("s"), str) or not x["s"].startswith("/"):
            continue
        name = x["s"][:40]
        if not all(c.isalnum() or c in "/-_()[]" for c in name):
            continue
        ms, net, kb = _num(x.get("ms"), 0, 60_000), _num(x.get("net"), 0, 60_000), _num(x.get("kb"), 0, 100_000)
        if ms is not None:
            out.append({"s": name, "ms": ms, "net": net or 0.0, "kb": kb or 0.0})
    return out


def screen_table(docs: list) -> list:
    """per screen: opens, median open ms, median API wait, median render (open - API wait, floored at 0), median KB"""
    by: dict = {}
    for d in docs:
        for x in d.get("screens") or []:
            by.setdefault(x["s"], []).append(x)
    med = lambda v: sorted(v)[len(v) // 2] if v else None  # noqa: E731
    rows = [{"screen": k, "opens": len(v), "open_ms": med([x["ms"] for x in v]), "net_ms": med([x["net"] for x in v]),
             "render_ms": med([max(0.0, x["ms"] - x["net"]) for x in v]), "kb": med([x["kb"] for x in v])} for k, v in by.items()]
    return sorted(rows, key=lambda r: -(r["open_ms"] or 0))[:30]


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
        body = json.loads(raw or b"{}")
        doc = clean(body)
        if doc and not _allow(doc["session"]):  # Phase 107 (REQ-10707): a runaway client can't flood the store
            return Response(status_code=204)
        if doc:
            await _crashes(body.get("crashes"))
            db = get_db()
            await _ensure_index(db)
            doc["at"] = datetime.now(timezone.utc)
            await db[COL].insert_one(doc)
    except Exception:  # REQ-10604: a meter problem is never the student's problem
        log.debug("perf beacon dropped", exc_info=True)
    return Response(status_code=204)


# Phase 107 (REQ-10707): at most 20 batches per session per 10 minutes, and 3000 per 10 minutes in total (per process)
_RL: dict = {}
_RL_ALL: list = []


def _allow(session: str) -> bool:
    now = time.monotonic()
    while _RL_ALL and now - _RL_ALL[0] > 600:
        _RL_ALL.pop(0)
    xs = [t for t in _RL.get(session, []) if now - t < 600]
    if len(xs) >= 20 or len(_RL_ALL) >= 3000:
        _RL[session] = xs
        return False
    xs.append(now)
    _RL[session] = xs
    _RL_ALL.append(now)
    if len(_RL) > 5000:
        _RL.clear()
    return True


CRASH = "perf_crashes"  # Phase 107 (REQ-10710): anonymous crash counts - error name + screen + surface + build + day


async def _crashes(xs) -> None:
    if not isinstance(xs, list) or not xs:
        return
    db = get_db()
    day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    for x in xs[:10]:
        if not isinstance(x, dict):
            continue
        key = {"day": day, "name": _txt(x.get("name"), 80) or "Error", "screen": _txt(x.get("screen"), 60) or "?",
               "surface": _txt(x.get("surface"), 10) or "?", "build": _txt(x.get("build"), 40) or "?"}
        await db[CRASH].update_one(key, {"$inc": {"count": 1}, "$set": {"at": datetime.now(timezone.utc)}}, upsert=True)


def _owner_ok(request: Request) -> bool:
    """Phase 107 (REQ-10704/10705): the owner reads production speed and errors with OWNER_ADMIN_TOKEN (header
    X-Owner-Token). Anything else gets a plain 404."""
    import hmac
    import os
    want = os.environ.get("OWNER_ADMIN_TOKEN") or ""
    got = request.headers.get("x-owner-token") or ""
    return bool(want) and len(got) >= 8 and hmac.compare_digest(want, got)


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


async def _session_rows(hours: int) -> list:
    since = datetime.now(timezone.utc) - timedelta(hours=max(1, min(hours, 24 * TTL_DAYS)))
    docs = await get_db()[COL].find({"at": {"$gte": since}}, {"_id": 0}).sort("at", -1).to_list(5000)
    by: dict = {}
    for d in docs:
        by.setdefault(d["session"], []).append(d)
    rows = []
    for sid, ds in list(by.items())[:MAX_LIST]:
        first = ds[-1]
        dev = first.get("device") or {}
        rows.append({"surface": first["surface"], "channel": first["channel"], "build": first.get("build"),
                     "device": {k: dev.get(k) for k in ("model", "os", "memory_gb", "cores", "width") if k in dev},
                     "last": ds[0]["at"].replace(tzinfo=timezone.utc).isoformat(), "batches": len(ds), **summarise(ds)})
    return rows


@router.get("/owner/sessions")
async def owner_sessions(request: Request, hours: int = 72):
    """Phase 107 (REQ-10704/10705): the owner speed page - recent sessions (no session ids, no personal data) and one
    Speed Score per surface (web / native)."""
    if not _owner_ok(request):
        return Response(status_code=404)
    rows = await _session_rows(hours)
    since = datetime.now(timezone.utc) - timedelta(hours=max(1, min(hours, 24 * TTL_DAYS)))
    totals = {x["_id"]: x["n"] for x in await get_db()[COL].aggregate([{"$match": {"at": {"$gte": since}}}, {"$group": {"_id": {"s": "$session", "f": "$surface"}}},
                                                                     {"$group": {"_id": "$_id.f", "n": {"$sum": 1}}}]).to_list(10)}
    by_surface = {}
    for surf in ("web", "native"):
        ss = [r["speed_score"] for r in rows if r["surface"] == surf and r["speed_score"] is not None]
        by_surface[surf] = {"sessions": totals.get(surf, 0), "listed": len([r for r in rows if r["surface"] == surf]), "median_speed_score": sorted(ss)[len(ss) // 2] if ss else None}
    docs = await get_db()[COL].find({"at": {"$gte": since}, "screens.0": {"$exists": True}}, {"_id": 0, "screens": 1}).to_list(5000)
    return {"sessions": rows, "count": len(rows), "by_surface": by_surface, "screens": screen_table(docs)}


@router.get("/owner/errors")
async def owner_errors(request: Request, days: int = 7):
    """Phase 107 (REQ-10710/10711): the error digest - crash counts by day, error, screen and build."""
    if not _owner_ok(request):
        return Response(status_code=404)
    since = (datetime.now(timezone.utc) - timedelta(days=max(1, min(days, 30)))).strftime("%Y-%m-%d")
    rows = await get_db()[CRASH].find({"day": {"$gte": since}}, {"_id": 0, "at": 0}).sort([("day", -1), ("count", -1)]).to_list(500)
    return {"errors": rows, "total": sum(r.get("count", 0) for r in rows)}


@router.get("/owner/client-errors")
async def owner_client_errors(request: Request, days: int = 14):
    """Phase 137: the owner's "App crashes" list - the app's own reports (already masked, no user id), grouped by message, newest first."""
    if not _owner_ok(request):
        return Response(status_code=404)
    since = datetime.now(timezone.utc) - timedelta(days=max(1, min(days, 30)))
    rows = await get_db()["client_errors"].aggregate([
        {"$match": {"at": {"$gte": since}}}, {"$sort": {"at": -1}},
        {"$group": {"_id": "$message", "count": {"$sum": 1}, "fatal": {"$sum": {"$cond": ["$fatal", 1, 0]}}, "last": {"$first": "$at"},
                    "kind": {"$first": "$kind"}, "screen": {"$first": "$screen"}, "app_version": {"$first": "$app_version"},
                    "device": {"$first": "$device"}, "stack": {"$first": "$stack"}}},
        {"$sort": {"last": -1}}, {"$limit": 100}]).to_list(100)
    return {"crashes": [{"message": r.pop("_id"), **r, "stack": (r.get("stack") or "")[:600]} for r in rows], "total": sum(r["count"] for r in rows)}


health = APIRouter(prefix="/health", tags=["health"])


@health.get("/deep")
async def deep():
    """Phase 107 (REQ-10708): database round trip plus the collections the first screens need, with timings. No data."""
    t0 = time.monotonic()
    out: dict = {"ok": True, "checks": {}}
    db = get_db()
    try:
        await db.command("ping")
        out["checks"]["db"] = {"ok": True, "ms": round((time.monotonic() - t0) * 1000, 1)}
        for c in ("colleges", "content_cards", "college_stories", "perf_beacons"):
            t1 = time.monotonic()
            n = await db[c].estimated_document_count()
            out["checks"][c] = {"ok": True, "count": n, "ms": round((time.monotonic() - t1) * 1000, 1)}
    except Exception as e:  # noqa: BLE001
        out["ok"] = False
        out["checks"]["error"] = type(e).__name__
    out["mode"] = "production" if mode.production() else "preview"
    out["ms"] = round((time.monotonic() - t0) * 1000, 1)
    from core.overload import error_rate
    out["errors_15m"] = error_rate()  # P118 REQ-11805: this worker's 5xx rate for the owner's uptime alert
    return out
