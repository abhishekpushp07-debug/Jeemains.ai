from p37a_helpers import *
def test_merge_once_and_gang_conflict():
    gid, g = guest(); _, f = guest()
    befriend(g, f)
    gx = gang_id(c.post("/rf/gangs", headers=g, json={"name": "Tscheck MG", "emblem": "lion"}).json())
    DB.rf_profiles.update_one({"uid": f"g:{gid}"}, {"$set": {"coins": 70, "owned": ["frame-gold"]}}, upsert=True)
    h, aid = account(gid); a = f"a:{aid}"
    ap = DB.rf_profiles.find_one({"uid": a})
    assert ap["owned"].count("frame-gold") == 1 and ap["coins"] >= 70
    assert DB.rf_friends.count_documents({"uid": a}) == 1
    assert DB.rf_gangs.find_one({"id": gx, "members.uid": a})
    r = c.post("/account/merge", headers=h, json={"guest_id": gid, "exam": "JEE"})
    assert r.json()["merged"] is False
    ap2 = DB.rf_profiles.find_one({"uid": a})
    assert ap2["coins"] == ap["coins"] and ap2["owned"] == ap["owned"]
    # conflict
    h2, aid2 = account()
    y = gang_id(c.post("/rf/gangs", headers=h2, json={"name": "Tscheck AY", "emblem": "lion"}).json())
    gid2, g2 = guest()
    gang_id(c.post("/rf/gangs", headers=g2, json={"name": "Tscheck GX", "emblem": "lion"}).json())
    r = c.post("/account/merge", headers=h2, json={"guest_id": gid2, "exam": "JEE"})
    assert r.status_code == 200, r.text
    assert DB.rf_gangs.find_one({"id": y, "members.uid": f"a:{aid2}"})
