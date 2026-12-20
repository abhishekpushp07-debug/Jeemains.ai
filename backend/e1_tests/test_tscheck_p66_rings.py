import re
from collections import Counter
import httpx
from pymongo import MongoClient

B = "http://localhost:8001/api"
TEST_RINGS = ["neet-botany-11", "jee-physics-11", "neet-zoology-12"]
db = MongoClient("mongodb://localhost:27017")["test_database"]


def _ring(rid):
    r = httpx.get(f"{B}/stories/ring/{rid}", timeout=30)
    assert r.status_code == 200, r.text[:200]
    return r.json()["slides"]


def _all_ids():
    out = []
    for ex in ("JEE", "NEET"):
        out += [x["id"] for x in httpx.get(f"{B}/stories/rings", params={"exam": ex}, timeout=20).json()["rings"]]
    return out


def test_fourteen_rings_counts():
    ids = _all_ids()
    assert len(ids) == 14
    for rid in ids:
        n = len(_ring(rid))
        assert n == (36 if rid == "neet-zoology-12" else 40), (rid, n)


def test_slide_text_equals_live_card():
    bad = []
    for rid in TEST_RINGS:
        for s in _ring(rid):
            c = db.witcards.find_one({"id": s["card_id"]}, {"_id": 0})
            if c and c.get("alias_of"):
                c = db.witcards.find_one({"id": c["alias_of"]}, {"_id": 0})
            if not c or c.get("hidden"):
                bad.append((rid, s["card_id"], "not live")); continue
            if s["title"] != (c.get("title") or "").strip() or s["text"] != (c.get("gist") or "").strip():
                bad.append((rid, s["card_id"], "text"))
            if s.get("latex") and s["latex"] != (c.get("formula") or "").strip():
                bad.append((rid, s["card_id"], "formula"))
            labs = [a.get("label") for a in c.get("asked_in") or [] if a.get("label")]
            if s.get("asked_in"):
                assert s["asked_in"].replace("Asked in ", "") in labs, (s["card_id"], s["asked_in"], labs)
            elif labs:
                bad.append((rid, s["card_id"], "asked missing"))
            if bool(s.get("beyond_ncert")) != bool(c.get("beyond_ncert")):
                bad.append((rid, s["card_id"], "beyond"))
    assert not bad, bad[:10]


def test_botany_has_asked_and_fact_led_and_formula_svgs():
    b = _ring("neet-botany-11")
    assert any(s.get("asked_in") for s in b) and any(s.get("beyond_ncert") for s in b)
    assert all(s["kind"] == "fact" and not s.get("latex") for s in b)
    assert all(s["kind"] == "fact" for s in _ring("neet-zoology-12"))
    p = _ring("jee-physics-11")
    for s in p[:15]:
        if s.get("latex"):
            assert s.get("svg", {}).get("light", {}).get("url", "").startswith("/api/stories/svg/"), s["id"]
        assert not re.search(r"\\[a-z]+\{", s["title"] + s["text"]), s["id"]


def test_balance_no_chapter_over_25pct():
    for rid in _all_ids():
        sl = _ring(rid)
        top = Counter(s["chapter_id"] for s in sl).most_common(1)[0]
        assert top[1] <= 0.25 * len(sl), (rid, top, len(sl))
