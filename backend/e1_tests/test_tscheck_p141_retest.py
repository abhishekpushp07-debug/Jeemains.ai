"""Phase 141 retest: beyond_ncert source format (all NEET subjects), nichrome fixes, NMC scope sweep (read-only)."""
import re

import httpx

BASE = "http://localhost:8001/api"
API = f"{BASE}/match/v1"
OFF = ["millikan", "meissner", "λn", "fe(co)", "dulong", "petit", "lc oscillation"]


def _chapters(subjects=("Physics", "Chemistry", "Botany", "Zoology")):
    r = httpx.get(f"{API}/catalog", timeout=30)
    neet = next(e for e in r.json()["exams"] if e["exam"] == "NEET")
    return [c["chapter_id"] for s in neet["subjects"] if s["subject"] in subjects for c in s["chapters"]]


def _sets(ch):
    out, cur = [], None
    while True:
        p = {"chapter": ch, "limit": 100, **({"cursor": cur} if cur else {})}
        r = httpx.get(f"{API}/sets", params=p, timeout=60)
        assert r.status_code == 200, (ch, r.status_code)
        d = r.json()
        out += d["items"]
        cur = d.get("next_cursor")
        if not cur:
            return out


ALL = {}


def _all():
    if not ALL:
        for ch in _chapters():
            ALL[ch] = _sets(ch)
    return ALL


def test_beyond_ncert_source_nmc_format():
    bad, n = [], 0
    for ch, sets in _all().items():
        for s in sets:
            b = s.get("beyond_ncert")
            if not b:
                continue
            n += 1
            src = (b.get("source") or "").strip()
            if (not re.match(r"^NMC NEET 2026 syllabus · \S", src)
                    or re.search(r"standard|textbook|past paper|JEE", src, re.I)):
                bad.append((s["set_id"], src))
    print("beyond_ncert checked:", n)
    assert n > 0
    assert bad == [], f"{len(bad)}/{n} bad, e.g. {bad[:15]}"


def test_nichrome_set_and_card():
    sets = _sets("neet-phy-12-current-electricity")
    s = next(x for x in sets if x["set_id"] == "mf-neetw-wc-phy12-ce-v3-037")
    tiles = [f["text"] for f in s["fact_pool"]]
    assert not any("use: standard resistors" in t.lower() for t in tiles), tiles
    assert any("resistivity: relatively high" in t.lower() for t in tiles), tiles
    cards = httpx.get(f"{BASE}/witcards/chapter/jee-phy-12-current-electricity", timeout=30).json()["cards"]
    c = next(x for x in cards if x["id"] == "wc-phy12-ce-v3-037")
    core = c["core"].lower()
    assert re.search(r"manganin and constantan.*standard resistors", core), core
    assert re.search(r"nichrome.*heating elements", core), core


def test_no_off_syllabus_anchors():
    bad = []
    for ch, sets in _all().items():
        for s in sets:
            a = s["anchor"]["text"].lower()
            if any(k in a for k in OFF) or re.search(r"\br\s*=\s*λ\s*n\b", a):
                bad.append((s["set_id"], s["anchor"]["text"]))
    assert bad == [], bad[:20]
