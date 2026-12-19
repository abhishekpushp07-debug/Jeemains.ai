"""Root (iteration 96): every content lane runs under the watchdog. A lane calls require() first; launched any other way it refuses to
start (exit 3, nothing spent) and says how to launch it supervised."""
import os
import sys

LAUNCH = "cd /app/backend && nohup python3 -m features.witcards.engine.watchdog <name> -- <lane command ...> > .runlogs/<name>.log 2>&1 &"


def _cmdline(pid: int) -> str:
    try:
        return open(f"/proc/{pid}/cmdline", "rb").read().replace(b"\0", b" ").decode(errors="ignore")
    except OSError:
        return ""


def supervised() -> bool:
    """True only when our parent process is a running features.witcards.engine.watchdog (no env flag can fake it)."""
    return "features.witcards.engine.watchdog" in _cmdline(os.getppid())  # the parent itself must be a live watchdog


FLAG = "WC_CONTENT_LANES_PREVIEW"  # root (iteration 98): preview-only, OFF by default; set ONLY by the preview supervisor programs


def preview_on() -> bool:
    return os.environ.get(FLAG) == "1"


def require_preview(what: str):
    """Content lanes and paid content calls run only where the preview-only flag is explicitly on. It is never in backend/.env
    (which deploys), so a deployed build can neither spend nor write Wit Cards content."""
    if not preview_on():
        sys.stderr.write(f"REFUSED: {what} needs {FLAG}=1 (preview-only flag, off by default; never set in production)\n")
        raise SystemExit(3)


def require(lane: str):
    require_preview(f"lane '{lane}'")
    if os.environ.get("WC_ALLOW_UNSUPERVISED") == "tests":  # pytest imports lane helpers; it never runs a lane
        return
    if not supervised():
        sys.stderr.write(f"REFUSED: lane '{lane}' is not running under the watchdog. Launch it with:\n  {LAUNCH}\n")
        sys.exit(3)
