import uuid
from acc_helpers import c, make, drop, H, DB


def live(i):
    """P61/P62: a retired card id is stored as the live card that replaced it (witcards.alias_of)"""
    d = DB.witcards.find_one({"id": i}, {"alias_of": 1})
    return (d or {}).get("alias_of") or i

def test_offline_guest_important_merges_with_account_no_dupes():
    ids = [f"wc-phy11-lom-0{i}" for i in range(1, 8)]
    acc_fav, guest_fav = ids[0:2], ids[1:6]   # 2 on account, 5 as guest, 1 overlap -> 6
    cl = c()
    p, d = make(cl)
    r = cl.post("/account/signin", json={"phone": p, "pin": "1234"})
    tok = r.json()["token"]
    assert cl.put("/me/favourites", json={"cards": acc_fav, "chapters": []}, headers=H(tok)).status_code == 200
    assert sorted(cl.get("/me/witcards", headers=H(tok)).json()["fav_cards"]) == sorted(live(i) for i in acc_fav)
    gid = "tscheck-p59-" + uuid.uuid4().hex[:10]
    cl.post("/guest", json={"guest_id": gid, "exam": "JEE"})
    r = cl.post("/account/signin", json={"phone": p, "pin": "1234", "guest_id": gid, "fav_cards": guest_fav})
    assert r.status_code == 200, r.text
    tok = r.json()["token"]
    fav = cl.get("/me/witcards", headers=H(tok)).json()["fav_cards"]
    assert len(fav) == 6 and len(set(fav)) == 6 and set(fav) == {live(i) for i in ids[0:6]}, fav
    drop(cl, tok, "1234")
