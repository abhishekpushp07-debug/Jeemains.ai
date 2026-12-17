# NEET Rank x-tools (/api/rank/x/neet/*): state quota seats, state rank, eligibility, gate; JEE adv/wb regression
import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
X = f"{BASE_URL}/api/rank/x"
H = {"X-WC-Build": "1", "X-WC-Type": "neet.12", "Content-Type": "application/json"}
STATE_RANK = {"Kerala", "Tamil Nadu", "Telangana", "Jharkhand", "Jammu and Kashmir"}


def post(exam, ep, body, headers=H):
    return requests.post(f"{X}/{exam}/{ep}", json=body, headers=headers, timeout=60)


def all_items(body):
    out = []
    for page in (1, 2):
        r = post("neet", "predict", {**body, "page": page})
        assert r.status_code == 200, r.text
        d = r.json()
        out += d["items"]
        if page >= d["pages"]:
            break
    return d, out


@pytest.fixture(scope="module")
def meta():
    r = requests.get(f"{X}/neet/meta", headers=H, timeout=60)
    assert r.status_code == 200, r.text
    return r.json()


# gate
def test_gate_without_build_410():
    r = requests.get(f"{X}/neet/meta", timeout=30)
    assert r.status_code == 410, r.text
    r = post("neet", "predict", {"marks": 560}, headers={"Content-Type": "application/json"})
    assert r.status_code == 410


# meta: 36 states with list, state field, 6 kinds
def test_meta(meta):
    st = meta["states"]
    assert len(st) == 36
    names = {s["name"]: s for s in st}
    for n in STATE_RANK:
        assert names[n]["list"] != "AIR", (n, names[n])
        assert "rank" in names[n]["list"]
    assert names["Uttar Pradesh"]["list"] == "AIR"
    assert names["Kerala"]["list"] == "Kerala rank"
    assert meta["fields"]["state"] is True
    assert len(meta["kinds"]) == 6
    print("lists:", {s["name"]: s["list"] for s in st if s["list"] != "AIR"})


# predict: UP marks 560 GEN -> only UP state seats, no women seats, no PwD
def test_predict_up_560():
    d, items = all_items({"marks": 560, "category": "GEN", "state": "Uttar Pradesh"})
    assert items, "no items"
    assert {i["tag"] for i in items} <= {"safe", "likely", "borderline"}
    paths = {i["path"] for i in items}
    print("UP paths:", sorted(paths)[:15], "total", d["total"], "pages", d["pages"])
    for i in items:
        assert "women" not in i["path"] and "PwD" not in i["path"], i
        assert i["rank_type"] == "AIR", i
        assert "state quota" not in i["path"] or i["path"].startswith("UP"), i
    assert d["result"]["summary"].startswith("560 / 720 marks")


# predict: TN state rank only -> TN rank seats, YouLine TN rank 900
def test_predict_tn_state_rank_only():
    d, items = all_items({"state_rank": 900, "category": "GEN", "state": "Tamil Nadu"})
    assert items
    rts = {i["rank_type"] for i in items}
    print("TN rank types:", rts, "summary:", d["result"]["summary"], "main", d["result"]["main"])
    assert rts == {"TN rank"}, rts
    assert "TN rank 900" in d["result"]["summary"]


# predict: Kerala OBC with state rank: both AIR and Kerala rank seats
def test_predict_kerala_obc():
    d, items = all_items({"marks": 600, "category": "OBC-NCL", "state": "Kerala", "state_rank": 900})
    rts = {i["rank_type"] for i in items}
    print("Kerala rank types:", rts, d["result"]["summary"])
    assert "Kerala rank" in rts
    for i in items:
        if i["rank_type"] == "Kerala rank":
            assert "All India" not in i["path"]


# Kerala with marks but no state rank -> check message
def test_kerala_no_state_rank_message():
    r = post("neet", "predict", {"marks": 600, "category": "GEN", "state": "Kerala"})
    assert r.status_code == 200
    c = r.json()["result"].get("check", "")
    print("check:", c)
    assert "Kerala ki state seats Kerala rank se bharti hain" in c
    assert all(i["rank_type"] == "AIR" for i in r.json()["items"])


# Maharashtra SC female AIR 40000: women seats allowed, no other state's home seats
def test_predict_mh_sc_female():
    d, items = all_items({"rank": 40000, "category": "SC", "state": "Maharashtra", "female": True})
    assert items
    print("MH paths:", sorted({i["path"] for i in items})[:20])
    d2, items2 = all_items({"rank": 40000, "category": "SC", "state": "Maharashtra", "female": False})
    assert all("women" not in i["path"] for i in items2)
    for i in items + items2:
        assert "PwD" not in i["path"]
        assert i["path"].split(" ")[0] in ("All", "Maharashtra", "MH", "AIIMS", "JIPMER", "Deemed", "Central", "ESIC", "IP", "AMU", "BHU", "DU") or "state" not in i["path"].lower(), i


# validation
@pytest.mark.parametrize("body,code", [
    ({"marks": 560, "state": "Atlantis"}, 422),
    ({"marks": 721}, 422),
    ({"marks": -181}, 422),
    ({"category": "GEN", "state": "Uttar Pradesh", "state_rank": 900}, 422),
    ({"category": "XYZ", "marks": 500}, 422),
])
def test_predict_validation(body, code):
    r = post("neet", "predict", body)
    assert r.status_code == code, (body, r.status_code, r.text[:200])


# college / branch / compare / estimate
def test_college_branch_compare_estimate():
    d = post("neet", "predict", {"marks": 650, "category": "GEN", "state": "Kerala", "state_rank": 500}).json()
    insts = list(dict.fromkeys(i["inst"] for i in d["items"]))[:3]
    r = post("neet", "college", {"id": insts[0], "marks": 650, "category": "GEN", "state": "Kerala", "state_rank": 500})
    assert r.status_code == 200, r.text
    c = r.json()
    assert c["rows"] and all(len(row["cells"]) == 4 for row in c["rows"]), c["rounds"]
    assert c["rounds"] == ["R1", "R2", "R3", "Stray"] or len(c["rounds"]) == 4, c["rounds"]
    print("college rows:", [(x["branch"], x["path"], x["rank_type"]) for x in c["rows"]])
    r = post("neet", "branch", {"group": "MBBS", "category": "GEN", "state": "Uttar Pradesh"})
    assert r.status_code == 200, r.text
    assert r.json()["rows"]
    r = post("neet", "compare", {"ids": insts, "category": "GEN", "state": "Uttar Pradesh"})
    assert r.status_code == 200, r.text
    cm = r.json()
    # NEET compare: the seat path, round 1 vs the last round and 2025 (one college is mostly one course)
    it = cm["items"][0]
    assert len(cm["items"]) == len(insts) and it["first"] and it["final"] and it["path"], it
    assert it["first"]["close"] and it["final"]["close"] and it["final"]["rank_type"] in ("AIR", "State merit", "UT rank") or it["final"]["rank_type"], it
    print("compare notes:", cm["notes"][0])
    r = post("neet", "estimate", {"marks": 600, "category": "GEN"})
    assert r.status_code == 200, r.text
    assert r.json()["main"]["label"] == "AIR"


def test_compare_bad_state_not_validated():
    r = post("neet", "compare", {"ids": [0], "category": "GEN", "state": "Atlantis"})
    print("compare Atlantis:", r.status_code)
    assert r.status_code == 422


# Regression JEE adv/wb
def test_adv_wb_regression():
    for ex in ("adv", "wb"):
        r = requests.get(f"{X}/{ex}/meta", timeout=60)
        assert r.status_code == 200, (ex, r.text[:200])
    assert post("adv", "predict", {"marks": 361}, headers={}).status_code == 422
    r = post("adv", "predict", {"marks": 200, "category": "GEN"}, headers={})
    assert r.status_code == 200 and r.json()["items"]
    r = post("wb", "predict", {"rank": 5000, "category": "GEN"}, headers={})
    assert r.status_code == 200 and r.json()["items"]
    r = post("adv", "compare", {"ids": [0, 1]}, headers={})
    assert r.status_code == 200


# ---- iteration 238 retest additions ----
import re as _re
import collections as _col


def test_compare_bad_category_422():
    r = post("neet", "compare", {"ids": [176, 169], "category": "XYZ", "state": "Uttar Pradesh"})
    assert r.status_code == 422, r.text[:200]


def test_predict_state_rank_over_limit_422():
    r = post("neet", "predict", {"marks": 600, "category": "GEN", "state": "Kerala", "state_rank": 999999})
    assert r.status_code == 422, r.text[:200]


def test_lohia_kgmu_single_and_no_state_as_city(meta):
    cs = meta["colleges"]
    lohia = [c for c in cs if "lohia" in c["name"].lower() and c["state"] == "Uttar Pradesh"]
    assert len(lohia) == 1, lohia
    kg = [c for c in cs if _re.search(r"\bkg med\b|dental sciences, kgmu", c["name"].lower())]
    assert len(kg) <= 1, kg
    assert not [c for c in cs if c["city"] in ("Uttar Pradesh", "UP", "Lucknow Muslim Minority")]


def test_no_duplicate_institutes_same_state(meta):
    """Same normalised name in the same state = one college listed twice (known: Jhansi, RG Kar, ESIC Bangalore/Gulbarga, Siddharthnagar)."""
    key = lambda c: (_re.sub(r"[^a-z]", "", c["name"].lower()), c["state"])
    dup = [k for k, v in _col.Counter(key(c) for c in meta["colleges"]).items() if v > 1]
    assert not dup, dup


def test_sn_agra_no_bogus_state_rows():
    """S N Medical College Agra (id 182) = Sarojini Naidu (id 1227). Its UP state rows must not close at 7-8 lakh AIR (F.H. Medical College's rows)."""
    r = post("neet", "college", {"id": 182, "category": "GEN", "state": "Uttar Pradesh"})
    assert r.status_code == 200
    closes = [c["close"] for row in r.json()["rows"] if "UP state" in row["path"] for c in row["cells"] if c and c.get("close")]
    assert not closes or max(closes) < 100000, closes
