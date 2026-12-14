import os, uuid
from pymongo import MongoClient


def test_studio_neet_ug(owner):
    r = owner.post("/api/studio/sets", json={"title": "TEST tscheck-studio-" + uuid.uuid4().hex[:8], "exam": "NEET UG", "rights_upload": True})
    print("create", r.status_code, r.text[:300])
    assert r.status_code in (200, 201), r.text[:300]
    sid = (r.json().get("data") or r.json())["id"]
    try:
        # Phase 43: the Phase 35 publication hold (503) is lifted; an empty TEST set is now refused on its own merits and never goes Live
        p = owner.post(f"/api/studio/sets/{sid}/publish", json={"confirm": True})
        print("publish", p.status_code, p.text[:200])
        assert p.status_code in (400, 409, 422) and p.status_code != 503, p.text[:200]
        g = owner.get(f"/api/studio/sets/{sid}")
        assert g.status_code == 200 and (g.json().get("data") or g.json()).get("status") != "published", g.text[:200]
    finally:
        env = dict(l.strip().split("=", 1) for l in open("/app/backend/.env") if "=" in l and not l.startswith("#"))
        db = MongoClient(env["MONGO_URL"].strip('"'))[env["DB_NAME"].strip('"')]
        db.tejas_sets.delete_one({"id": sid, "title": {"$regex": "^TEST tscheck-studio-"}})
        db.sets.delete_one({"id": sid, "title": {"$regex": "^TEST tscheck-studio-"}})


def test_studio_refuses_jee(owner):
    r = owner.post("/api/studio/sets", json={"title": "TEST tscheck-studio-jee", "exam": "JEE Main", "rights_upload": True})
    print("jee", r.status_code, r.text[:200])
    assert r.status_code in (400, 422)
