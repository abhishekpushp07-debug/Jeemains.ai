import concurrent.futures as cf, httpx, os, re

B = "http://localhost:8001/api"
PUB = os.popen("grep REACT_APP_BACKEND_URL /app/frontend/.env | cut -d= -f2").read().strip()
M = "/app/memory/neetlive/"


def test_burst_live_status_no_503_preview():
    with cf.ThreadPoolExecutor(40) as ex:
        codes = list(ex.map(lambda _: httpx.get(PUB + "/api/live/status", timeout=30).status_code, range(40)))
    assert 503 not in codes and all(c == 200 for c in codes), codes


def test_student_infra_403():
    c = httpx.Client(base_url=PUB + "/api", timeout=20)  # secure cookies need https
    assert c.post("/auth/phone", json={"phone": "6000000933", "pin": "4821"}).status_code == 200
    assert c.get("/admin/infra").status_code == 403


def test_rehearsal_reports_present_and_clean():
    import json
    for n in ["r5_full_1000_after", "r6_chaos_1000_after", "r7_full_2000_after", "r8_storm_2000_after"]:
        assert os.path.exists(M + f"LOAD_P101/{n}.json") and os.path.exists(M + f"LOAD_P101/{n}.md")
        txt = open(M + f"LOAD_P101/{n}.json").read()
        assert json.loads(txt)


def test_capacity_docs_honest():
    s = open(M + "CAPACITY_STATEMENT.md").read()
    t = open(M + "CAPACITY_10M.md").read()
    both = (s + t).lower()
    assert "phase 101" in t.lower()
    assert "measured" in both and "estimate" in both
    assert re.search(r"not (yet )?demonstrated", both)
    for w in ["cdn", "redis", "shard", "autoscal", "sticky", "load-generator|load generator"]:
        assert re.search(w, both), w
    assert "2,000" in s + t or "2000" in s + t
