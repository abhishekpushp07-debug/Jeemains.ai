"""Phase 51: medical photo slots, hostel life, fees, updates, names, numbers (read-only)."""
import statistics
import httpx
import pytest

B = "http://localhost:8001/api"
ORDER = ["main building", "academic", "hospital", "hostel", "mess", "library", "sports", "auditorium"]
LABEL = {"main building": "Main building", "academic": "Academic", "hospital": "Hospital", "hostel": "Hostel",
         "mess": "Mess", "library": "Library", "sports": "Sports", "auditorium": "Auditorium"}
PRIVATE = {"Deemed", "Private"}


def get(cid):
    r = httpx.get(f"{B}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    return r.json()


def pub(d):
    return {s["key"]: s for s in d.get("stories", []) if s.get("status") == "published"}


def live():
    idx = httpx.get(f"{B}/colleges/index", params={"stream": "medical"}, timeout=30).json()["colleges"]
    out = []
    for c in idx:
        if c["id"] == "test-medical":
            continue
        d = get(c["id"])
        if pub(d):
            out.append(d)
    return out


LIVE = None


def L():
    global LIVE
    if LIVE is None:
        LIVE = live()
    return LIVE


@pytest.mark.parametrize("cid", ["aiims-delhi-new-delhi", "banaras-hindu-university-varanasi"])
def test_campus_slots(cid):
    lead = pub(get(cid))["campus"]["data"]["lead"]
    slots = [t["slot"] for t in lead]
    assert slots == sorted(slots, key=ORDER.index), slots
    for t in lead:
        assert t["pic"]["kind"] == "real"
        assert t["caption"].startswith(LABEL[t["slot"]]), t["caption"]
        assert t["pic"]["credit"]["author"] and t["pic"]["credit"]["license"]


def test_no_foreign_campus_photo():
    """Every own-campus photo must be of that college (spot: no non-Indian place names)."""
    bad = []
    for d in L():
        for t in pub(d).get("campus", {}).get("data", {}).get("lead", []):
            if "Włocławek" in t.get("caption", "") or "Poland" in t.get("caption", ""):
                bad.append((d["id"], t["caption"]))
    assert not bad, bad


def test_hostel_life_order_and_flavour():
    for d in L():
        lead = pub(d)["hostel_life"]["data"]["lead"]
        titles = [t.get("title") for t in lead if t["kind"] == "points"]
        assert titles[-2:] == ["Hostel: questions to ask", "What to pack"], (d["id"], titles)
        first_rep = next(i for i, t in enumerate(lead) if (t.get("pic") or {}).get("kind") == "representative")
        assert all(t["kind"] != "points" for t in lead[first_rep:]), d["id"]
        flav = "private" if d["type"] in PRIVATE else "govt"
        for s in ("hostel_life", "campus_life"):
            for t in pub(d)[s]["data"]["lead"]:
                p = t.get("pic") or {}
                if p.get("kind") == "representative":
                    assert f"-{flav}-" in p["thumb"], (d["id"], d["type"], p["thumb"])
        for t in pub(d).get("campus", {}).get("data", {}).get("lead", []):
            assert (t.get("pic") or {}).get("kind") != "representative", d["id"]


FEES = ["aiims-delhi-new-delhi", "madras-medical-college-and-government-general-hospital-chenn",
        "christian-medical-college-vellore", "saveetha-institute-of-medical-and-technical-sciences",
        "datta-meghe-institute-of-higher-education-and-research-wardh",
        "vardhman-mahavir-medical-college-and-safdarjung-hospital-new"]


@pytest.mark.parametrize("cid", FEES)
def test_fees(cid):
    f = pub(get(cid))["fees"]["data"]
    lead = f["lead"][0]
    text = lead["headline"] + " " + " ".join(t.get("note", "") for t in f["tabs"])
    assert ("20" in text) or ("as published on the official site" in text), text
    assert f["sources"] and f["sources"][0].startswith("http")


def test_no_fee_college_has_no_fees_section():
    d = get("dr-d-y-patil-vidyapeeth-pune")
    assert "fees" not in pub(d)


def test_updates_all_live():
    missing = []
    for d in L():
        u = pub(d).get("updates")
        if not u:
            missing.append(d["id"])
            continue
        urls = [l["url"] for x in u["data"]["lead"] for l in x.get("links", [])]
        assert "https://neet.nta.nic.in/" in urls and any("mcc.nic.in" in x for x in urls), d["id"]
        assert all(x.get("checked_on") for x in u["data"]["lead"])
    assert not missing, f"live medical colleges without Updates: {missing}"


def test_names_and_median():
    assert get("king-george-s-medical-university-lucknow")["name"] == "King George’s Medical University"
    assert statistics.median(len(pub(d)) for d in L()) >= 10
    assert len(L()) == 20, len(L())


def test_cutoff_equals_rank_spot10():
    checked = 0
    for d in L():
        adm = (d.get("medical") or {}).get("admission")
        if not adm or checked >= 10:
            continue
        cu = httpx.get(f"{B}/rank/neet/cutoff", params={"id": adm["institute"]["id"], "course": "MBBS"}, timeout=30).json()
        rk = {(q["quota"], r["category"]): r["cells"] for q in cu["quotas"] for r in q["rows"]}
        for q in adm.get("quotas", []):
            for row in q["rows"]:
                for k, c in row["cells"].items():
                    assert rk[(q["quota"], row["category"])][k]["close"] == c["close"], d["id"]
        checked += 1
    assert checked >= 10, checked
