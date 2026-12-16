"""Phase 54: medical 76-100 + held sweep + summary (read-only)."""
import re
import httpx
import pytest

B = "http://localhost:8001/api"
SUM = "/app/memory/product/colleges_program/medical_100_summary.md"
UNHELD = ["kasturba-medical-college-manipal", "medical-college-kolkata",
          "chettinad-academy-of-research-and-education-kelambakkam-chen"]
SAMPLE = ["sardar-patel-medical-college-bikaner", "thanjavur-medical-coll",
          "govt-institute-of-medcial-sciences-greater-noida", "pt-b-d-sharma-pgims-rohtak",
          "m-g-m-medical-college-indore"] + UNHELD
HELD = ["esic-medical-college-hyderbad", "kalinga-institute-of-industrial-technology",
        "post-graduate-institute-of-medical-education-and-research-ch"]


def get(cid):
    r = httpx.get(f"{B}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    return r.json()


def idx():
    return httpx.get(f"{B}/colleges/index", params={"stream": "medical"}, timeout=30).json()["colleges"]


def test_summary_100_positions():
    t = open(SUM).read()
    rows = re.findall(r"^\| (\d+) \| (\S+) \| (live|\*\*held\*\*)", t, re.M)
    assert sorted(int(r[0]) for r in rows) == list(range(1, 101))
    live = [r for r in rows if r[2] == "live"]
    assert len(live) == 90 and len(live) >= 80
    assert "$1.79" in t
    m = re.search(r"\*\*\$([\d.]+)\*\*", t)
    assert m and float(m.group(1)) <= 5


def test_batch_76_100_index():
    c = {x["id"]: x for x in idx()}
    batch = [x for x in c.values() if x.get("list_pos") and 76 <= x["list_pos"] <= 100]
    assert len(batch) == 25
    assert sum(1 for x in batch if x["has_content"]) == 24
    for h in HELD:
        assert c[h]["has_content"] is False, h
    for u in UNHELD:
        assert c[u]["has_content"] is True, u


@pytest.mark.parametrize("cid", UNHELD)
def test_unheld_official_sources(cid):
    d = get(cid)
    assert d.get("sources"), cid
    pub = {s["key"] for s in d.get("stories", []) if s.get("status") == "published"}
    assert len(pub) >= 6, (cid, pub)


@pytest.mark.parametrize("cid", SAMPLE)
def test_cutoffs_match_rank(cid):
    d = get(cid)
    adm = (d.get("medical") or {}).get("admission")
    assert adm, cid
    cu = httpx.get(f"{B}/rank/neet/cutoff", params={"id": adm["institute"]["id"], "course": "MBBS"}, timeout=30)
    assert cu.status_code == 200
    rk = {(q["quota"], r["category"]): r["cells"] for q in cu.json()["quotas"] for r in q["rows"]}
    n = 0
    for q in adm.get("quotas", []):
        for row in q["rows"]:
            for k, c in row["cells"].items():
                assert rk[(q["quota"], row["category"])][k]["close"] == c["close"], cid
                n += 1
    assert n >= 2, (cid, n)


def test_no_empty_brackets_in_captions():
    import json
    for cid in SAMPLE:
        assert "()" not in json.dumps(get(cid)), cid
