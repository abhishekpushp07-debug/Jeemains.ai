# Phase 4 (NeetLive G0) evidence verification: ledger, before-pictures, speed baseline, fix list, safety
import csv, json, os, re, subprocess
from collections import Counter
import pytest

MEM = "/app/memory/neetlive"
LEDGER = f"{MEM}/suite_ledger.csv"
BP = f"{MEM}/before_pictures"


def rows():
    with open(LEDGER, newline="") as f:
        return list(csv.DictReader(f))


# Ledger
def test_ledger_row_count():
    assert len(rows()) == 614


def test_phase4_rows_complete():
    p4 = [r for r in rows() if r["phase"] == "phase4"]
    assert len(p4) == 258
    for r in p4:
        assert r["status"] in ("PASS", "FAIL", "SKIP"), r["suite"]
        assert r["class"].strip() and r["reason"].strip(), r["suite"]


def test_every_fail_has_class():
    bad = [r["suite"] for r in rows() if r["status"] == "FAIL" and not r["class"].strip()]
    assert not bad


def test_totals_match_gates():
    c = Counter(r["status"] for r in rows())
    print(dict(c))
    assert c == Counter({"SKIP": 258, "PASS": 227, "FAIL": 103, "OBSOLETE": 26})
    p4 = Counter((r["status"], r["class"]) for r in rows() if r["phase"] == "phase4")
    print(dict(p4))
    assert p4[("FAIL", "defect")] == 2
    assert p4[("FAIL", "environment")] == 14
    assert p4[("FAIL", "harness")] == 14
    assert p4[("FAIL", "needs content")] == 8
    assert p4[("PASS", "none")] == 59
    assert p4[("SKIP", "harness")] == 161


def test_no_duplicate_suites():
    s = [r["suite"] for r in rows()]
    d = [k for k, v in Counter(s).items() if v > 1]
    print("dups", d[:5])
    assert not d


def test_phase4_logs_exist():
    missing = [r["log"] for r in rows() if r["phase"] == "phase4" and r["status"] != "SKIP"
               and r["log"] and not os.path.exists(r["log"])]
    assert not missing, missing[:5]


# Before pictures
def test_before_pictures():
    jpgs = [f for f in os.listdir(BP) if f.endswith(".jpg")]
    assert len(jpgs) == 166
    assert os.path.exists(f"{BP}/a11y_baseline.csv")
    with open(f"{BP}/index.csv", newline="") as f:
        idx = list(csv.DictReader(f))
    print("index cols", list(idx[0].keys()), "rows", len(idx))
    pathcol = next(k for k in idx[0] if "path" in k or "file" in k)
    for r in idx:
        p = r[pathcol]
        p = p if os.path.isabs(p) else os.path.join(BP, os.path.basename(p))
        assert os.path.exists(p) and os.path.getsize(p) > 0, p
    names = " ".join(jpgs)
    for i in range(1, 16):
        for w in ("390", "1440"):
            assert re.search(rf"sa_{i:02d}[^ ]*{w}", names), f"sa_{i:02d} {w}"
    for i in range(1, 13):
        for w in ("390", "1440"):
            assert re.search(rf"matched_{i:02d}[^ ]*{w}", names), f"matched_{i:02d} {w}"
    empties = [r for r in idx if r.get("empty_state_note", "").strip()]
    print("empty-state rows", len(empties))
    assert empties


# Speed baseline
def test_speed_baseline():
    t = open(f"{MEM}/SPEED_BASELINE.md").read()
    assert "PREVIEW BASELINE" in t
    api = json.load(open("/root/p2/speed_api.json"))
    page = json.load(open("/root/p2/speed_page.json"))
    print("api type", type(api).__name__, str(api)[:300])
    print("page", str(page)[:300])
    assert re.search(r"gzip", t, re.I)


# Fix list
def test_fix_list():
    t = open(f"{MEM}/FIX_LIST.md").read()
    for k in ("C1", "C2", "C3", "L1", "L2", "L3", "L4", "L5", "C4", "Phase 43", "Phase 39"):
        assert k in t, k
    for ref in ("rate_limits.py:27", "content.py:177", "attempts.py:650"):
        assert ref in t, ref


# Safety
def test_git_clean():
    out = subprocess.run(["git", "status", "--porcelain", "backend/tejas", "backend/server.py", "frontend/src"],
                         cwd="/app", capture_output=True, text=True).stdout
    assert out.strip() == ""


def test_env_blank():
    env = dict(l.strip().split("=", 1) for l in open("/app/backend/.env") if "=" in l)
    for k in ("JEELIVE_APP_API", "JEELIVE_SITE_URL", "RAPID_FIRE_RETURN_URLS"):
        assert env.get(k, "").strip().strip('"') == "", k
    assert "tribeapp" not in open("/app/frontend/public/index.html").read()


def test_health():
    import requests
    base = [l.split("=", 1)[1].strip() for l in open("/app/frontend/.env") if l.startswith("REACT_APP_BACKEND_URL")][0]
    assert requests.get(f"{base}/api/health", timeout=20).status_code == 200
