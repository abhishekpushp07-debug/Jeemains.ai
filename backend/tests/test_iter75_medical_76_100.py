# Iter75: Phase 54 medical 76-100 + held sweep: index, new pages, NMC seats, cut-off deep links, NEET/JEE search, photo city, engineering
import os, json, re, subprocess, random
import requests, pytest
from dotenv import load_dotenv
import pytest
from features.colleges.photos import OFF as PHOTOS_OFF  # Phase 55: college photos off (owner order)
import pytest
load_dotenv('/app/mobile/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
NEW4 = ["m-g-m-medical-college-indore", "r-n-t-medical-college-udaipur", "kasturba-medical-college-manipal",
        "chettinad-academy-of-research-and-education-kelambakkam-chen"]


def get(p, **kw):
    r = requests.get(f"{BASE}{p}", timeout=60, **kw)
    assert r.status_code == 200, (p, r.status_code, r.text[:200])
    return r.json()


@pytest.fixture(scope="module")
def med():
    return get("/api/colleges/index?stream=medical")["colleges"]


# Index: 90 live with list_pos 1-100, ESIC Hyderabad held
def test_index_90_live(med):
    live = [r for r in med if r["has_content"] and not r["id"].startswith("test-")]
    assert len(live) == 90
    assert all(1 <= r["list_pos"] <= 100 for r in live)
    assert len({r["list_pos"] for r in live}) == 90
    h = {r["id"]: r for r in med}["esic-medical-college-hyderbad"]
    assert h["has_content"] is False
    for cid in ["kasturba-medical-college-manipal", "medical-college-kolkata", "l-l-r-m-medical-college-meerut"] + NEW4:
        assert {r["id"]: r for r in med}[cid]["has_content"], cid


# New pages: Updates, Hostel/Campus life representative, NMC seats
@pytest.mark.parametrize("cid", NEW4)
def test_new_page_sections(cid):
    d = get(f"/api/colleges/{cid}")
    pub = {s["key"]: s for s in d["stories"] if s["status"] == "published"}
    for k in ("updates", "hostel_life", "admission", "courses") + (() if PHOTOS_OFF else ("campus_life",)):
        assert k in pub, (cid, k)
    if PHOTOS_OFF:  # Phase 55: life sections keep facts + fixed cards, no photo tabs
        assert not any(t.get("kind") == "photo" for k in ("hostel_life", "campus_life") if k in pub for t in pub[k]["data"]["lead"])
        return
    for k in ("hostel_life", "campus_life"):
        caps = [t.get("caption") for t in pub[k]["data"]["lead"] if t.get("kind") == "photo"]
        assert caps and all("representative image" in (c or "").lower() for c in caps), (cid, k, caps)
        for t in pub[k]["data"]["lead"]:
            if t.get("kind") == "photo":
                assert t["pic"]["kind"] == "representative"


@pytest.mark.parametrize("cid,seats", [("m-g-m-medical-college-indore", 250), ("r-n-t-medical-college-udaipur", 250)])
def test_nmc_seats(cid, seats):
    s = get(f"/api/colleges/{cid}/section/courses")
    assert s.get("from") == "official"
    h = s["data"]["lead"][0]["headline"]
    assert f"{seats:,} MBBS seats for 2026–27" in h, h


# Admission chips deep-link into Rank with same numbers
@pytest.mark.parametrize("cid", ["m-g-m-medical-college-indore", "medical-college-kolkata"])
def test_cutoff_links_match_rank(cid):
    d = get(f"/api/colleges/{cid}")
    adm = next(s for s in d["stories"] if s["key"] == "admission")["data"]["lead"]
    n = 0
    for t in adm:
        for c in (t.get("visual") or {}).get("items", []):
            ln = c["link"]
            cut = get("/api/rank/neet/cutoff", params={"id": ln["id"]})
            rows = {(q["quota"], r["category"]): r["cells"] for q in cut["quotas"] for r in q["rows"]}
            assert rows[(ln["quota"], ln["category"])][ln["round"]]["close"] == ln["close"] == int(c["value"].replace(",", ""))
            n += 1
    assert n >= 5


def _rank(rows, queries, path):
    open(path, "w").write(json.dumps(rows))
    js = f"""import fs from "fs"; const {{ rank }} = await import("/app/frontend/src/colleges/search.ts");
const rows = JSON.parse(fs.readFileSync("{path}"));
console.log(JSON.stringify(Object.fromEntries({json.dumps(queries)}.map((q) => [q, rank(rows, q).slice(0,3).map((c) => c.id)]))));"""
    out = subprocess.run(["node", "--experimental-strip-types", "--input-type=module", "-e", js], capture_output=True, text=True, timeout=60)
    return json.loads(out.stdout.strip().splitlines()[-1])


# NEET search multi-word
def test_neet_search(med):
    exp = {"MGM Indore": "m-g-m-medical-college-indore", "RNT Udaipur": "r-n-t-medical-college-udaipur",
           "LLRM Meerut": "l-l-r-m-medical-college-meerut", "KMC Manipal": "kasturba-medical-college-manipal",
           "Chettinad Chennai": "chettinad-academy-of-research-and-education-kelambakkam-chen",
           "ESIC Faridabad": "esic-medical-college-faridabad", "Medical College Kolkata": "medical-college-kolkata",
           "GMCH Chandigarh": "govt-medical-college-and-hospital-chandigarh", "BJ Ahmedabad": "b-j-medical-college-ahmadabad",
           "KMC Mangalore": "kasturba-medical-college-mangalore-mangaluru"}
    got = _rank(med, list(exp), "/tmp/iter75_med.json")
    print(got)
    bad = {q: got[q] for q, v in exp.items() if got[q][:1] != [v]}
    assert not bad, bad


# JEE search unchanged
def test_jee_search():
    eng = get("/api/colleges/index?stream=engineering")["colleges"]
    got = _rank(eng, ["vit", "IIT Bombay"], "/tmp/iter75_eng.json")
    print(got)
    assert got["vit"][0] == "vellore-institute-of-technology-vellore"
    assert "bombay" in got["IIT Bombay"][0]


# Photos: 6 random new colleges, no caption naming another city
def test_photos_no_other_city(med):
    from features.colleges.research import gazetteer as g
    new = [r for r in med if r["has_content"] and (r.get("list_pos") or 0) >= 76] + \
          [r for r in med if r["id"] in ("kasturba-medical-college-manipal", "medical-college-kolkata",
                                          "chettinad-academy-of-research-and-education-kelambakkam-chen")]
    random.seed(75)
    pick = random.sample(new, 6) + [r for r in new if r["id"] in NEW4]
    checked = 0
    for c in pick:
        r = requests.get(f"{BASE}/api/colleges/{c['id']}/section/campus", timeout=60)
        if r.status_code != 200:
            continue
        d = r.json().get("data") or {}
        for t in (d.get("lead") or []) + (d.get("tabs") or []):
            cap = " ".join(str(t.get(k) or "") for k in ("title", "headline", "caption"))
            other = g.places_in(cap) - set(g.own_names(c["city"])) - g.places_in(f"{c['name']} {c['short']}")
            print(c["id"], "|", cap[:100], "|", other)
            assert not other, (c["id"], cap, other)
            checked += 1
    print("checked captions", checked)


# Engineering page unchanged
def test_iit_bombay_page():
    eng = get("/api/colleges/index?stream=engineering")["colleges"]
    ib = next(r for r in eng if "bombay" in r["id"] and r["id"].startswith("iit"))
    d = get(f"/api/colleges/{ib['id']}")
    pub = [s["key"] for s in d["stories"] if s["status"] == "published"]
    print(ib["id"], pub)
    assert d["stream"] != "medical" and len(pub) >= 6
