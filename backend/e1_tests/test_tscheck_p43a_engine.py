"""Phase 43a: free-facts engine artifacts (dry runs) + API regression. Read-only."""
import json, glob, os, subprocess, re
import httpx

B = "/app/backend"
D = f"{B}/data/colleges/drafts"
P = "/app/memory/product/phase43a/proof"
API = "http://localhost:8001/api"


def J(p):
    return json.load(open(p))


def walk(o):
    if isinstance(o, dict):
        yield o
        for v in o.values():
            yield from walk(v)
    elif isinstance(o, list):
        for v in o:
            yield from walk(v)


def sec(d, key):
    return next((s for s in d["sections"] if s["key"] == key), None)


def test_jrn571_lists():
    out = subprocess.run(["python", "-m", "features.colleges.lists", "validate"], cwd=B,
                         capture_output=True, text=True, timeout=180).stdout
    assert out.count("validator: OK") == 2, out
    L = J(f"{B}/data/colleges/lists/engineering_top200.json")["colleges"]
    by = {c["pos"]: c for c in L}
    assert by[9]["id"] == "nit-trichy" and by[11]["id"] == "bits-pilani" and by[30]["id"] == "dtu-delhi"
    nm = [c for c in L if c["match"] == "needs match"]
    assert len(nm) == 14
    for c in nm:
        assert any(k in c and c[k] for k in ("reason", "evidence", "note")), c
    ids = {}
    for f in glob.glob(f"{B}/data/colleges/lists/*_top200.json"):
        for c in J(f)["colleges"]:
            if c.get("id"):
                key = (c["name"], c["city"])
                assert ids.setdefault(c["id"], key) == key, (c["id"], ids[c["id"]], key)


def test_jrn572_iitb():
    d = J(f"{D}/engineering_top200_3_iit-bombay.json")
    rk = sec(d, "rankings")
    rows = [r for r in walk(rk) if "rank" in r and "year" in r]
    years = {r["year"] for r in rows}
    cats = {r["type"] for r in rows}
    assert {2023, 2024, 2025} <= years and len(cats) >= 2, (years, cats)
    txt = json.dumps(d)
    assert "iitb.ac.in" in txt
    assert re.search(r"7[34]%|74", json.dumps(sec(d, "placements")))
    for s in d["sections"]:
        for t in s["tabs"]:
            assert t.get("sources") or t.get("picture", {}).get("source"), (s["key"], t.get("title"))
    al = [t for t in sec(d, "about")["tabs"] if t.get("title") == "Famous alumni"][0]
    assert 1 <= len(al["rows"]) <= 6 and al["sources"]
    m = J(f"{P}/pocket_meter_43a.json")
    assert '"without_source": 0' in json.dumps(m) or "unsourced" in json.dumps(m)
    for line in open(f"{D}/cost_ledger.jsonl"):
        r = json.loads(line)
        assert r.get("ai_calls", 0) == 0 and r.get("usd", 0) == 0


def test_jrn573_aiims():
    d = J(f"{D}/medical_top200_1_aiims-delhi-new-delhi.json")
    adm = sec(d, "admission")["tabs"]
    osq = adm[0]["rows"]
    obc = [r for r in osq if r["label"] == "OBC"][0]
    assert obc["value"] == 206
    pwd = [r for t in adm for r in t["rows"] if r["label"] == "OBC-PwD"]
    assert pwd and pwd[0]["value"] == 31622
    fees = json.dumps(sec(d, "fees"))
    assert "Not available" in fees and "aiims.edu" in fees
    for t in adm:
        assert t["sources"]


def test_jrn574_photos():
    d = J(f"{D}/engineering_top200_1_iit-madras.json")
    ph = [t for t in sec(d, "campus")["tabs"] if t["kind"] == "photo"]
    assert len(ph) <= 4
    caps = [t["caption"] for t in ph]
    assert sum("research park" in c.lower() for c in caps) <= 1
    assert len(set(caps)) == len(caps)
    for t in ph:
        assert t["picture"]["license"] and t["picture"]["credit"]
    v = J(f"{D}/engineering_top200_16_vellore-institute-of-technology-vellore.json")
    vt = json.dumps(sec(v, "campus"))
    assert "Bhopal" not in vt and "Chennai" not in vt and "Amaravati" not in vt


def test_jrn577_575_thin_and_held():
    d = J(f"{D}/engineering_top200_160_dr-d-y-patil-institute-of-technology-pune.json")
    for s in d["sections"]:
        assert s["tabs"], s["key"]
        assert "coming soon" not in json.dumps(s).lower()
    r = json.load(open(f"{D}/engineering_top200_16_vellore-institute-of-technology-vellore_report.json"))
    assert "type unknown" in json.dumps(r)


def test_jrn578_batch():
    b = J(f"{D}/batch_engineering_top200_1-25_dry.json")
    rows = b["rows"]
    assert len(rows) == 25 and len({r["pos"] for r in rows}) == 25
    assert all(r["usd"] == 0 and r["ai_calls"] == 0 for r in rows)
    assert any(r["status"] == "held" for r in rows)
    assert b["resumed_at"] == [5] and b["totals"]["failed"] == 0


def test_jrn579_580_scratch():
    s = J(f"{P}/scratch_43a.json")
    j = s["jrn579"]
    assert j["stories"]["courses"].startswith("kept") and j["stories"]["fees"].startswith("kept")
    t = json.dumps(s)
    assert "\"after_rollback_equals_before\": true" in t
    assert "refused" in t


def test_jrn582_api():
    with httpx.Client(timeout=60) as c:
        assert c.get(f"{API}/openapi.json").status_code == 200
