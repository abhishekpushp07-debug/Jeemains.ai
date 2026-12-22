"""Wit Cards API (Phases 1–2). Lean on purpose: one module per feature, every route under /api.

Wit Cards runs on its own server and database and makes no outbound calls to any other app's server.
"""
import asyncio
from contextlib import asynccontextmanager

from fastapi import FastAPI
from starlette.middleware.cors import CORSMiddleware
from starlette.middleware.gzip import GZipMiddleware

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
from features.colleges import errorlog as college_errorlog, release as college_release  # Phase 43c: error log + release loader
from features.stories.router import router as stories_router  # Phase 34: Stories content (read API)
from features.match.router import router as match_router  # Phase 90: Match API v1 (read-only pilot sets)
from features.health.router import router as health_router
from features.home.router import router as home_router
from features.home.service import seed_home_config
from features.content import bootstrap as content_bootstrap


_release_task: list = []


async def _content_release():
    """Phase 98 R1: fresh / older database -> fill from data/bundle (checksummed; production keeps witcards, story_rings and
    webimg_block equal to the bundle), then the Match JEE release (production only). Never raises; /api/health/content shows it."""
    from features.match import release as match_release
    await content_bootstrap.run()
    await match_release.run(get_db())


@asynccontextmanager
async def lifespan(_: FastAPI):
    _release_task.append(asyncio.create_task(_content_release()))  # R1: bundle + Match release in the background; the API answers at once
    await seed_home_config()  # insert-if-missing only; never overwrites or deletes
    await ensure_account_indexes(get_db())
    await ensure_rapid_indexes(get_db())
    for mod in (social_mod, gangs_mod, duels_mod, rooms_mod):
        await mod.ensure_indexes(get_db())
    await cups_mod.ensure_indexes(get_db())
    await invite_mod.ensure_indexes(get_db())
    await daily_mod.ensure_indexes(get_db())
    await trophy_mod.ensure_indexes(get_db())
    cups_mod.start_loop()  # Knockout Cups move on and Cup Night is drawn with no app open
    college_release.start()  # Phase 43c: apply the checked college release bundle once (background; skips if applied)
    from features.storage import backup74
    backup74.start_loop()  # Phase 74e: daily 03:00 IST Mongo backup to Supabase `backups` (locked, retried; skips if unconfigured)
    yield
    close_client()


app = FastAPI(
    title="Wit Cards API",
    version="1.0.0",
    openapi_url="/api/openapi.json",
    docs_url="/api/docs",
    swagger_ui_oauth2_redirect_url="/api/docs/oauth2-redirect",
    redoc_url=None,
    lifespan=lifespan,
)

app.add_middleware(GZipMiddleware, minimum_size=1024)


MAX_BODY = 1024 * 1024  # Phase 71 (REQ-7105): no API input is larger than 1 MB


@app.middleware("http")
async def body_limit(request, call_next):
    n = request.headers.get("content-length")
    if n and n.isdigit() and int(n) > MAX_BODY:
        from fastapi.responses import JSONResponse
        return JSONResponse({"detail": "Request too large"}, status_code=413)
    return await call_next(request)
college_errorlog.install(app)  # Phase 43c (REQ-1090): college-route errors to a rotated file, no personal data
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST", "PUT"], allow_headers=["*"], expose_headers=["ETag", "Retry-After"])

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
app.include_router(colleges_router, prefix="/api")
app.include_router(stories_router, prefix="/api")
from features.legal.router import router as legal_router  # noqa: E402  Phase 71 (REQ-7106)
app.include_router(legal_router, prefix="/api")
