import json, subprocess, tempfile, os, glob
from pymongo import MongoClient
# iteration 93 (root): tests import only into the separate <DB_NAME>_pytest database, never the live witcards collection
TDB = os.environ.get("DB_NAME", "test_database") + "_pytest"
DB = MongoClient(os.environ.get("MONGO_URL", "mongodb://localhost:27017"))[TDB]
CH = "jee-phy-11-laws-of-motion"


def _run(path):
    r = subprocess.run(["python", "-m", "features.witcards.importer", path], cwd="/app/backend", capture_output=True, text=True, timeout=180,
                       env={**os.environ, "DB_NAME": TDB})
    return r.stdout + r.stderr


def test_importer_good_and_bad_cards():
    base = {"exams": ["JEE"], "chapter_id": CH, "subtopic_id": CH + "-s03", "core": "A tscheck core idea.",
            "shortcut": "short", "insight": "insight", "ncert": "NCERT XI 4.3"}
    good = {**base, "id": "tscheck-imp-good", "title": "tscheck good card", "formula": "a=b"}
    cards = [good,
             {**base, "id": "tscheck-imp-unk", "title": "tscheck unk", "chapter_id": "jee-phy-11-nope"},
             {**base, "id": "tscheck-imp-tex", "title": "tscheck tex", "formula": "\\frac{a"},
             {**base, "id": "tscheck-imp-oob", "title": "tscheck oob", "diagram": {"w": 200, "h": 100, "items": [{"t": "line", "x1": 0, "y1": 0, "x2": 900, "y2": 50}]}},
             {**good}]
    f = tempfile.NamedTemporaryFile("w", suffix=".json", delete=False)
    json.dump({"format": "witcard.v1", "cards": cards}, f); f.close()
    try:
        out1 = _run(f.name)
        print(out1)
        assert DB.witcards.count_documents({"id": "tscheck-imp-good"}) == 1, out1
        for bad in ("tscheck-imp-unk", "tscheck-imp-tex", "tscheck-imp-oob"):
            assert bad in out1 and DB.witcards.count_documents({"id": bad}) == 0, (bad, out1)
        assert "unknown chapter" in out1 and "LaTeX" in out1 and "plate" in out1 and "duplicate" in out1, out1
        out2 = _run(f.name)
        print(out2)
        assert DB.witcards.count_documents({"id": "tscheck-imp-good"}) == 1
        assert '"added": 0' in out2 or "added 0" in out2.lower() or "added: 0" in out2.lower(), out2
    finally:
        os.unlink(f.name)
        DB.witcards.delete_one({"id": "tscheck-imp-good"})  # own fixture only, by id
    assert DB.witcards.count_documents({"id": {"$regex": "^tscheck-imp"}}) == 0


def test_content_kit():
    p = glob.glob("/app/content_kit/prompts/JEE/*.md") + glob.glob("/app/content_kit/prompts/NEET/*.md")
    assert len(p) == 157, len(p)
    t = open(p[0]).read()
    assert "witcard.v1" in t
    s = json.load(open("/app/content_kit/samples/sample_phase4.json"))
    assert s["format"] == "witcard.v1" and len(s["cards"]) == 40
