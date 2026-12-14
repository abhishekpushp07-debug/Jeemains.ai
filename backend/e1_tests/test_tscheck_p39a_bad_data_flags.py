"""JRN-512/513: in-process import into the scratch DB, Commons edge faked ('_NC_' file = CC BY-NC)."""
import hashlib, io, json, uuid
import pytest
from PIL import Image
from p39a_helpers import *
from features.colleges import importer as im, pictures as pp, storage

@pytest.fixture(autouse=True)
def fake_edges(monkeypatch):
    def api(**params):
        t = params["titles"]; lic = "CC BY-NC-SA 4.0" if "_NC_" in t.replace(" ", "_") else "CC BY-SA 4.0"
        meta = {"LicenseShortName": {"value": lic}, "License": {"value": lic.lower()}, "LicenseUrl": {"value": "https://creativecommons.org/"}, "Artist": {"value": "Tscheck Photographer"}}
        return {"query": {"pages": [{"title": t, "imageinfo": [{"mime": "image/jpeg", "url": "https://upload.wikimedia.org/x/" + t, "thumburl": "https://upload.wikimedia.org/t/" + t, "descriptionurl": "https://commons.wikimedia.org/wiki/" + t, "extmetadata": meta}]}]}}
    def dl(url):
        b = io.BytesIO(); Image.new("RGB", (1300, 900), tuple(hashlib.sha256(url.encode()).digest()[:3])).save(b, "JPEG"); return b.getvalue()
    monkeypatch.setattr(pp, "_api", api); monkeypatch.setattr(pp, "_download", dl)
    monkeypatch.setattr(storage, "put", lambda path, data, content_type="image/webp": path)

def _imp(c):
    scratch()
    async def go(db):
        await im.ensure_indexes(db)
        return await im.import_text(db, json.dumps(c), "tscheck.json")
    return adb(go)["colleges"][0]

def test_bad_data_held_others_live():
    c = eng(); suf = uuid.uuid4().hex[:6]; c["name"] = f"Tscheck Bad Data Institute {suf}"; c["city"] = "Tscheckpur"; c["short_name"] = f"TBD{suf}"
    s = c["stories"]
    s["fees"]["sources"] = []
    s["placements"]["median_lpa"] = "12-15 LPA"
    s["about"]["summary"] = "As an AI language model, I can say this college is big."
    s["updates"]["items"].append({"kind": "notice", "title": "Blog rumour", "date": "2026-07-01", "link": "https://example-blog.com/x"})
    s["campus"]["pictures"][0]["source"] = "https://commons.wikimedia.org/wiki/File:Tscheck_NC_photo.jpg"
    r = _imp(c); st = r["stories"]
    held = {k: v.get("reason", "") for k, v in st.items() if v["status"] == "coming soon"}
    assert set(held) == {"fees", "placements", "about"}, held
    assert all(held.values()), held
    assert "12-15" in held["placements"] or "range" in held["placements"].lower(), held["placements"]
    drops = st["updates"]["dropped_items"]; assert drops and "example-blog" in json.dumps(drops)
    pd = st["campus"]["pictures"]["dropped"]; assert len(pd) == 1 and "free nahi" in pd[0]["reason"]
    live = {k for k, v in st.items() if v["status"] == "published"}
    assert live == {"campus", "campus_life", "hostel_life", "rankings", "courses", "admission", "opportunities", "updates", "contact"}, live
    d = doc(r["college_id"]); blob = json.dumps(d)
    for planted in ("12-15", "As an AI", "example-blog", "Tscheck_NC_photo"): assert planted not in blob, planted

def test_flags_needs_pictures_and_fewer_rankings():
    c = eng(); suf = uuid.uuid4().hex[:6]; c["name"] = f"Tscheck Flag Institute {suf}"; c["city"] = "Tscheckpur"; c["short_name"] = f"TFL{suf}"
    c["stories"]["rankings"]["items"] = c["stories"]["rankings"]["items"][:2]
    r = _imp(c); st = r["stories"]
    assert st["hostel_life"]["status"] == "published" and "needs pictures" in st["hostel_life"]["flags"]
    assert "rankings: fewer than 3 rankings" in r["flags"], r["flags"]
    sd = {s["key"]: s for s in doc(r["college_id"])["stories"]}
    assert sd["hostel_life"]["needs_pictures"] is True and sd["rankings"]["status"] == "published"
