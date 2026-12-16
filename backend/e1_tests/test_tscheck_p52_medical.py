"""Phase 52: medical 26-50 batch, bug fixes, photos, search (read-only)."""
import json
import httpx
import pytest

B = "http://localhost:8001/api"
BATCH = "/app/memory/product/phase52/proof/batch_52.json"
HELD = ["medical-college-kolkata", "gujarat-cancer", "chettinad"]


def get(cid):
    r = httpx.get(f"{B}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    return r.json()


def pub(d):
    return {s["key"]: s for s in d.get("stories", []) if s.get("status") == "published"}


def test_batch_report():
    d = json.load(open(BATCH))
    rows = {k: v for k, v in d.items() if k != "_totals"}
    assert len(rows) == 22
    assert all(v["without_source"] == 0 for v in rows.values())
    assert all(v["ai_usd"] <= 0.05 for v in rows.values())


def test_saveetha_no_bad_photo():
    p = pub(get("saveetha-institute-of-medical-and-technical-sciences"))
    for k in ("campus", "about"):
        for t in p.get(k, {}).get("data", {}).get("lead", []):
            assert (t.get("pic") or {}).get("kind") != "real", t.get("caption")


@pytest.mark.parametrize("cid,own", [
    ("christian-medical-college-vellore", "cmcvellore"),
    ("national-institute-of-mental-health-and-neuro-sciences-banga", "nimhans.ac.in"),
    ("amrita-vishwa-vidyapeetham-coimbatore-medical", "amrita.edu")])
def test_updates_fixed(cid, own):
    lead = pub(get(cid))["updates"]["data"]["lead"]
    urls = [l["url"] for x in lead for l in x.get("links", [])]
    assert "https://neet.nta.nic.in/" in urls and any(own in u for u in urls), urls
    assert all(x.get("checked_on") for x in lead)
    if "cmc" in own:
        assert any("tnmedicalselection" in u for u in urls)


# Captions of own-campus photos must not name another city/college
WRONG = {"govt-medical-college-and-hospital-chandigarh": ["Kollam", "Parippally"],
         "b-j-medical-college-ahmadabad": ["Pune"],
         "jawaharlal-nehru-medical-college-belagavi": ["Ajmer"],
         "aligarh-muslim-university": ["City School"]}


@pytest.mark.parametrize("cid", list(WRONG))
def test_no_other_campus_photo(cid):
    p = pub(get(cid))
    bad = [t["caption"] for k in ("campus", "hostel_life", "campus_life")
           for t in p.get(k, {}).get("data", {}).get("lead", [])
           if (t.get("pic") or {}).get("kind") == "real" and any(w in t.get("caption", "") for w in WRONG[cid])]
    assert not bad, bad


def test_held_absent_from_index():
    idx = httpx.get(f"{B}/colleges/index", params={"stream": "medical"}, timeout=30).json()["colleges"]
    for c in idx:
        if any(h in c["id"] for h in HELD):
            assert not pub(get(c["id"])), c["id"]
