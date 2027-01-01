"""Wit Cards API (Phases 1–2). Lean on purpose: one module per feature, every route under /api.

Wit Cards runs on its own server and database and makes no outbound calls to any other app's server.
"""
import json
import asyncio
import logging
import logging.handlers
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from starlette.middleware.cors import CORSMiddleware
from core.gzip_mw import ThreadedGZipMiddleware

from core.db import get_db, close_client
from features.accounts.router import ensure_indexes as ensure_account_indexes
from features.accounts.router import router as accounts_router
from features.content.router import router as content_router
from features.witcards.router import router as witcards_router
from features.rapid.router import ensure_indexes as ensure_rapid_indexes
from features.rapid.router import router as rapid_router
from features.duels import duels as duels_mod, gangs as gangs_mod, rooms as rooms_mod, social as social_mod
from features.accounts import guest_social, invite as invite_mod  # noqa: F401  Phase 37a: registers the friends / gangs / store / cup mergers
from features.cups import cups as cups_mod, night as night_mod, squads as squads_mod
from features.daily import daily as daily_mod
from features.store import store as store_mod
from features.trophy import trophy as trophy_mod
from features.rank import router as rank_mod
from features.colleges.router import router as colleges_router  # Phase 31: Colleges pipeline (read API)
from features.art.router import router as art_router  # Phase 102: owner-art derivatives (cached, immutable)
from features import telemetry  # Phase 102: client-error reports, capped slow log (REQ-10202/10206)
from features.colleges import errorlog as college_errorlog, release as college_release  # Phase 43c: error log + release loader
from features.stories.router import router as stories_router  # Phase 34: Stories content (read API)
from features.formula.router import router as formula_router
from features.match.router import router as match_router  # Phase 90: Match API v1 (read-only pilot sets)
from features.health.router import router as health_router
from features.home.router import router as home_router
from features.home.service import seed_home_config
from features.content import bootstrap as content_bootstrap
from features.perf import router as perf_router, health as health_deep_router
from features.moderation import router as moderation_mod
moderation_router = moderation_mod.router


_release_task: list = []


def _college_release_in_thread() -> None:
    """Phase 43c's college release (apply once; skips if applied), run in a worker thread with its own loop and client so its
    writes never stall the API. Same apply() and the same status record as college_release.start()."""
    from motor.motor_asyncio import AsyncIOMotorClient

    from core.config import DB_NAME, MONGO_URL
    if not (college_release.DIR / "manifest.json").exists():
        return

    async def go():
        c = AsyncIOMotorClient(MONGO_URL)
        try:
            r = await college_release.apply(c[DB_NAME])
            logging.getLogger("colleges.release").info("college release: %s %s", r.get("status"), r.get("release"))
        except Exception as e:  # noqa: BLE001
            logging.getLogger("colleges.release").exception("college release loader failed")
            college_release._last.update({"status": "error", "why": type(e).__name__})
        finally:
            c.close()
    asyncio.run(go())
CONTENT_GRACE_S = float(os.environ.get("CONTENT_GRACE_S", "20"))  # optional; production uses the default (no secret needed)


async def _content_release():
    """Phase 98 R1: fresh / older database -> fill from data/bundle (checksummed; production keeps witcards, story_rings and
    webimg_block equal to the bundle), then the Match JEE release (production only). Never raises; /api/health/content shows it."""
    from features.match import release as match_release
    await asyncio.sleep(CONTENT_GRACE_S)  # R1 fix: let the platform see a healthy app first; the load then runs in a worker thread
    lag = {"max_ms": 0.0}

    async def probe():  # how late the event loop wakes during the load (shown in /api/health/content)
        while True:
            t = asyncio.get_running_loop().time()
            await asyncio.sleep(0.05)
            lag["max_ms"] = max(lag["max_ms"], (asyncio.get_running_loop().time() - t - 0.05) * 1000)
            content_bootstrap.state["loop_lag_max_ms"] = round(lag["max_ms"], 1)
    pt = asyncio.create_task(probe())
    try:
        await content_bootstrap.run()
        await match_release.run()
    finally:
        pt.cancel()


def _logs_off_the_loop() -> None:
    """Phase 105 (pocket 7): the stall sampler's top frame under 100 students right after a start was logging's emit (a
    blocking write to the supervisor pipe) on the loop thread. Every handler of the root and uvicorn loggers moves behind
    one QueueHandler; a QueueListener thread writes them. Same records, same format, same files; idempotent."""
    import logging.handlers
    import queue
    q: queue.SimpleQueue = queue.SimpleQueue()
    moved = []
    for name in ("", "uvicorn", "uvicorn.error", "uvicorn.access"):
        lg = logging.getLogger(name)
        hs = [h for h in lg.handlers if not isinstance(h, logging.handlers.QueueHandler)]
        if not hs:
            continue
        for h in hs:
            lg.removeHandler(h)
        qh = _NamedQueueHandler(q, name)
        lg.addHandler(qh)
        moved.append((name, hs, qh))
    if moved:
        listener = logging.handlers.QueueListener(q, _Fanout({n: hs for n, hs, _ in moved}), respect_handler_level=False)
        listener.start()
        _log_listener.append((listener, moved))


_log_listener: list = []  # at shutdown: flush the queue, then give each logger its own handlers back


def _logs_back_on_the_loop() -> None:
    while _log_listener:
        listener, moved = _log_listener.pop()
        listener.stop()  # writes the last queued records
        for name, hs, qh in moved:
            lg = logging.getLogger(name)
            lg.removeHandler(qh)
            for h in hs:
                lg.addHandler(h)


class _NamedQueueHandler(logging.handlers.QueueHandler):
    def __init__(self, q, owner: str):
        super().__init__(q)
        self.owner = owner

    def prepare(self, record):
        # in-process only: hand the record over untouched (uvicorn's access formatter reads record.args)
        record._wc_owner = self.owner
        return record


class _Fanout:
    """the listener's single 'handler': each record goes to the handlers its own logger had, with their levels"""
    def __init__(self, by_owner: dict):
        self.by_owner = by_owner

    def handle(self, record):
        for h in self.by_owner.get(getattr(record, "_wc_owner", ""), ()):
            if record.levelno >= h.level:
                h.handle(record)


async def _warm_routes() -> None:
    """Phase 105 (pocket 7): FastAPI 0.141 builds the matching state of every route on the first request past /api/health
    (~90 ms of CPU here; ~400 ms at 0.25 CPU). That one-off build was the 406-418 ms loop stall of the first seconds
    after a restart. One in-process request to a path no route has (a 404) builds it before the server takes students."""
    import httpx
    async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://warm") as cx:
        await cx.get("/api/__warm_routes__")


async def _purge_orphans():
    from features.accounts.purge import purge_orphans
    n = await purge_orphans(get_db())
    logging.getLogger("startup").warning("purge_orphans: %d rf_profiles row(s) of deleted or missing accounts purged", n)


@asynccontextmanager
async def lifespan(_: FastAPI):
    # R1 hardening (CTO 22 Dec): no startup step may stop the app from serving. Each index build is tried on its own and logged;
    # the heavier one-off work (trophy backfill, colleges release, content load) runs in the background, off the event loop.
    _logs_off_the_loop()  # Phase 105: uvicorn has configured its loggers by now
    async def guarded(name, coro):
        try:
            await coro
        except Exception:  # noqa: BLE001
            logging.getLogger("startup").exception("startup step %s failed (the app keeps serving)", name)

    await guarded("home_config", seed_home_config())  # insert-if-missing only; never overwrites or deletes
    await guarded("account_indexes", ensure_account_indexes(get_db()))
    await guarded("rapid_indexes", ensure_rapid_indexes(get_db()))
    from core import indexes118
    await guarded("p118_indexes", indexes118.ensure_indexes(get_db()))
    for mod in (social_mod, gangs_mod, duels_mod, rooms_mod):
        await guarded(f"{mod.__name__}.indexes", mod.ensure_indexes(get_db()))
    await guarded("cups_indexes", cups_mod.ensure_indexes(get_db()))
    await guarded("moderation_indexes", moderation_mod.ensure_indexes(get_db()))
    await guarded("invite_indexes", invite_mod.ensure_indexes(get_db()))
    await guarded("daily_indexes", daily_mod.ensure_indexes(get_db()))
    cups_mod.start_loop()  # Knockout Cups move on and Cup Night is drawn with no app open
    from features.storage import backup74
    backup74.start_loop()  # Phase 74e: daily 03:00 IST Mongo backup to Supabase `backups` (locked, retried; skips if unconfigured)
    _release_task.append(asyncio.create_task(guarded("trophy", trophy_mod.ensure_indexes(get_db()))))  # its indexes + backfill (RF code unchanged)
    _release_task.append(asyncio.create_task(guarded("college_release", asyncio.to_thread(_college_release_in_thread))))  # Phase 43c, off the loop
    _release_task.append(asyncio.create_task(_content_release()))  # R1: after a grace period, off the event loop
    _release_task.append(asyncio.create_task(guarded("purge_orphans", _purge_orphans())))  # iteration_151: privacy sweep, count only
    # Phase 102 part 2 (P3): full (gen 2) garbage collections were the longest event-loop pauses left under load (up to
    # ~220 ms at 0.25 CPU), mostly re-scanning the long-lived objects of imports and warm caches. gc.freeze() moves the
    # objects alive at that moment out of future collections (no object is freed or changed). Run at 20 s, 1 and 3 minutes,
    # after the startup work and the first caches; each call is a cheap list move, never a scan.
    import gc
    loop = asyncio.get_running_loop()
    # Phase 105 (pocket 7): also once right away, so the import-time objects never ride in the full collections of the
    # first 20 s (with students arriving at once after a restart those were the 300-400 ms loop stalls)
    gc.freeze()
    for after in (20, 60, 180):
        loop.call_later(after, gc.freeze)
    await guarded("route_warm", _warm_routes())
    yield
    close_client()
    _logs_back_on_the_loop()  # Phase 105: the last queued records are written before the process exits


app = FastAPI(
    title="Wit Cards API",
    version="1.0.0",
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    swagger_ui_oauth2_redirect_url="/api/docs/oauth2-redirect",
    redoc_url=None,
    lifespan=lifespan,
)

from core.cache_policy import CachePolicy  # noqa: E402
app.add_middleware(CachePolicy, root=app)  # Phase 133b (REQ-13325): public GETs -> public + s-maxage + ETag/304; personal -> private, no-store
from core.etag_mw import ETagMiddleware  # noqa: E402
app.add_middleware(ETagMiddleware)  # Phase 113b (REQ-11352): inside gzip - strong ETag + revalidation on the large indexes
app.add_middleware(ThreadedGZipMiddleware, minimum_size=1024, compresslevel=5)  # Phase 102 p2: big bodies compressed off the loop (core/gzip_mw.py);  # Phase 102: level 9 (the default) cost ~3× the CPU for ~2% smaller bodies; 0.25-CPU load test


MAX_BODY = 1024 * 1024  # Phase 71 (REQ-7105): no API input is larger than 1 MB


@app.middleware("http")
async def body_limit(request, call_next):
    n = request.headers.get("content-length")
    if n and n.isdigit() and int(n) > MAX_BODY:
        from fastapi.responses import JSONResponse
        return JSONResponse({"detail": "Request too large"}, status_code=413)
    return await call_next(request)
telemetry.install_slow_log(app)  # Phase 102 (REQ-10206): > 1 s and 5xx to the capped app_slow_log, fire-and-forget
college_errorlog.install(app)  # Phase 43c (REQ-1090): college-route errors to a rotated file, no personal data
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST", "PUT"], allow_headers=["*"], expose_headers=["ETag", "Retry-After"])
from core.abuse import AbuseLimits  # noqa: E402  P117 (REQ-11705): write rate + body-size limits
app.add_middleware(AbuseLimits)
from core.lockdown import Lockdown  # noqa: E402  P117: outermost - production 404s for dev routes, own-origin CORS, security headers
app.add_middleware(Lockdown)
from core.overload import Backpressure  # noqa: E402  P118 (REQ-11803/11804): outermost - fast 503 + Retry-After on overload or Mongo down
app.add_middleware(Backpressure)
from core import perf135  # noqa: E402  Phase 135: DEV-only per-request query counter + server time (nothing in production)
perf135.install(app)

app.include_router(health_router, prefix="/api")
from features.fast_mode import router as fast_router  # noqa: E402  Phase 49: preview-only Expo Go Fast mode
app.include_router(fast_router, prefix="/api")


@app.get("/api/health/colleges", tags=["health"])
async def colleges_health():
    """Phase 43c: the mode this server decided (preview / production) and the college release loader's last result."""
    return await college_release.status()


@app.get("/api/health/content", tags=["health"])
async def content_health():
    """Deploy check: the first-start content fill, the data/static checksums and (R1) the Match JEE release loader."""
    from features.colleges import mode
    from features.match import release as match_release
    return {**content_bootstrap.state, "mode": mode.mode(), "match_release": match_release.state}
app.include_router(home_router, prefix="/api")


@app.get("/api/app/bootstrap", tags=["home"])
async def app_bootstrap(response: Response):
    """Phase 133b (REQ-13324): Home's public data in ONE round trip - the Stories row config (/app/home), the app config
    (/app/config) and the Match catalog (/match/v1/catalog), each exactly as its own endpoint returns it. Public: the cache policy
    adds s-maxage + ETag. Personal data stays on its own private calls after the first paint. Here in server.py because only
    server.py may import Match (test_match_phase91 module boundary)."""
    from features.home.service import get_home
    from features.match import api_v1 as match_api
    from features.trial.router import app_config

    class _NoTag:  # the catalog's own ETag check: always answer in full inside the bundle
        headers: dict = {}
    home = await get_home()
    cat = await match_api.catalog(_NoTag())  # type: ignore[arg-type]
    response.headers["Cache-Control"] = "public, max-age=30"
    return {"home": home.model_dump(mode="json") if hasattr(home, "model_dump") else home, "config": await app_config(), "catalog": json.loads(cat.body)}
app.include_router(content_router, prefix="/api")
app.include_router(accounts_router, prefix="/api")
app.include_router(witcards_router, prefix="/api")
app.include_router(match_router, prefix="/api")  # Phase 90
app.include_router(rapid_router, prefix="/api")
app.include_router(social_mod.router, prefix="/api")
app.include_router(gangs_mod.router, prefix="/api")
app.include_router(invite_mod.router, prefix="/api")  # Phase 37b: the invitation counters' mirror
app.include_router(rooms_mod.router, prefix="/api")
app.include_router(duels_mod.router, prefix="/api")
app.include_router(trophy_mod.router, prefix="/api")  # before cups: "/rf/cups/champions" must not read as a cup id
app.include_router(night_mod.router, prefix="/api")  # before cups: "/rf/cups/night" must not read as a cup id
app.include_router(cups_mod.router, prefix="/api")
app.include_router(squads_mod.router, prefix="/api")
app.include_router(daily_mod.router, prefix="/api")
app.include_router(store_mod.router, prefix="/api")
app.include_router(rank_mod.router, prefix="/api")
from features.rank.neet import router as neet_router  # noqa: E402  Phase 50: NEET Cut off / College world
app.include_router(neet_router, prefix="/api")
from features.rank.neet_state import router as neet_state_router  # noqa: E402  Phase 111/112: NEET state quota (85 %)
app.include_router(neet_state_router, prefix="/api")
from features.rank.neet_chances import router as neet_chances_router  # noqa: E402  Phase 131: NEET "Meri chances"
app.include_router(neet_chances_router, prefix="/api")
from features.llm.router import router as llm_router  # noqa: E402  owner task: Anthropic-first provider check (dev route, 404 in production)
app.include_router(llm_router, prefix="/api")
app.include_router(colleges_router, prefix="/api")
app.include_router(art_router, prefix="/api")
app.include_router(telemetry.router, prefix="/api")
app.include_router(perf_router, prefix="/api")  # Phase 106: real-phone speed meter
app.include_router(health_deep_router, prefix="/api")  # Phase 107: /api/health/deep
app.include_router(stories_router, prefix="/api")
app.include_router(formula_router, prefix="/api")
app.include_router(moderation_router, prefix="/api")  # Phase 144: player report + block
from features.legal.router import router as legal_router  # noqa: E402  Phase 71 (REQ-7106)
app.include_router(legal_router, prefix="/api")
from features.seo.router import router as seo_router  # noqa: E402  P116 (REQ-11609)
app.include_router(seo_router, prefix="/api")
from features.trial.router import router as trial_router  # noqa: E402  Phase 120b: guest trial + app config
app.include_router(trial_router, prefix="/api")
