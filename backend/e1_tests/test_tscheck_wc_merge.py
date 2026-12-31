import uuid
from acc_helpers import c, make, drop, H, DB


def live(i):
    """P61/P62: a retired card id is stored as the live card that replaced it (witcards.alias_of)"""
    d = DB.witcards.find_one({"id": i}, {"alias_of": 1})
    return (d or {}).get("alias_of") or i

FAV = ["wc-phy11-lom-01", "wc-phy11-lom-02"]
SEEN = ["wc-phy11-lom-01", "wc-phy11-lom-02", "wc-phy11-lom-03"]


def test_guest_marks_merge_once_on_signin():
    cl = c()
    p, d = make(cl)  # fresh tscheck account, no marks
    gid = "tscheck-wc-" + uuid.uuid4().hex[:12]
    cl.post("/guest", json={"guest_id": gid, "exam": "JEE"})
    r = cl.post("/account/signin", json={"phone": p, "pin": "1234", "guest_id": gid, "fav_cards": FAV, "seen": SEEN})
    assert r.status_code == 200, r.text
    tok = r.json()["token"]
    m = cl.get("/me/witcards", headers=H(tok)).json()
    assert sorted(m["fav_cards"]) == sorted(live(x) for x in FAV) and sorted(m["seen"]) == SEEN, m
    # repeat with same guest id and extra marks: nothing added
    r = cl.post("/account/signin", json={"phone": p, "pin": "1234", "guest_id": gid, "fav_cards": FAV + ["wc-phy11-lom-09"], "seen": SEEN + ["wc-phy11-lom-09"]})
    tok2 = r.json()["token"]
    m2 = cl.get("/me/witcards", headers=H(tok2)).json()
    assert len(m2["fav_cards"]) == 2 and len(m2["seen"]) == 3, m2
    # favourites + seen endpoints
    assert cl.put("/me/favourites", json={"cards": [], "chapters": ["jee-phy-11-laws-of-motion"]}, headers=H(tok2)).status_code == 200
    m3 = cl.get("/me/witcards", headers=H(tok2)).json()
    assert m3["fav_cards"] == [] and m3["fav_chapters"] == ["jee-phy-11-laws-of-motion"]
    assert cl.get("/me/witcards").status_code == 401
    drop(cl, tok2, "1234")
