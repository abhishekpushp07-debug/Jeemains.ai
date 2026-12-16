"""Phase 43b pocket e (REQ-1074, JRN-590): rollback + re-import proof on IIT Bombay, in the preview DB.
1. the pilot page now (A) is saved;  2. rollback one version: every section goes live one version back; rollback --to 0: the plain page must
equal the page before 43b (proof/before_43b.jsonl.gz) EXACTLY;  3. re-import (pocket engineering_top200 3, no QA): the page must
equal A again (only the sections' own version numbers / dates may move up), and every version is still listed.
Prints numbers; writes rollback_43b.json.   cd /app/backend && python3 /app/memory/product/phase43b/proof/rollback_43b.py"""
import asyncio, gzip, json, subprocess, sys, urllib.request
from pathlib import Path
sys.path.insert(0, "/app/backend")
API = "http://localhost:8001/api/colleges/iit-bombay"
HERE = Path(__file__).parent
get = lambda: json.loads(urllib.request.urlopen(API, timeout=60).read())
before = next(json.loads(l)["body"] for l in gzip.open(HERE / "before_43b.jsonl.gz", "rt") if json.loads(l).get("id") == "iit-bombay")
VOLATILE = ("version", "updated", "last_updated")


def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if k not in VOLATILE}
    return [strip(x) for x in o] if isinstance(o, list) else o


def _db():
    import os
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv("/app/backend/.env")
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def live_versions():
    return {s["story"]: s["version"] for s in _db()["college_stories"].find({"college_id": "iit-bombay", "live": True}, {"_id": 0, "story": 1, "version": 1})}


def versions():
    import os
    from dotenv import load_dotenv
    from pymongo import MongoClient
    load_dotenv("/app/backend/.env")
    db = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    out = {}
    for s in db["college_stories"].find({"college_id": "iit-bombay"}, {"_id": 0, "story": 1, "version": 1}).sort([("story", 1), ("version", 1)]):
        out.setdefault(s["story"], []).append(s["version"])
    return out


def main():
    out = {}
    a = json.loads((HERE / "after_import_iitb.json").read_text())  # the pilot page, saved right after the pocket c import
    out["pilot_page_is_live_now"] = get() == a
    out["versions_before"] = versions()
    before_live = live_versions()
    rb = lambda *x: subprocess.run([sys.executable, "-m", "features.colleges.importer", "--rollback", "iit-bombay", *x], cwd="/app/backend", capture_output=True, text=True)
    r = rb()  # one version back: the previous live version (the first pilot import) exactly
    out["rollback_one_exit"] = r.returncode
    lv = live_versions()
    out["after_rollback_one_each_section_one_version_back"] = all(lv.get(k) == v - 1 or (v == 1 and k not in lv) for k, v in before_live.items())
    r = rb("--to", "0")  # back to before 43b: the earlier (v1) sections show again; nothing is deleted
    out["rollback_to0_exit"], out["rollback_tail"] = r.returncode, r.stdout.strip().splitlines()[-12:]
    b = get()
    out["after_rollback_equals_before_43b"] = b == before
    if b != before:
        out["diff_keys"] = [s["key"] for s, o in zip(b.get("stories", []), before.get("stories", [])) if s != o] + [k for k in b if k != "stories" and b[k] != before.get(k)]
    r = subprocess.run([sys.executable, "-m", "features.colleges.pocket", "engineering_top200", "3", "--no-qa"], cwd="/app/backend", capture_output=True, text=True)
    out["reimport_exit"] = r.returncode
    c = get()
    out["after_reimport_equals_pilot"] = strip(c) == strip(a)
    out["after_reimport_exact"] = c == a
    out["versions_after"] = versions()
    out["all_versions_kept"] = all(set(v) <= set(out["versions_after"].get(k, [])) for k, v in out["versions_before"].items())
    (HERE / "rollback_43b.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("versions") and k != "rollback_tail"}))
    return 0 if out["after_rollback_equals_before_43b"] and out["after_rollback_one_each_section_one_version_back"] and out["after_reimport_equals_pilot"] and out["all_versions_kept"] else 1


if __name__ == "__main__":
    sys.exit(main())
