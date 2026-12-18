from dotenv import load_dotenv
from pathlib import Path

load_dotenv(Path(__file__).parent / ".env")
from tejas.required_config import refuse_start_if_missing
refuse_start_if_missing()
import os, uuid, time
import tejas.reports  # noqa: F401  fail fast on report syntax errors (it is otherwise imported lazily)
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException
from starlette.datastructures import MutableHeaders
from fastapi.exceptions import RequestValidationError
from tejas.origins import ExplicitOriginCORS, configured_origins, origin_allowed, same_host
from tejas import app_keys
from tejas import (
    auth,
    content,
    attempts,
    jobs,
    reviewers,
    phone,
    profiles,
    corrections,
    answers,
    engineering,
    imports,
    competitions,
    reviews,
    chapter_books,
    ai_solutions,
    cohorts,
    smart_imports,
    exam_navigation,
    mock_books,
    mock_solutions,
    manual_solutions,
    question_reports,
    learning_progress,
    my_tests,
    historical_rank,
    bitsat_branches,
    live_series,
    series_days,
    series_streak,
    jee_transfer,
    attempt_status,
    pyq,
    pyq_import,
    students,
    book_imports,
    book_replace,
    structure,
    integrity,
    library,
    master,
    written,
    key_import,
    series_admin,
    chapter_split,
    draft_preview,
    qa_cleanup,
    timeline,
    analysis_api,
    names,
    media,
    app_connect,
    dreams,
    storage_health,
    storage_move,
    source_repaint,
    question_records,
    misfire,
    duplicates,
    machine,
    book_delete,
    ceo,
    ceo_signups,
    final_check,
    activity,
    contacts,
    series_insights,
    choice,
    misfire_mock,
    me_prefs,
    matched_api,
    attempt_papers,
    levels,
    test_accounts,
    series_board,
    account_delete,
)
from tejas.db import indexes, client
from tejas import question_tags, class_levels, rank_details, high_chance, hc_pdf, hc_chapters, hc_sheet, hc_switch, hc_cw, hc_gaps, hc_coverage, hc_mine, hc_label, hc_tagbank, hc_fix, solution_live, bank_api, card_api, card_student, one_solution, exam_cards, card_join, question_versions, shift_papers, matched_publish
from tejas import t200_admin, t200_student
from tejas import test_pass
from tejas import app_first
from tejas import guides
from tejas import seo_pyq
from tejas import seo_pyq_neet
from tejas import student_pack
from tejas import answer_batch
from tejas import board_live
from tejas import live_day
from tejas import infra
from tejas import seo_indexnow
from tejas import seo_students
from tejas import rapid_fire_link
from tejas import brand_page
from tejas import feed_api
from tejas import content_check, owner_desk
from tejas import witcircle_relay
from tejas.contracts import EnvelopeResponse, error_response, request_id
from tejas_storage import StorageError, StorageWaiting


@asynccontextmanager
async def lifespan(app):
    await indexes()
    from tejas import shared_cache
    from tejas import queue_adapter
    await queue_adapter.start()   # Phase 100 K: QUEUE_URL wake-ups; unset -> nothing (MongoDB queue, today)
    await shared_cache.start()   # optional Upstash Redis for public data; absent or failing -> MongoDB, never an error
    await auth.seed_owner()
    await structure.seed()
    try:
        from tejas.launch_switches import apply_once
        await apply_once()   # Phase 111: NeetLive only; once per database (marker launch_switches_v1)
    except Exception:  # noqa: BLE001  never stops the server from starting
        import logging
        logging.getLogger('tejas').warning('launch switches not applied this start', exc_info=True)
    import asyncio
    asyncio.create_task(library.run_cleanups())
    app.state.storage_watch = asyncio.create_task(storage_health.watch())
    from tejas.student_pack import prewarm_loop
    app.state.prewarm = asyncio.create_task(prewarm_loop())   # Phase 93 I: NeetLive only (split_pack); returns at once elsewhere
    from tejas.exam_site import SITE as _SITE
    if _SITE.get('live_day'):   # Phase 98: the live-day minute buckets (kept 2 days)
        from tejas.live_counters import ensure as _live_ensure, flush_loop as _live_flush
        try:
            await _live_ensure()
        except Exception:  # noqa: BLE001  the numbers are a help, never a start blocker
            pass
        app.state.live_flush = asyncio.create_task(_live_flush())
    from tejas.grade_sweeper import sweep_loop
    app.state.grade_sweep = asyncio.create_task(sweep_loop())   # Phase 95 C/D/P: NeetLive only (grade_sweep); returns at once elsewhere
    from tejas.app_keys import refresh_loop as _app_keys_loop
    app.state.app_keys = asyncio.create_task(_app_keys_loop())   # Phase 107 D: NeetLive only (app_keys); returns at once elsewhere
    from tejas.live_window import apply_to_upcoming
    await apply_to_upcoming()
    try:
        from tejas.chapter_time import apply_ratio_once
        await apply_ratio_once()
    except Exception:  # noqa: BLE001  never stops the server from starting; tried again at the next start
        import logging
        logging.getLogger('tejas').warning('chapter-wise time by ratio not applied this start')
    try:
        from tejas.shift_papers import apply_time_once
        await apply_time_once()
    except Exception:  # noqa: BLE001  never stops the server from starting; tried again at the next start
        import logging
        logging.getLogger('tejas').warning('2027 Jan Attempt time by ratio not applied this start')
    try:
        from tejas.class_stats import left_out_once, basis_once
        await left_out_once()
        await basis_once()
    except Exception:  # noqa: BLE001  never stops the server from starting; tried again at the next start
        import logging
        logging.getLogger('tejas').warning('class recount for test accounts not done this start')
    from tejas.mock_solutions import solutions
    from tejas.db import SafeIndexes
    solutions = SafeIndexes(solutions)
    await solutions.create_index('id', unique=True)
    await solutions.create_index([('state', 1), ('order', 1)])
    await solutions.create_index('set_id')
    yield
    app.state.storage_watch.cancel()
    app.state.prewarm.cancel()
    app.state.grade_sweep.cancel()
    await app_connect.close()
    await shared_cache.close()
    from tejas import queue_adapter
    await queue_adapter.close()
    client.close()


app = FastAPI(
    title="jeemains.ai API",
    version="1.0.0",
    lifespan=lifespan,
    default_response_class=EnvelopeResponse,
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
)
from tejas.http_limits import JsonBodyLimits
from tejas.safety import ContentSafetyHold
app.add_middleware(JsonBodyLimits, contracts_owner=app)
app.add_middleware(ContentSafetyHold)
from tejas.import_guard import ImportGuard
app.add_middleware(ImportGuard)
from tejas.admission import AdmissionGate
app.add_middleware(AdmissionGate, owner=app)
from tejas.exam_site import SITE as _SITE_FILE
# the deployment host (FRONTEND_URL) + CORS_ORIGINS + this site's own LOCAL origins (NeetLive: neetlive.ai, www.); anything else fails closed
origins = configured_origins(os.environ['FRONTEND_URL'], ','.join(filter(None, [os.environ.get('CORS_ORIGINS') or '', *(_SITE_FILE.get('own_origins') or [])])))
app.add_middleware(
    ExplicitOriginCORS,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type", "If-None-Match", "If-Range", "Range", "X-NL-Pack"],   # X-NL-Pack: Phase 93, the client asks for questions by pack reference
    expose_headers=["ETag", "Content-Range", "Accept-Ranges", "Retry-After"],
)


class Protections:
    """Pure ASGI (no BaseHTTPMiddleware task hop): request id, cross-origin write guard and security headers."""

    HEADERS = {
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "same-origin",
        "Cache-Control": "private, no-store",
        "X-Robots-Tag": "noindex, nofollow",
        "X-Frame-Options": "DENY",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    }
    # Public CDN pictures set their own Cache-Control; anything else on /api/media stays private, no-store.
    MEDIA_HEADERS = {
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "same-origin",
        "X-Frame-Options": "DENY",
        "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
    }

    PUBLIC = {"/api/series/all-india-jee/days", "/api/series/all-india-neet/days", "/api/live/status"}   # Phase 98: the live-day status (no personal data)
    PAGES = ("/api/pages/", "/api/public/neet-ug/pyq", "/api/packs/")   # /api/packs/: Phase 93 immutable student packs (no personal data)

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        rid = str(uuid.uuid4())
        ctx = request_id.set(rid)
        started = time.perf_counter()

        sent = False

        async def stamped(message):
            nonlocal sent
            if message["type"] == "http.response.start":
                sent = True
                headers = MutableHeaders(scope=message)
                media = scope["path"].startswith("/api/media/")
                page = scope["path"].startswith(self.PAGES)   # Phase 87: public no-JS pages keep their own cache and robots words
                own_robots = headers.get("x-robots-tag")
                public = headers.get("cache-control", "") if scope["path"] in self.PUBLIC or page else ""
                headers.update({**(self.MEDIA_HEADERS if media else self.HEADERS), "X-Request-ID": rid,
                                "Server-Timing": f"app;dur={(time.perf_counter()-started)*1000:.1f}"})
                if media and "cache-control" not in headers:
                    headers["Cache-Control"] = "private, no-store"
                if public.startswith("public"):   # the series days: the same answer for everyone, no personal data
                    headers["Cache-Control"] = public
                if page:
                    del headers["X-Robots-Tag"]
                    if own_robots:
                        headers["X-Robots-Tag"] = own_robots
                if scope["path"].startswith(("/api/ceo/", "/api/rapid-fire/")):
                    headers["Referrer-Policy"] = "no-referrer"
            await send(message)

        try:
            origin = next((v.decode("latin-1") for k, v in scope["headers"] if k == b"origin"), None)
            if scope["method"] in ("POST", "PUT", "PATCH", "DELETE") and origin is not None and not origin_allowed(origin, origins) and not (
                    _SITE_FILE.get('same_origin_writes') and same_host(origin, next((v.decode("latin-1") for k, v in scope["headers"] if k == b"host"), ''))):
                return await error_response("Cross-origin write rejected.", 403, "origin_denied")(scope, receive, stamped)
            await self.app(scope, receive, stamped)
        except Exception:
            if not sent:  # keep the {data,error,meta} envelope and headers; the error is re-raised for the server log
                await error_response("Something went wrong on our side. Saved answers are unchanged; please try again.", 500, "server_error")(scope, receive, stamped)
            raise
        finally:
            request_id.reset(ctx)


from tejas.app_chapter import AppChapterFields   # Phase 108 D (NeetLive flag app_chapters): additive app chapter words
app.add_middleware(AppChapterFields)
app.add_middleware(Protections)


@app.exception_handler(HTTPException)
async def http_error(request, exc):
    if isinstance(exc.detail, dict) and 'code' in exc.detail:   # a refusal with its own code and fields (Solution during a paper)
        d = dict(exc.detail)
        response = error_response(d.pop('message', ''), exc.status_code, d.pop('code'), d)
    else:
        response = error_response(exc.detail, exc.status_code, "http_" + str(exc.status_code))
    if exc.headers:
        response.headers.update(exc.headers)
    if exc.status_code in (429, 503) and "Retry-After" not in response.headers:
        response.headers["Retry-After"] = "3"
    return response


@app.exception_handler(RequestValidationError)
async def validation_error(request, exc):
    return error_response(
        "; ".join(e["msg"] for e in exc.errors()), 422, "validation_error"
    )


@app.exception_handler(StorageWaiting)
async def storage_waiting(request, exc):
    # Super Admin hears plainly whether Supabase is away or only this one file was returned, and that nothing was half-saved; students get the usual short message.
    admin = request.url.path.startswith(('/api/admin', '/api/studio'))
    why = f" Wajah: {exc.reason}." if getattr(exc, 'reason', '') else ""
    lead = "Yeh file Supabase mein save nahi hui (Supabase chal raha hai, sirf yahi file lauti)." if getattr(exc, 'scope', 'away') in ('file', 'stuck') else "Supabase abhi file nahi le raha."
    message = lead + " Kuch aadha save nahi hua; thodi der mein phir try kijiye." + why if admin else "Private content is temporarily unavailable. Please retry shortly."
    response = error_response(message, 503, "storage_waiting" if admin else "vault_unavailable")
    response.headers["Retry-After"] = "30" if admin else "3"
    return response


@app.exception_handler(StorageError)
async def storage_error(request, exc):
    response = error_response("Private content is temporarily unavailable. Please retry shortly.", 503, "vault_unavailable")
    response.headers["Retry-After"] = "3"
    if request.url.path.startswith("/api/media/"):
        # A picture part that cannot be filled: never cached at the edge, and its Retry-After readable from any page (the CDN part links).
        response.headers.update({"Cache-Control": "no-store", "Access-Control-Allow-Origin": "*", "Access-Control-Expose-Headers": "Retry-After",
                                 "Cross-Origin-Resource-Policy": "cross-origin"})
    return response


async def database_busy(request, exc):
    response = error_response("The service is busy. Keep pending drafts and retry using the same request identifier.", 503, "database_busy")
    response.headers["Retry-After"] = "3"
    return response


from pymongo.errors import ConnectionFailure, ExecutionTimeout, WTimeoutError
for failure in (ConnectionFailure, ExecutionTimeout, WTimeoutError):
    app.add_exception_handler(failure, database_busy)


from tejas.canonical import CanonicalIntegrityError


@app.exception_handler(CanonicalIntegrityError)
async def integrity_error(request, exc):
    import logging
    logging.getLogger(__name__).error('Canonical content check failed request_id=%s', request_id.get())
    return error_response('This content could not be verified. Saved answers are unchanged; contact support.', 503, 'integrity_unavailable')


@app.get('/api/ready')
async def ready():
    await client.admin.command('ping', maxTimeMS=1000)
    return {'status': 'ready', 'capacity_qualified': False}


@app.get("/health", include_in_schema=False)   # Phase 97 J: the platform probe's path; the same cheap answer, no DB work
@app.get("/api/health")
async def health():
    from tejas.exam_site import SITE
    import tejas_storage
    want = SITE.get("storage_root")
    # Phase 35: true/false only — whether STORAGE_ROOT equals this site's own root; never the value (a read-only production probe reads it).
    return {"status": "ok", "service": SITE["service"], "version": "1.0.0",   # LOCAL name (site.json)
            **({"storage_root_ok": tejas_storage.STORAGE_ROOT == want} if want else {})}


@app.get('/api/openapi.json', include_in_schema=False)
async def openapi_spec(u=Depends(auth.owner)):
    # The list of every route is for the owner only; visitors get no map of the server.
    from fastapi.responses import JSONResponse
    return JSONResponse(app.openapi())


for module in [
    auth,
    phone,
    content,
    answers,
    answer_batch,
    board_live,
    live_day,
    infra,
    attempts,
    jobs,
    reviewers,
    profiles,
    corrections,
    engineering,
    imports,
    competitions,
    reviews,
    chapter_books,
    ai_solutions,
    cohorts,
    smart_imports,
    exam_navigation,
    mock_books,
    mock_solutions,
    manual_solutions,
    question_reports,
    learning_progress,
    my_tests,
    historical_rank,
    bitsat_branches,
    live_series,
    series_days,
    series_streak,
    jee_transfer,
    attempt_status,
    pyq,
    pyq_import,
    students,
    book_imports,
    book_replace,
    structure,
    integrity,
    library,
    master,
    written,
    key_import,
    series_admin,
    chapter_split,
    draft_preview,
    qa_cleanup,
    timeline,
    analysis_api,
    names,
    media,
    app_connect,
    dreams,
    storage_health,
    storage_move,
    source_repaint,
    question_records,
    misfire,
    duplicates,
    machine,
    book_delete,
    ceo,
    ceo_signups,
    final_check,
    activity,
    contacts,
    series_insights,
    choice,
    misfire_mock,
    me_prefs,
    matched_api,
    attempt_papers,
    levels,
    test_accounts,
    series_board,
    account_delete,
    question_tags,
    class_levels,
    rank_details,
    high_chance,
    hc_pdf,
    hc_chapters,
    hc_sheet,
    hc_switch,
    hc_cw,
    hc_gaps,
    hc_coverage,
    hc_mine,
    hc_label,
    hc_tagbank,
    solution_live,
    bank_api,
    card_api,
    card_student,
    one_solution,
    exam_cards,
    card_join,
    hc_fix,
    question_versions,
    shift_papers,
    matched_publish,
    t200_admin,
    t200_student,
    test_pass,
    app_first,
    guides,
    seo_pyq,
    seo_pyq_neet,
    student_pack,
    seo_indexnow,
    seo_students,
    rapid_fire_link,
    brand_page,
    feed_api,
    witcircle_relay,
    content_check,
    owner_desk,
    app_keys,
]:
    app.include_router(module.router)
app.include_router(app_keys.files_router)   # Phase 109 D: owner-only app-team downloads (NeetLive app_keys)
from tejas import launch_switches   # Phase 111: one-time launch switches + Super Admin Switches summary (NeetLive flag launch_switches)
app.include_router(launch_switches.router)

from tejas.route_contracts import install_contracts
install_contracts(app)
