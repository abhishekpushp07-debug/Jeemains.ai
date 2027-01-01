"""Phase 142: chapter-wise Formula API (read-only, $0). The full DB comparison is memory/product/phase142/compare142.py."""
import json
import urllib.request

API = "http://localhost:8001/api"
get = lambda p: json.loads(urllib.request.urlopen(API + p, timeout=30).read())  # noqa: E731


def test_chapters_counts_and_page_agree():
    c = get("/formula/chapters?exam=JEE")["chapters"]
    assert len(c) >= 70 and c["jee-phy-11-laws-of-motion"]["formulas"] > 3
    p = get("/formula/chapter/jee-phy-11-laws-of-motion")
    n = sum(len(t["items"]) for t in p["topics"])
    assert n == c["jee-phy-11-laws-of-motion"]["formulas"] and len(p["facts"]) <= 30  # Phase 143: Zaroori up to 30
    assert all("svg" in x and "\\" not in x["title"] for t in p["topics"] for x in t["items"])  # images, never raw LaTeX in text
    assert all("svg" not in x for x in p["facts"])


def test_neet_subjects_and_cache_headers():
    c = get("/formula/chapters?exam=NEET")["chapters"]
    assert any(k.startswith("neet-bio-") for k in c) and all(k.startswith("neet-") for k in c)
    r = urllib.request.urlopen(API + "/formula/chapter/neet-bio-11-the-living-world", timeout=30)
    assert "public" in r.headers["Cache-Control"] and r.headers["ETag"]


def test_hidden_and_alias_cards_never_listed():
    from pymongo import MongoClient
    db = MongoClient("mongodb://localhost:27017")["test_database"]
    ch = "jee-chem-11-some-basic-concepts-of-chemistry"
    bad = {d["id"] for d in db.witcards.find({"links": ch, "$or": [{"hidden": True}, {"alias_of": {"$exists": True}}]}, {"id": 1})}
    p = get(f"/formula/chapter/{ch}")
    ids = {x["id"] for t in p["topics"] for x in t["items"]} | {x["id"] for x in p["facts"]}
    assert bad and not (ids & bad)


def test_openapi_lists_formula_endpoints():
    spec = get("/openapi.json")
    assert "/api/formula/chapters" in spec["paths"] and "/api/formula/chapter/{chapter_id}" in spec["paths"]
