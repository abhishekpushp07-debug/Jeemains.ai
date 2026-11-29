# JEE Advanced + WBJEE on the Rank tab (rank_seats.py): official data loads, marks -> rank follows the official JEE
# (Advanced) 2026 report, and nobody is shown a seat they cannot take. Run: cd /app/backend && python -m pytest tests/test_rank_seats.py -q
import pytest
from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

import rank_seats as R
from rank_predictor import make_router


def run(fn, exam, **body):
    model = {R.college: R.CollegeXIn, R.branch: R.BranchXIn, R.compare: R.CompareXIn}.get(fn, R.XIn)
    return fn(exam, model(**body))


def test_routes_answer_without_sign_in():
    app = FastAPI()
    app.include_router(make_router(), prefix="/api")
    c = TestClient(app)
    for exam, rounds in (("adv", 5), ("wb", 3)):
        m = c.get(f"/api/rank/x/{exam}/meta").json()
        assert len(m["rounds"]) == rounds and m["colleges"] and m["groups"] and m["sources"]
        assert c.post(f"/api/rank/x/{exam}/predict", json={"marks": 120}).status_code == 200
    assert c.get("/api/rank/x/bitsat/meta").status_code == 422
    assert c.post("/api/rank/x/nope/predict", json={"marks": 1}).status_code == 404


def test_advanced_marks_follow_the_official_report():
    a = R.exam_of("adv")
    assert a.marks_at("CRL", 1) == 330 and a.marks_at("CRL", 101) == 274
    lo, hi = R.estimate("adv", R.XIn(marks=274))["main"]["range"]
    assert lo <= 101 <= hi
    # below the last CRL marks (92) a GEN student is on no list
    r = R.estimate("adv", R.XIn(marks=80))
    assert r["lines"] == [] and "check" in r
    # a category student gets the category list first, and CRL too when the marks reach it
    r = R.estimate("adv", R.XIn(marks=150, category="OBC-NCL"))
    assert r["main"]["label"] == "OBC-NCL rank" and {l["label"] for l in r["lines"]} == {"OBC-NCL rank", "CRL"}


def test_advanced_seat_rules():
    a = R.exam_of("adv")
    for body in ({"marks": 200}, {"marks": 140, "category": "SC", "female": True}, {"rank": 3000, "category": "EWS", "pwd": True}):
        st = a.student(R.XIn(**body))
        for p in a.order:
            s = st.best(a.by_prog[p])
            if s:
                assert s.cat in ("OPEN", st.cat) and (not s.pwd or st.f.pwd) and (not s.female or st.f.female)
    # a boy never gets a female-only seat
    out = run(R.predict, "adv", marks=170)
    assert out["items"] and all("Female-only" not in i["path"] for i in out["items"])


def test_wbjee_seat_rules():
    w = R.exam_of("wb")
    out = run(R.predict, "wb", rank=8000, home=False)
    assert out["items"] and all(not i["path"].startswith("Home State") for i in out["items"])
    assert all("JEE Main seat" not in i["path"] for i in out["items"])  # no JEE Main rank given
    out = run(R.predict, "wb", rank=8000, home=True, tfw=False)
    assert all("TFW" not in i["path"] for i in out["items"])
    st = w.student(R.XIn(rank=30000, category="SC", tfw=True, jee_rank=150000))
    for p in w.order:
        s = st.best(w.by_prog[p])
        if s:
            assert s.cat in ("OPEN", "SC", "TFW") and not s.pwd
    out = run(R.predict, "wb", rank=40000, home=False, jee_rank=300000)
    assert any("JEE Main seat" in i["path"] for i in out["items"])


def test_wbjee_marks_give_the_three_analyses():
    r = R.estimate("wb", R.XIn(marks=120))
    assert len(r["sources"]) == 3
    lo, hi = r["main"]["range"]
    assert lo == min(s["rank"] for s in r["sources"]) and hi == max(s["rank"] for s in r["sources"])


def test_college_branch_compare_and_target_marks():
    for exam in ("adv", "wb"):
        x = R.exam_of(exam)
        first = x.meta()["colleges"][0]["id"]
        c = run(R.college, exam, id=first)
        assert c["rows"] and c["you"] is None and all(len(r["cells"]) == len(x.rounds) for r in c["rows"])
        assert any(r["need"] is not None for r in c["rows"])
        c = run(R.college, exam, id=first, marks=150)
        assert c["you"] and all("tag" in r for r in c["rows"])
        b = run(R.branch, exam, group="Computer Science")
        assert 0 < len(b["rows"]) <= 100
        closes = [r["final"]["close"] for r in b["rows"]]
        assert closes[0] <= max(closes)
        cmp_ = run(R.compare, exam, ids=[first, x.meta()["colleges"][1]["id"], 9999])
        assert cmp_["items"][0]["toughest"] and cmp_["items"][2]["missing"]


def test_bad_input_is_told_plainly():
    with pytest.raises(HTTPException) as e:
        run(R.predict, "adv")
    assert e.value.status_code == 422
    with pytest.raises(HTTPException) as e:
        run(R.predict, "wb", marks=250)
    assert e.value.status_code == 422
    with pytest.raises(HTTPException) as e:
        run(R.college, "wb", id=9999)
    assert e.value.status_code == 404
    with pytest.raises(HTTPException) as e:
        run(R.branch, "adv", group="Nope")
    assert e.value.status_code == 404
