# P124 root fixes: a chapter page never says "Soon" while its cards load / exist; 
import json
import os
import re
import urllib.request

from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv("/app/backend/.env")
DB = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"].strip('"')]
API = "http://127.0.0.1:8001/api"
PAGE = open("/app/frontend/app/chapter/[id].tsx").read()


def test_chapter_page_shows_loading_not_soon_before_cards_arrive():
    assert 'const [loaded, setLoaded] = useState(false)' in PAGE
    assert re.search(r"!loaded \? LOADING_CARDS : offline \? OFFLINE_CARDS : cards\.length", PAGE)
    assert '{!loaded ? "…" : offline ? "—" : n ? `${n}` : "Soon"}' in PAGE


def test_chapters_with_verified_cards_return_them():
    for cid in ("neet-chem-12-biomolecules", "neet-phy-12-electric-charges-and-fields", "jee-phy-11-oscillations", "neet-bio-11-biomolecules"):
        linked = DB.witcards.count_documents({"links": cid, "hidden": {"$ne": True}})
        got = json.loads(urllib.request.urlopen(f"{API}/witcards/chapter/{cid}", timeout=120).read())["cards"]
        assert linked > 0 and len(got) > 0, cid
    scan = json.load(open("/app/memory/product/phase124/soonscan124.json"))
    assert scan["chapters"] == 157 and scan["chapter_soon_with_cards"] == []
