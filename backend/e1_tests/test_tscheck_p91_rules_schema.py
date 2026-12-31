import httpx, jsonschema
from p91_helpers import B, CH_P, CH_C, pack

def test_rules_cover_core_rules():
    r = httpx.get(f"{B}/rules"); assert r.status_code == 200
    d = r.json(); t = d["text"].lower()
    assert d["rules_version"] == "1.0.1" and d["supported"] == {"1.0.0": 4, "1.0.1": 5}
    for kw in ["5×5" if "5×5" in d["text"] else "5x5", "lives", "stuck", "rescue", "ice", "1,000" if "1,000" in t else "1000", "l31", "ceiling"]:
        assert kw.lower() in t, kw
    assert "1.0.0" in d["text"]

def test_schema_validates_all_sets_and_packs():
    sc = httpx.get(f"{B}/schema").json()["schema"]
    v = jsonschema.Draft202012Validator(sc) if "2020" in sc.get("$schema", "") else jsonschema.Draft7Validator(sc)
    n = 0
    for ch in (CH_P, CH_C):
        cur = None
        while True:
            d = httpx.get(f"{B}/sets", params={"chapter": ch, "limit": 10, **({"cursor": cur} if cur else {})}).json()
            for x in d["items"]:
                assert not list(v.iter_errors(x)), x["set_id"]; n += 1
            if not (cur := d.get("next_cursor")): break
        for x in pack(ch)["sets"]:
            errs = list(v.iter_errors(x)); assert not errs, (x["set_id"], str(errs[0])[:200])
    # P91 pilot had 76 sets in these two chapters; later JEE content releases grew them (counts follow match_v1_chapters)
    from pymongo import MongoClient
    import os
    m = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[os.environ.get("DB_NAME", "test_database")]
    assert n == sum(m.match_v1_chapters.find_one({"chapter_id": ch})["set_count"] for ch in (CH_P, CH_C)) >= 76
