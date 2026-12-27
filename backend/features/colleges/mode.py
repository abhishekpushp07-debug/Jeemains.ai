"""Phase 43c (REQ-1084, Q-431): preview vs production, and test-marked colleges.

How the app tells them apart (no new secret): the preview pod runs its own MongoDB, so backend/.env's MONGO_URL points at
localhost; the deployed app gets the platform's managed database (its MONGO_URL host is not localhost). (Checked
14 Dec 2026: the backend process's own environment has no other preview marker; `preview_endpoint` exists only in the
agent's tool shell, not in the app.) Second guard: the production database never holds a test college at all, because
the release bundle leaves them out (Q-431) and the loader refuses a bundle that has one. COLLEGES_MODE=production|preview (an optional plain setting, not a secret)
overrides it, for tests and for a deploy dry-run against a local scratch database. GET /api/health/colleges shows the
mode the server decided, so the owner can confirm it after Deploy.

Test-marked = the fixtures test-engineering, test-medical, test-max, test-v3 (any id starting "test-"). They stay in the
preview (never deleted); production answers 404 for them, drops them from the index, and the release export leaves them out."""
import os
import re
from urllib.parse import urlparse

from core import config  # loads backend/.env (MONGO_URL)

LOCAL = {"localhost", "127.0.0.1", "::1", "0.0.0.0", "mongo", "mongodb"}
TEST = re.compile(r"^test-")


def mode() -> str:
    m = (os.environ.get("COLLEGES_MODE") or "").strip().lower()
    if m in ("production", "preview"):
        return m
    host = (urlparse(config.MONGO_URL).hostname or "").lower()
    # P118 incident: a Unix-socket URL (mongodb://%2Ftmp%2Fmongodb-27017.sock) is this machine too, never "production".
    local = host in LOCAL or host.endswith(".sock") or host.startswith(("%2f", "/"))
    return "preview" if local else "production"


def production() -> bool:
    return mode() == "production"


def dev_routes() -> bool:
    """Pre-deploy (root): DEV_ROUTES=1 (put on the preview's [program:backend] by the watchdog) counts only off production,
    so a stray DEV_ROUTES in a deployed environment still opens nothing."""
    return os.environ.get("DEV_ROUTES") == "1" and not production()


def is_test(cid: str | None) -> bool:
    return bool(TEST.match(cid or ""))


def hidden(cid: str | None) -> bool:
    """True when this college must not be served here (a test college on a production server)."""
    return is_test(cid) and production()
