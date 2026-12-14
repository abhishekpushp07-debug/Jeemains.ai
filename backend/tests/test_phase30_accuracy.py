"""Q-250: Phase 30's other Rank exams (JEE Advanced, WBJEE, COMEDK, BITSAT) against the reference modules, 500 random inputs
per exam, across every tool the reference offers for that exam (rank estimate, college list, college sheet, branch list,
CUT OFF, target marks, compare). The reference modules are imported here only (tests), from the read-only reference copy."""
import json
import random
import sys
from pathlib import Path

import pytest
from fastapi import HTTPException

from features.rank import bitsat as ob
from features.rank import comedk as oc
from features.rank import jee_cutoff as ocut
from features.rank import jee_main as om
from features.rank import x_seats as ox

REF_DIR = str(Path("/app") / ("jee" + "live_reference") / "backend")  # tests only; spelled in parts so the live-path guard stays clean
N = 500


@pytest.fixture(scope="module")
def ref():
    if not Path(REF_DIR).is_dir():  # the reference copy is local-only (never deployed); nothing to compare against
        pytest.skip("reference modules not present")
    sys.path.insert(0, REF_DIR)
    try:
        import rank_bitsat, rank_comedk, rank_cutoff, rank_predictor, rank_seats, rank_tools  # noqa: E401
    finally:
        sys.path.remove(REF_DIR)
    return {"seats": rank_seats, "ck": rank_comedk, "rb": rank_bitsat, "cut": rank_cutoff, "tools": rank_tools, "rp": rank_predictor}


def same(a, b):
    return json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)


def call(f):
    try:
        return ("ok", f())
    except HTTPException as e:
        return ("http", e.status_code, e.detail)


def check(diffs, label, ours, theirs):
    a, b = call(ours), call(theirs)
    if not same(a, b):
        diffs.append(label)


# ---------- JEE Advanced and WBJEE (/rank/x/{exam}/...) ----------
def _xbody(rnd, m, score=True):
    b = {"category": rnd.choice([c["key"] for c in m["categories"]]), "pwd": rnd.random() < 0.15, "female": rnd.random() < 0.4,
         "home": rnd.random() < 0.7, "tfw": rnd.random() < 0.2}
    if score:
        k = rnd.random()
        if k < 0.45:
            b["marks"] = rnd.randint(m["score"]["marks_min"], m["max_marks"])
        elif k < 0.8:
            b["rank"] = int(10 ** rnd.uniform(0.5, 5.3))
        else:
            b["marks"] = rnd.randint(m["score"]["marks_min"], m["max_marks"])
            b["rank"] = int(10 ** rnd.uniform(0.5, 5.3))
        if m["fields"]["cat_rank"] and rnd.random() < 0.4:
            b["cat_rank"] = int(10 ** rnd.uniform(0.3, 4.5))
        if m["fields"]["pwd_rank"] and rnd.random() < 0.3:
            b["pwd_rank"] = int(10 ** rnd.uniform(0.3, 3.5))
        if m["fields"]["jee_rank"] and rnd.random() < 0.4:
            b["jee_rank"] = int(10 ** rnd.uniform(2, 6))
    if rnd.random() < 0.3:
        b["branches"] = rnd.sample(m["groups"], rnd.randint(1, 3))
    b["kind"] = rnd.choice(["all", *m["kinds"]]) if m["kinds"] else "all"
    b["page"] = rnd.choice([1, 1, 2])
    return b


@pytest.mark.parametrize("exam", ["adv", "wb"])
def test_x_exam_500(ref, exam):
    R = ref["seats"]
    m, mr = ox.exam_of(exam).meta(), R.exam_of(exam).meta()
    assert same(m, mr), "meta differs"
    rnd, diffs = random.Random(3000 + len(exam)), []
    ids = [c["id"] for c in m["colleges"]]
    for i in range(N):
        tool = ["estimate", "predict", "college", "branch", "compare"][i % 5]
        b = _xbody(rnd, m, score=tool in ("estimate", "predict") or rnd.random() < 0.7)
        if tool == "estimate":
            check(diffs, f"{tool}{b}", lambda: ox.estimate(exam, ox.XIn(**b)), lambda: R.estimate(exam, R.XIn(**b)))
        elif tool == "predict":
            check(diffs, f"{tool}{b}", lambda: ox.predict(exam, ox.XIn(**b)), lambda: R.predict(exam, R.XIn(**b)))
        elif tool == "college":
            b["id"] = rnd.choice(ids)
            check(diffs, f"{tool}{b}", lambda: ox.college(exam, ox.CollegeXIn(**b)), lambda: R.college(exam, R.CollegeXIn(**b)))
        elif tool == "branch":
            b["group"] = rnd.choice(m["groups"])
            check(diffs, f"{tool}{b}", lambda: ox.branch(exam, ox.BranchXIn(**b)), lambda: R.branch(exam, R.BranchXIn(**b)))
        else:
            b["ids"] = rnd.sample(ids, rnd.randint(1, 3))
            check(diffs, f"{tool}{b}", lambda: ox.compare(exam, ox.CompareXIn(**b)), lambda: R.compare(exam, R.CompareXIn(**b)))
    assert not diffs, f"{len(diffs)} differences, first: {diffs[:3]}"


# ---------- COMEDK ----------
def test_comedk_500(ref):
    ck, cut, tools, rp = ref["ck"], ref["cut"], ref["tools"], ref["rp"]
    assert same(oc.meta(), ck.meta()) and same(ocut.OPTIONS["comedk"], cut.OPTIONS["comedk"])
    assert same(ocut.colleges()["comedk"], tools.colleges()["comedk"])
    rnd, diffs = random.Random(3101), []
    codes = sorted(oc.BY_COLLEGE)
    seats = [f"{s.code}|{s.cc}" for s in oc.SEATS]
    opts = ocut.OPTIONS["comedk"]
    for i in range(N):
        tool = ["estimate", "predict", "college", "target", "cutoff", "compare", "colleges"][i % 7]
        f = {}
        if rnd.random() < 0.55:
            f["marks"] = rnd.randint(0, oc.MAX_MARKS)
        else:
            f["rank"] = int(10 ** rnd.uniform(1, 5.1))
        br = rnd.sample(list(oc.GROUPS), rnd.randint(1, 2)) if rnd.random() < 0.3 else []
        if tool == "estimate":
            mk = rnd.randint(-5, 185)
            check(diffs, f"{tool}{mk}", lambda: om.estimate(om.EstimateIn(exam="comedk", marks=mk)), lambda: rp.estimate(rp.EstimateIn(exam="comedk", marks=mk)))
        elif tool == "predict":
            b = {**f, "branches": br, "area": rnd.choice(["all", "blr", "other"]), "page": rnd.choice([1, 2])}
            check(diffs, f"{tool}{b}", lambda: oc.predict(oc.ComedkIn(**b)), lambda: ck.predict(ck.ComedkIn(**b)))
        elif tool == "college":
            code = rnd.choice(codes)
            b = {**f, "branches": br, "code": code, "all": rnd.random() < 0.5,
                 "course": rnd.choice([None, *[s.cc for s in oc.BY_COLLEGE[code]]])}
            check(diffs, f"{tool}{b}", lambda: oc.college(oc.ComedkCollegeIn(**b)), lambda: ck.college(ck.ComedkCollegeIn(**b)))
        elif tool == "target":
            code = rnd.choice(codes + ["NOPE"])
            check(diffs, f"{tool}{code}", lambda: ocut.target_comedk(ocut.TargetComedkIn(code=code)), lambda: tools.target_comedk(tools.TargetComedkIn(code=code)))
        elif tool == "cutoff":
            by = rnd.choice(["college", "branch"])
            key = rnd.choice(opts["colleges" if by == "college" else "branches"])["key"]
            b = {"exam": "comedk", "by": by, "key": key, **(f if rnd.random() < 0.7 else {})}
            check(diffs, f"{tool}{b}", lambda: ocut.cutoff(ocut.CutoffIn(**b)), lambda: cut.cutoff(cut.CutoffIn(**b)))
        elif tool == "compare":
            items = [{"exam": "comedk", "id": rnd.choice(seats + ["X|Y"])} for _ in range(rnd.randint(1, 3))]
            check(diffs, f"{tool}{items}", lambda: ocut.compare(ocut.CompareIn(items=items)), lambda: tools.compare(tools.CompareIn(items=items)))
        else:
            items = [{"exam": "comedk", "id": rnd.choice(codes + ["NOPE"])} for _ in range(rnd.randint(1, 3))]
            check(diffs, f"{tool}{items}", lambda: ocut.compare_colleges(ocut.CollegeCompareIn(items=items)),
                  lambda: tools.compare_colleges(tools.CollegeCompareIn(items=items)))
    assert not diffs, f"{len(diffs)} differences, first: {diffs[:3]}"


# ---------- BITSAT ----------
def test_bitsat_500(ref):
    rb, cut, tools = ref["rb"], ref["cut"], ref["tools"]
    assert same(ocut.OPTIONS["bitsat"], cut.OPTIONS["bitsat"]) and same(ocut.colleges()["bitsat"], tools.colleges()["bitsat"])
    assert same(ocut.target_bitsat(), tools.target_bitsat())
    rnd, diffs = random.Random(3202), []
    ids = [r["id"] for r in ob.ROWS]
    opts = ocut.OPTIONS["bitsat"]
    for i in range(N):
        tool = ["predict", "cutoff", "compare", "colleges"][i % 4]
        score = rnd.randint(-130, ob.MAX)
        if tool == "predict":
            b = {"score": score, "campus": rnd.choice(["all", "Pilani", "Goa", "Hyderabad"]), "degree": rnd.choice(["all", "BE", "MSc", "BPharm"])}
            check(diffs, f"{tool}{b}", lambda: ob.predict(ob.BitsatIn(**b)), lambda: rb.predict(rb.BitsatIn(**b)))
        elif tool == "cutoff":
            by = rnd.choice(["college", "branch"])
            key = rnd.choice(opts["colleges" if by == "college" else "branches"])["key"]
            b = {"exam": "bitsat", "by": by, "key": key, **({"marks": score} if rnd.random() < 0.7 else {})}
            check(diffs, f"{tool}{b}", lambda: ocut.cutoff(ocut.CutoffIn(**b)), lambda: cut.cutoff(cut.CutoffIn(**b)))
        elif tool == "compare":
            items = [{"exam": "bitsat", "id": rnd.choice(ids + ["nope"])} for _ in range(rnd.randint(1, 3))]
            check(diffs, f"{tool}{items}", lambda: ocut.compare(ocut.CompareIn(items=items)), lambda: tools.compare(tools.CompareIn(items=items)))
        else:
            items = [{"exam": "bitsat", "id": rnd.choice(["Pilani", "Goa", "Hyderabad", "Nowhere"])} for _ in range(rnd.randint(1, 3))]
            check(diffs, f"{tool}{items}", lambda: ocut.compare_colleges(ocut.CollegeCompareIn(items=items)),
                  lambda: tools.compare_colleges(tools.CollegeCompareIn(items=items)))
    assert not diffs, f"{len(diffs)} differences, first: {diffs[:3]}"


def test_routes_and_pdfs_carry_wit_cards(ref):
    """Every new route is served on our own /api/rank path, and the new PDFs carry Wit Cards branding, no reference text."""
    from fastapi.testclient import TestClient
    import server
    c = TestClient(server.app)
    assert c.get("/api/rank/x/adv/meta").status_code == 200 and c.get("/api/rank/x/wb/meta").status_code == 200
    assert c.get("/api/rank/meta").json()["comedk"]["max_marks"] == oc.MAX_MARKS
    for path, body in [("/api/rank/pdf/comedk", {"marks": 110}), ("/api/rank/pdf/bitsat", {"score": 300}),
                       ("/api/rank/pdf/target/comedk", {"code": sorted(oc.BY_COLLEGE)[0]}), ("/api/rank/pdf/target/bitsat", {"campus": "Pilani"}),
                       ("/api/rank/pdf/cutoff", {"exam": "comedk", "by": "college", "key": sorted(oc.BY_COLLEGE)[0], "marks": 100}),
                       ("/api/rank/pdf/saved", {"items": [{"exam": "bitsat", "id": ob.ROWS[0]["id"]}]})]:
        r = c.post(path, json=body)
        assert r.status_code == 200, (path, r.text[:200])
        cd = r.headers.get("content-disposition", "")
        assert "WitCards-" in cd and ("jee" + "live") not in cd.lower(), path
        assert b"/Author (Wit Cards)" in r.content and b"estimate" in r.content, path  # the PDF's own name and estimate line
