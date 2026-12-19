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
    d = chapter("jee-phy-11-laws-of-motion")
    ids = [c["id"] for c in d["cards"]]
    assert len(ids) == 117, len(ids)
    assert len(set(ids)) == len(ids)
    for x in ("wc-phy11-lom-s01-02", "wc-phy11-lom-s01-04", "wc-phy11-lom-s03-01", "wc-phy11-lom-s03-07"):
        assert x not in ids


def test_counts_match_lom():
    r = requests.get(f"{BASE}/api/witcards/counts?exam=JEE", timeout=30)
    assert r.status_code == 200
    assert r.json()["jee-phy-11-laws-of-motion"] == 117
    assert r.json()["jee-math-11-probability"] == 72


# Probability renamed ids with aliases
def test_probability_renamed():
    d = chapter("jee-math-11-probability")
    ids = [c["id"] for c in d["cards"]]
    assert len(ids) == 72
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
        assert set(g["fav_cards"]) == {"wc-math11-p-v3-001", "wc-chem11-sbc-v3-061"}  # 18 Dec: the server resolves a renamed id through its alias
    finally:
        requests.put(f"{BASE}/api/me/favourites", headers=h, json={"cards": orig["fav_cards"], "chapters": orig["fav_chapters"]}, timeout=30)
        g = requests.get(f"{BASE}/api/me/witcards", headers=h, timeout=30).json()
        assert g["fav_cards"] == orig["fav_cards"] and g["fav_chapters"] == orig["fav_chapters"]
