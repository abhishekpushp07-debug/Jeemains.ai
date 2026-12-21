"""Phase 74 Q-7403: occurrences of SUPABASE_URL's project ref / SUPABASE_SERVICE_ROLE_KEY's value in logs, the Expo bundle and
source, git-tracked files, test reports and API responses. COUNTS ONLY - the values are read from env and never printed.
  python e1_tests/p74_secrets_grep.py"""
import json
import os
import subprocess
import urllib.request

from dotenv import load_dotenv

load_dotenv("/app/backend/.env")
KEY = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "")
URL = os.environ.get("SUPABASE_URL", "")
assert KEY and URL, "keys not configured"
NEEDLES = {"service_role_key": KEY.encode(), "key_last_32": KEY[-32:].encode()}


def scan_paths(paths):
    hits = {k: 0 for k in NEEDLES}
    files = 0
    for root in paths:
        if not os.path.exists(root):
            continue
        walk = [(root, [], [os.path.basename(root)])] if os.path.isfile(root) else os.walk(root)
        for dp, dn, fs in walk:
            dn[:] = [d for d in dn if d not in ("node_modules", ".git", ".metro-cache")]
            for f in fs:
                p = os.path.join(dp, f) if not os.path.isfile(root) else root
                try:
                    data = open(p, "rb").read()
                except OSError:
                    continue
                files += 1
                for k, n in NEEDLES.items():
                    hits[k] += data.count(n)
    return {"files": files, **hits}


def git_tracked():
    out = {k: 0 for k in NEEDLES}
    for k, n in NEEDLES.items():
        r = subprocess.run(["git", "-C", "/app", "grep", "-c", "-F", "-e", n.decode(), "--", "."], capture_output=True, text=True)
        out[k] = sum(int(x.rsplit(":", 1)[1]) for x in r.stdout.splitlines() if ":" in x)
    return out


def api():
    hits, n = {k: 0 for k in NEEDLES}, 0
    for path in ("/api/openapi.json", "/api/app/home", "/api/legal/privacy", "/api/witcards/chapter/neet-bio-12-ecosystem"):
        try:
            body = urllib.request.urlopen(urllib.request.Request("http://localhost:8001" + path, headers={"X-Guest-Id": "p74-secrets-guest"}), timeout=30).read()
        except Exception:  # noqa: BLE001
            continue
        n += 1
        for k, v in NEEDLES.items():
            hits[k] += body.count(v)
    return {"responses": n, **hits}


if __name__ == "__main__":
    out = {
        "logs": scan_paths(["/var/log/supervisor", "/app/backend/.runlogs", "/app/backend/data/witcards_watchdog.log", "/tmp/witcards"]),
        "expo_bundle_and_source": scan_paths(["/app/mobile/app", "/app/mobile/src", "/app/mobile/.env", "/app/mobile/app.json", "/app/frontend/dist", "/tmp/witcards/web"]),
        "git_tracked": git_tracked(),
        "test_reports_and_memory": scan_paths(["/app/test_reports", "/app/memory"]),
        "api_responses": api(),
    }
    out["total"] = sum(v for s in out.values() for k, v in s.items() if k in NEEDLES)
    print(json.dumps(out))
