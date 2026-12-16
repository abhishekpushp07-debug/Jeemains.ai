"""Phase 53: medical 51-75 batch, photo city rule, cut-offs, search (read-only)."""
import json
import httpx
import pytest

B = "http://localhost:8001/api"
BATCH = "/app/memory/product/phase53/proof/batch_53.json"
NEW = ["jipmer-karaikal", "seth-gs-medical-college-and-kem-hospital-mumbai", "ndmc-medical-college-delhi",
       "govt-medical-college-srinagar", "s-c-b-medical-college-cuttack", "aiims-nagpur", "madurai-medical-college"]


def get(cid):
    r = httpx.get(f"{B}/colleges/{cid}", timeout=30)
    assert r.status_code == 200, (cid, r.status_code)
    return r.json()


def pub(d):
    return {s["key"]: s for s in d.get("stories", []) if s.get("status") == "published"}


def test_batch_report():
    d = json.load(open(BATCH))
    rows = {k: v for k, v in d.items() if not k.startswith("_")}
    assert len(rows) == 21
    assert all(v["without_source"] == 0 for v in rows.values())
    assert all(v["ai_usd"] <= 0.05 for v in rows.values())
    assert d["_totals"]["vision_usd_max_college"] <= 0.05
    rep = open("/app/memory/product/phase53/report.md").read()
    for why in ("duplicate of live #34", "duplicate of live #45", "no NMC row", "over 60 letters"):
        assert why in rep


@pytest.mark.parametrize("cid,bad", [
    ("govt-medical-college-and-hospital-chandigarh", ["Kollam", "Parippally"]),
    ("b-j-medical-college-ahmadabad", ["Pune"]),
    ("jawaharlal-nehru-medical-college-belagavi", ["Ajmer"])])
def test_no_other_city_photo(cid, bad):
    blob = json.dumps(get(cid))
    for b in bad:
        assert b not in blob, (cid, b)


@pytest.mark.parametrize("cid", NEW)
def test_new_college_live_and_cutoffs(cid):
    d = get(cid)
    p = pub(d)
    assert "hostel_life" in p and "campus_life" in p
    adm = (d.get("medical") or {}).get("admission")
    if not adm:
        pytest.skip("no MCC tie (AFMC/ACMS by design)")
    cu = httpx.get(f"{B}/rank/neet/cutoff", params={"id": adm["institute"]["id"], "course": "MBBS"}, timeout=30)
    assert cu.status_code == 200
    rk = {(q["quota"], r["category"]): r["cells"] for q in cu.json()["quotas"] for r in q["rows"]}
    n = 0
    for q in adm.get("quotas", []):
        for row in q["rows"]:
            for k, c in row["cells"].items():
                assert rk[(q["quota"], row["category"])][k]["close"] == c["close"], cid
                n += 1
    assert n >= 2, (cid, n)
