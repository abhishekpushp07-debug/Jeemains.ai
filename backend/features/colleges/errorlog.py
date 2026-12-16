"""Phase 43c (REQ-1090, JRN-601): college-route errors to a rotated file. No analytics, no personal data.
One line per error answered on /api/colleges/*: time (UTC), method, route (the route template, e.g.
/api/colleges/{cid}/section/{key}), the path (college ids and section keys only), status, error (the message we
answered with, or the exception's type). Never headers, tokens, guest ids, bodies, query strings or IP addresses.
File: backend/logs/college_errors.log, rotated at 512 KB, 5 old files kept (git-ignored)."""
import datetime as dt
import json
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exception_handlers import http_exception_handler, request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import PlainTextResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

LOG = Path(__file__).resolve().parents[2] / "logs" / "college_errors.log"
PREFIX = "/api/colleges"
_log = None


def logger() -> logging.Logger:
    global _log
    if _log is None:
        LOG.parent.mkdir(parents=True, exist_ok=True)
        _log = logging.getLogger("college_errors")
        _log.setLevel(logging.INFO)
        _log.propagate = False
        h = RotatingFileHandler(LOG, maxBytes=512 * 1024, backupCount=5, encoding="utf-8")
        h.setFormatter(logging.Formatter("%(message)s"))
        _log.addHandler(h)
    return _log


def write(request: Request, status: int, error: str) -> None:
    route = getattr(request.scope.get("route"), "path", None) or "?"
    route = route if route.startswith("/api") or route == "?" else "/api" + route  # the router's template, with its /api prefix
    logger().info(json.dumps({"time": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"), "method": request.method, "route": route,
                              "path": request.url.path[:200], "status": status, "error": str(error)[:300]}, ensure_ascii=False))


def install(app: FastAPI) -> None:
    @app.exception_handler(StarletteHTTPException)
    async def _http(request: Request, exc: StarletteHTTPException):
        if request.url.path.startswith(PREFIX):
            write(request, exc.status_code, exc.detail)
        return await http_exception_handler(request, exc)

    @app.exception_handler(RequestValidationError)
    async def _invalid(request: Request, exc: RequestValidationError):
        if request.url.path.startswith(PREFIX):
            write(request, 422, "; ".join(f"{'.'.join(str(x) for x in e.get('loc', []))}: {e.get('msg')}" for e in exc.errors())[:300])
        return await request_validation_exception_handler(request, exc)

    @app.exception_handler(Exception)
    async def _crash(request: Request, exc: Exception):
        if request.url.path.startswith(PREFIX):
            write(request, 500, type(exc).__name__)
        return PlainTextResponse("Internal Server Error", status_code=500)  # the server's usual answer, for every route
