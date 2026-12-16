"""Phase 50: NEET cut-off dataset; college Admission rows equal Rank cut-off rows; world + BDS."""
import httpx

B = "http://localhost:8001/api"
MED = ["aiims-delhi-new-delhi", "jipmer-puducherry", "aiims-bhopal", "aiims-rishikesh",
       "king-george-s-medical-university-lucknow", "banaras-hindu-university-varanasi",
       "vardhman-mahavir-medical-college-and-safdarjung-hospital-new"]


def cut(iid, course="MBBS"):
    r = httpx.get(f"{B}/rank/neet/cutoff", params={"id": iid, "course": course}, timeout=30)
    assert r.status_code == 200, r.text[:200]
    return r.json()


def cell(cu, quota, cat, rnd):
    for q in cu["quotas"]:
        if q["quota"] == quota:
            for row in q["rows"]:
                if row["category"] == cat:
                    return row["cells"].get(rnd, {}).get("close")


def test_aiims_hero_and_obc():
    d = httpx.get(f"{B}/colleges/aiims-delhi-new-delhi", timeout=30).json()
    h = d["medical"]["hero"]
    assert h["type_chip"] == "AIIMS"
    labels = [c["label"] for c in h["chips"]]
    assert "NIRF Medical 2025 #1" in labels and any("MBBS seats" in l for l in labels) and any("AIR 48" in l for l in labels)
    iid = d["medical"]["admission"]["institute"]["id"]
    cu = cut(iid)
    assert cell(cu, "Open Seat Quota", "OBC", "R1") == 206
    assert cell(cu, "Open Seat Quota", "Open", "R1") == 48


def test_college_rows_match_rank_rows():
    checked = 0
    for cid in MED:
        d = httpx.get(f"{B}/colleges/{cid}", timeout=30).json()
        adm = d["medical"]["admission"]
        cu = cut(adm["institute"]["id"])
        for q in adm.get("quotas", []):
            for row in q["rows"]:
                for rk, c in row["cells"].items():
                    assert cell(cu, q["quota"], row["category"], rk) == c["close"], (cid, q["quota"], row["category"], rk)
                    checked += 1
    assert checked >= 11, checked


def test_jipmer_internal_obc():
    d = httpx.get(f"{B}/colleges/jipmer-puducherry", timeout=30).json()
    cu = cut(d["medical"]["admission"]["institute"]["id"])
    assert cell(cu, "Internal -Puducherry UT Domicile", "OBC", "R1") == 41317


def test_world_25000_obc_and_bds():
    r = httpx.post(f"{B}/rank/neet/world", json={"rank": 25000, "category": "OBC", "pwd": False, "course": "MBBS"}, timeout=30)
    assert r.status_code == 200, r.text[:200]
    w = r.json()
    assert w["groups"] and all(g["items"] for g in w["groups"]) and w["state_quota"]
    assert all(i["close"] >= 25000 for g in w["groups"] for i in g["items"])
    meta = httpx.get(f"{B}/rank/neet/meta", timeout=30).json()
    bds = [i for i in meta["institutes"] if "BDS" in i["courses"]][0]
    assert cut(bds["id"], "BDS")["quotas"]
