# Rank X (JEE Advanced + WBJEE) public-URL API tests: meta, estimate, predict, college, branch, compare + seat rules + validation
import os
import time
import pytest
import requests

BASE_URL = os.environ.get("EXPO_PUBLIC_BACKEND_URL") or os.environ.get("EXPO_BACKEND_URL")
if not BASE_URL:
    for line in open("/app/frontend/.env"):
        if line.startswith("EXPO_PUBLIC_BACKEND_URL") or line.startswith("EXPO_BACKEND_URL"):
            BASE_URL = line.split("=", 1)[1].strip().strip('"')
BASE_URL = BASE_URL.rstrip("/")
X = f"{BASE_URL}/api/rank/x"


@pytest.fixture(scope="module")
def s():
    ses = requests.Session()
    ses.headers.update({"Content-Type": "application/json"})
    return ses


def paths_of(resp):
    d = resp.json()
    out = [i["path"] for i in d.get("items", [])] + [i["path"] for i in d.get("near", [])] + [r["path"] for r in d.get("rows", [])]
    return out


# --- meta
def test_meta_adv(s):
    r = s.get(f"{X}/adv/meta")
    assert r.status_code == 200
    d = r.json()
    assert len(d["rounds"]) == 5 and d["max_marks"] == 360
    assert [c["key"] for c in d["categories"]] == ["GEN", "EWS", "OBC-NCL", "SC", "ST"]
    assert d["fields"]["female"] is True and d["fields"]["home"] is False
    assert len(d["colleges"]) >= 20 and len(d["groups"]) > 3


def test_meta_wb(s):
    r = s.get(f"{X}/wb/meta")
    assert r.status_code == 200
    d = r.json()
    assert len(d["rounds"]) == 3 and d["max_marks"] == 200
    assert d["kinds"] == ["Govt", "Private"]
    assert d["fields"]["tfw"] and d["fields"]["home"] and d["fields"]["jee_rank"]
    assert len(d["colleges"]) > 30


def test_meta_unknown_exam(s):
    assert s.get(f"{X}/foo/meta").status_code in (404, 422)
    assert s.post(f"{X}/foo/predict", json={"marks": 100}).status_code in (404, 422)


# --- estimate
def test_estimate_adv(s):
    r = s.post(f"{X}/adv/estimate", json={"marks": 150, "category": "OBC-NCL"})
    assert r.status_code == 200
    d = r.json()
    assert d["main"] and d["qualify"]
    assert any("OBC" in l["label"] for l in d["lines"])


def test_estimate_wb_sources(s):
    r = s.post(f"{X}/wb/estimate", json={"marks": 110})
    assert r.status_code == 200
    d = r.json()
    assert len(d["sources"]) == 3 and all(src["rank"] >= 1 for src in d["sources"])


# --- seat rules (predict)
@pytest.mark.parametrize("marks", [60, 120, 200])
def test_adv_male_never_female_only(s, marks):
    r = s.post(f"{X}/adv/predict", json={"marks": marks, "female": False})
    assert r.status_code == 200
    assert not any("Female-only" in p for p in paths_of(r))


def test_adv_female_can_get_female_only(s):
    r = s.post(f"{X}/adv/predict", json={"marks": 150, "female": True})
    assert r.status_code == 200
    assert any("Female-only" in p for p in paths_of(r))


def test_adv_category_and_pwd(s):
    r = s.post(f"{X}/adv/predict", json={"marks": 80, "category": "SC"})
    ps = paths_of(r)
    assert r.status_code == 200 and ps
    assert all(p.startswith("Open") or p.startswith("SC") for p in ps)
    assert not any("PwD" in p for p in ps)
    r2 = s.post(f"{X}/adv/predict", json={"marks": 80, "category": "GEN"})
    assert all(p.startswith("Open") for p in paths_of(r2))


def test_wb_other_state_never_home(s):
    for m in (40, 90, 140):
        r = s.post(f"{X}/wb/predict", json={"marks": m, "home": False, "tfw": True, "category": "OBC"})
        assert r.status_code == 200
        ps = paths_of(r)
        assert not any("Home State" in p for p in ps), m
        assert not any("TFW" in p for p in ps), m


def test_wb_tfw_needs_tfw_and_home(s):
    r = s.post(f"{X}/wb/predict", json={"marks": 100, "home": True, "tfw": False})
    assert not any("TFW" in p for p in paths_of(r))
    r = s.post(f"{X}/wb/predict", json={"marks": 100, "home": True, "tfw": True})
    assert r.status_code == 200
    assert any("TFW" in p for p in paths_of(r))


def test_wb_jee_main_seats_only_with_jee_rank(s):
    r = s.post(f"{X}/wb/predict", json={"marks": 100})
    assert not any("JEE Main seat" in p for p in paths_of(r))
    r = s.post(f"{X}/wb/predict", json={"marks": 100, "jee_rank": 40000})
    assert r.status_code == 200
    assert any("JEE Main seat" in p for p in paths_of(r))


def test_wb_kind_filter_and_page2(s):
    r = s.post(f"{X}/wb/predict", json={"marks": 80, "kind": "Govt"})
    assert r.status_code == 200
    assert all(i["kind"] == "Govt" for i in r.json()["items"])
    r2 = s.post(f"{X}/wb/predict", json={"marks": 60, "page": 2})
    assert r2.status_code == 200 and r2.json()["page"] == 2


# --- college / branch / compare
def test_college_and_branch(s):
    meta = s.get(f"{X}/wb/meta").json()
    cid, grp = meta["colleges"][0]["id"], meta["groups"][0]
    t = time.time()
    r = s.post(f"{X}/wb/college", json={"id": cid, "marks": 110})
    assert r.status_code == 200 and r.json()["rows"] and r.json()["you"]
    assert all(len(row["cells"]) == 3 for row in r.json()["rows"])
    r = s.post(f"{X}/wb/college", json={"id": cid})  # no score -> profile only
    assert r.status_code == 200 and r.json()["you"] is None
    r = s.post(f"{X}/wb/branch", json={"group": grp, "marks": 110, "home": False})
    assert r.status_code == 200 and r.json()["rows"]
    assert not any("Home State" in row["path"] for row in r.json()["rows"])
    print("wb college+branch seconds", round(time.time() - t, 2))
    ameta = s.get(f"{X}/adv/meta").json()
    r = s.post(f"{X}/adv/college", json={"id": ameta["colleges"][0]["id"], "marks": 200})
    assert r.status_code == 200 and all(len(row["cells"]) == 5 for row in r.json()["rows"])


def test_compare(s):
    meta = s.get(f"{X}/adv/meta").json()
    ids = [c["id"] for c in meta["colleges"][:3]]
    r = s.post(f"{X}/adv/compare", json={"ids": ids, "category": "GEN"})
    assert r.status_code == 200
    items = r.json()["items"]
    assert len(items) == 3 and all(i.get("toughest") and i.get("easiest") for i in items)
    r = s.post(f"{X}/adv/compare", json={"ids": [ids[0], 99999]})
    assert r.status_code == 200 and r.json()["items"][1]["missing"]
    assert s.post(f"{X}/adv/compare", json={"ids": [1, 2, 3, 4]}).status_code == 422


# --- validation
def test_bad_input(s):
    assert s.post(f"{X}/adv/predict", json={}).status_code == 422
    assert s.post(f"{X}/wb/predict", json={"category": "SC"}).status_code == 422
    assert s.post(f"{X}/wb/predict", json={"marks": 250}).status_code == 422
    assert s.post(f"{X}/wb/estimate", json={"marks": -60}).status_code == 422
    assert s.post(f"{X}/adv/predict", json={"marks": 400}).status_code == 422
    assert s.post(f"{X}/adv/estimate", json={}).status_code == 422
    assert s.post(f"{X}/adv/college", json={"id": 99999, "marks": 100}).status_code == 404
    assert s.post(f"{X}/wb/branch", json={"group": "TEST_nope", "marks": 100}).status_code == 404
    assert s.post(f"{X}/adv/predict", json={"jee_rank": 5000}).status_code == 422


def test_wb_category_and_pwd_rules(s):
    for m in (50, 100):
        ps = paths_of(s.post(f"{X}/wb/predict", json={"marks": m, "category": "OBC", "home": True}))
        assert ps and all(("Open" in p or "OBC" in p) for p in ps), m
        assert not any("PwD" in p for p in ps), m
    ps = paths_of(s.post(f"{X}/wb/predict", json={"marks": 60, "category": "SC", "pwd": True, "home": True}))
    assert all(("Open" in p or "SC" in p) for p in ps)


def test_adv_branch_route_rules(s):
    meta = s.get(f"{X}/adv/meta").json()
    r = s.post(f"{X}/adv/branch", json={"group": meta["groups"][0], "marks": 150, "category": "EWS"})
    assert r.status_code == 200
    ps = [row["path"] for row in r.json()["rows"]]
    assert ps and not any("Female-only" in p or "PwD" in p for p in ps)
    assert all(p.startswith("Open") or p.startswith("EWS") for p in ps)
