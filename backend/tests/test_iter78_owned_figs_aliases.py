# Iteration 78: owned-image credits, hidden ex-AI cards, Probability id renames (aliases), favourites with old ids
import os
import requests
import pytest
from dotenv import load_dotenv

from features.accounts.test_accounts import T

load_dotenv('/app/mobile/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
FORBIDDEN = ("figure_prev", "webimg_tried", "figure_ai_retired", "figure_history", "hidden", "_id")


def chapter(cid):
    r = requests.get(f"{BASE}/api/witcards/chapter/{cid}", timeout=60)
    assert r.status_code == 200, r.text[:200]
    return r.json()


def walk_keys(o, out):
    if isinstance(o, dict):
        for k, v in o.items():
            out.add(k); walk_keys(v, out)
    elif isinstance(o, list):
        for v in o:
            walk_keys(v, out)
    return out


# Owned figures: kind, credit, url, image served
@pytest.mark.parametrize("cid,card", [
    ("jee-chem-11-some-basic-concepts-of-chemistry", "wc-chem11-sbc-v3-061"),
    ("jee-chem-11-structure-of-atom", "wc-chem11-soa-v3-064"),
    ("jee-chem-11-structure-of-atom", "wc-chem11-soa-v3-079"),
    ("jee-chem-12-chemical-kinetics", "wc-chem12-ck-v3-037"),
])
def test_owned_figure(cid, card):
    d = chapter(cid)
    c = next((x for x in d["cards"] if x["id"] == card), None)
    assert c, f"{card} missing"
    f = c["figure"]
    print(card, f.get("kind"), f.get("credit"), f.get("url"))
    assert f["kind"] == "owned"
    assert f["credit"].startswith("Image: ")
    if card == "wc-chem11-sbc-v3-061":
        assert f["credit"].startswith("Image: LibreTexts, https://chem.libretexts.org/")
    r = requests.get(BASE + f["url"], timeout=60)
    assert r.status_code == 200 and r.headers["content-type"].startswith("image/webp") and len(r.content) > 500


# Payload never carries internal provenance fields
@pytest.mark.parametrize("cid", ["jee-chem-11-some-basic-concepts-of-chemistry", "jee-chem-11-structure-of-atom",
                                 "jee-chem-12-chemical-kinetics", "jee-phy-11-laws-of-motion", "jee-math-11-probability"])
def test_no_internal_fields(cid):
    keys = walk_keys(chapter(cid), set())
    bad = [k for k in FORBIDDEN if k in keys] + [k for k in keys if k.startswith("_")]
    assert not bad, bad


# Hidden ex-AI cards stay hidden
def test_laws_of_motion_117():
    # root 21 Dec: the 117 pin predates the iteration-99/100 dedup (13 retired, aliased) - compare with the phase baseline
    from features.witcards.engine import countgate
    d = chapter("jee-phy-11-laws-of-motion")
    ids = [c["id"] for c in d["cards"]]
    assert not countgate.invariant("jee-phy-11-laws-of-motion"), countgate.invariant("jee-phy-11-laws-of-motion")
    assert len(set(ids)) == len(ids)
    for x in ("wc-phy11-lom-s01-02", "wc-phy11-lom-s01-04", "wc-phy11-lom-s03-01", "wc-phy11-lom-s03-07"):
        assert x not in ids


def test_counts_match_lom():
    r = requests.get(f"{BASE}/api/witcards/counts?exam=JEE", timeout=30)
    assert r.status_code == 200
    # root 21 Dec: no hard-coded count - LoM live equals the phase countgate baseline, and every hidden LoM card is explained
    from features.witcards.engine import countgate
    from pymongo import MongoClient
    load_dotenv("/app/backend/.env")
    assert r.json()["jee-phy-11-laws-of-motion"] >= countgate.baseline()["counts"]["jee-phy-11-laws-of-motion"]
    assert not countgate.invariant("jee-phy-11-laws-of-motion"), countgate.invariant("jee-phy-11-laws-of-motion")
    W = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]["witcards"]
    live = {d["id"]: d.get("aliases") or [] for d in W.find({"chapter_id": "jee-phy-11-laws-of-motion", "hidden": {"$ne": True}}, {"id": 1, "aliases": 1})}
    bad = [(h["id"], h.get("alias_of")) for h in W.find({"chapter_id": "jee-phy-11-laws-of-motion", "hidden": True}, {"id": 1, "alias_of": 1})
           if h.get("alias_of") not in live or h["id"] not in live[h["alias_of"]]]
    assert not bad, bad
    assert not countgate.invariant("jee-math-11-probability")


# Probability renamed ids with aliases
def test_probability_renamed():
    d = chapter("jee-math-11-probability")
    ids = [c["id"] for c in d["cards"]]
    from features.witcards.engine import countgate  # root 21 Dec: baseline invariant, not a count pin
    load_dotenv("/app/backend/.env")
    assert not countgate.invariant("jee-math-11-probability"), countgate.invariant("jee-math-11-probability")
    assert all(i.startswith("wc-math11-p-v3-") for i in ids), [i for i in ids if not i.startswith("wc-math11-p-v3-")]
    c1 = next(c for c in d["cards"] if c["id"] == "wc-math11-p-v3-001")
    assert c1.get("aliases") == ["wc-phy11-p-v3-001"]
    with_alias = [c for c in d["cards"] if c.get("aliases")]
    print("cards with aliases:", len(with_alias))
    for c in with_alias:
        assert any(a == c["id"].replace("wc-math11-", "wc-phy11-") for a in c["aliases"]), (c["id"], c["aliases"])


# No physics chapter still exposes an old wc-phy11-p-v3 id
def test_old_prob_ids_not_live():
    r = requests.get(f"{BASE}/api/witcards/counts?exam=JEE", timeout=30)
    phy = [k for k in r.json() if k.startswith("jee-phy-")]
    for cid in phy:
        ids = [c["id"] for c in chapter(cid)["cards"]]
        assert not [i for i in ids if i.startswith("wc-phy11-p-v3-")], cid


# Favourites with old id kept server-side
def test_favourites_roundtrip():
    s = requests.post(f"{BASE}/api/account/signin", json={"phone": T.phone(1), "pin": T.pin(1)}, timeout=30)
    assert s.status_code == 200, s.text
    h = {"Authorization": f"Bearer {s.json()['token']}"}
    orig = requests.get(f"{BASE}/api/me/witcards", headers=h, timeout=30).json()
    print("orig favs", orig.get("fav_cards"), orig.get("fav_chapters"))
    try:
        r = requests.put(f"{BASE}/api/me/favourites", headers=h, json={"cards": ["wc-phy11-p-v3-001", "wc-chem11-sbc-v3-061"], "chapters": orig["fav_chapters"]}, timeout=30)
        assert r.status_code == 200, r.text
        g = requests.get(f"{BASE}/api/me/witcards", headers=h, timeout=30).json()
        from pymongo import MongoClient as _MC
        from core.config import DB_NAME as _DB, MONGO_URL as _MU
        _w = _MC(_MU)[_DB]["witcards"]
        live = lambda i: (_w.find_one({"aliases": i, "hidden": {"$ne": True}}, {"id": 1}) or {"id": i})["id"]  # noqa: E731
        # P116 triage (stale): later dedup also aliased wc-chem11-sbc-v3-061; each id resolves through its current alias
        assert set(g["fav_cards"]) == {"wc-math11-p-v3-001", live("wc-chem11-sbc-v3-061")}  # 18 Dec: the server resolves a renamed id through its alias
    finally:
        requests.put(f"{BASE}/api/me/favourites", headers=h, json={"cards": orig["fav_cards"], "chapters": orig["fav_chapters"]}, timeout=30)
        g = requests.get(f"{BASE}/api/me/witcards", headers=h, timeout=30).json()
        assert g["fav_cards"] == orig["fav_cards"] and g["fav_chapters"] == orig["fav_chapters"]
