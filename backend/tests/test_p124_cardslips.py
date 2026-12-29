# P124 follow-up: the source Wit Cards behind the 10 hidden story slides, fixed against NCERT (release p124-cardslips, old values kept)
import json
import os

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]
LOG = json.load(open("/app/memory/product/phase110/releases/p124-cardslips.json"))


def test_every_slip_fixed_and_old_value_kept():
    assert len(LOG["edits"]) == 10 and not LOG["missing"]
    for e in LOG["edits"]:
        c = DB.witcards.find_one({"id": e["id"]}, {"_id": 0})
        assert c[e["field"]] == e["after"]
        assert any(h.get("field") == e["field"] and h.get("old") == e["before"] for h in c.get("text_history") or [])
        if e["field"] == "formula":
            assert str(c.get("formula_svg") or "").startswith("<svg")


def test_no_slip_text_left():
    for i, bad in (("wc-bio12-e-v3-001", "13.8 billion years ago"), ("wc-math11-pac-v3-003", "mₒ"), ("wc-math11-sl-v3-004", "Geometric Average"),
                   ("wc-chem12-cc-v3-004", "Total Anions"), ("wc-chem11-sbc-06", "H_2O_2")):
        c = DB.witcards.find_one({"id": i}, {"_id": 0, "title": 1, "core": 1, "gist": 1, "shortcut": 1, "formula": 1})
        assert bad not in json.dumps(c, ensure_ascii=False), i


def test_figures_rebuilt_from_the_fix_old_kept():  # iteration_129
    assert {g["id"] for g in LOG["figures"]} == {"wc-chem11-sbc-06", "wc-bio12-e-v3-001"}
    for g in LOG["figures"]:
        c = DB.witcards.find_one({"id": g["id"]}, {"_id": 0, "figure": 1, "figure_history": 1})
        assert c["figure"]["key"] == g["after"]["key"] != g["before"]["key"]
        assert any((h.get("old") or {}).get("key") == g["before"]["key"] for h in c["figure_history"])
    assert DB.witcards.find_one({"id": "wc-chem11-sbc-06"})["figure"]["spec"]["chip"] == "2Mg + O₂ → 2MgO"
    assert DB.witcards.find_one({"id": "wc-bio12-e-v3-001"})["figure"]["spec"]["x"]["max"] == 20


def test_public_chapter_payload_has_no_audit_trails():
    import urllib.request
    ch = DB.witcards.find_one({"id": "wc-bio12-e-v3-001"})["links"][0]
    body = urllib.request.urlopen(f"http://127.0.0.1:8001/api/witcards/chapter/{ch}", timeout=120).read().decode()
    assert '"text_history"' not in body and '"figure_prev"' not in body and "13.8 billion years ago" not in body
