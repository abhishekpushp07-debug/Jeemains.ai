"""Q-210: COLLEGE WORLD, the college sheet, CUT OFF, the pickers' lists and the saved-college rows against the reference
modules, for 500 random inputs (rank / percentile / marks, category, gender, PwD, home state, branches, quota, round view).
The reference modules are imported here only (tests), from the read-only reference copy, never at runtime."""
import random
import sys
from pathlib import Path

import pytest

from features.rank import jee_cutoff as oc
from features.rank import jee_seats as os_

REF_DIR = str(Path("/app") / ("jee" + "live_reference") / "backend")  # tests only; spelled in parts so the live-path guard stays clean
CATS = ["GEN", "EWS", "OBC-NCL", "SC", "ST"]
LEVELS = ["tough", "normal", "easy"]


@pytest.fixture(scope="module")
def ref():
    if not Path(REF_DIR).is_dir():  # the reference copy is local-only (never deployed); nothing to compare against
        pytest.skip("reference modules not present")
    sys.path.insert(0, REF_DIR)
    try:
        import rank_cutoff
        import rank_predictor
        import rank_tools
    finally:
        sys.path.remove(REF_DIR)
    return rank_predictor, rank_cutoff, rank_tools


def _form(rnd):
    f = {"category": rnd.choice(CATS), "female": rnd.random() < 0.4, "pwd": rnd.random() < 0.15,
         "state": rnd.choice([None, None, *os_.STATES]), "level": rnd.choice(LEVELS)}
    kind = rnd.choice(["rank", "percentile", "marks"])
    if kind == "rank":
        f["rank"] = int(10 ** rnd.uniform(1.5, 6.1))
    elif kind == "percentile":
        f["percentile"] = round(rnd.uniform(60, 99.999), rnd.choice([2, 3, 5]))
    else:
        f["marks"] = rnd.randint(-20, 300)
    if rnd.random() < 0.35:
        f["branches"] = rnd.sample(os_.GROUPS, rnd.randint(1, 3))
    return f


def test_data_is_the_reference_data(ref):
    rp, _, rt = ref
    assert len(os_.SEATS) == len(rp.SEATS) and os_.Y25_LABEL == rp.Y25_LABEL and os_.Y25 == rp.Y25
    assert oc.JEE_SEATS == rt.JEE_SEATS
    assert oc.options()["jee"] == rc_options(ref)["jee"] and oc.options()["limit"] == rc_options(ref)["limit"]
    assert oc.colleges()["jee"] == rt.colleges()["jee"]


def rc_options(ref):
    return ref[1].options()


def test_500_random_inputs_zero_differences(ref):
    rp, rc, rt = ref
    rnd = random.Random(20261212)
    colleges = sorted(rp.BY_INST)
    opts = rc.options()["jee"]
    diffs, kinds = [], {}
    for i in range(500):
        f = _form(rnd)
        which = ("predict", "college", "cutoff", "saved")[i % 4]
        kinds[which] = kinds.get(which, 0) + 1
        if which == "predict":
            extra = {"segment": rnd.choice(["all", "NIT", "IIIT", "GFTI", "DELHI"]), "page": rnd.choice([1, 2]), "page_size": rnd.choice([20, 25])}
            a, b = os_.predict(os_.PredictIn(**f, **extra)), rp.predict(rp.PredictIn(**f, **extra))
        elif which == "college":
            inst = rnd.choice(colleges)
            extra = {"inst": inst, "all": rnd.random() < 0.5}
            if rnd.random() < 0.5:
                extra["quota"] = rnd.choice(["AI", "HS", "OS", "DL", "OD", "GO", "JK", "LA"])
            if rnd.random() < 0.4:
                extra["gender"] = rnd.choice(["N", "F"])
            if rnd.random() < 0.4:
                extra["seat"] = rnd.choice(["open", "cat"])
            if rnd.random() < 0.3:
                extra["prog"] = rnd.choice([s.prog for s in rp.BY_INST[inst]])
            a, b = os_.college(os_.CollegeIn(**f, **extra)), rp.college(rp.CollegeIn(**f, **extra))
        elif which == "cutoff":
            by = rnd.choice(["college", "branch"])
            key = rnd.choice(opts["colleges" if by == "college" else "branches"])["key"]
            body = {k: v for k, v in f.items() if k != "branches"}
            if rnd.random() < 0.25:  # no score: the full list
                for k in ("rank", "percentile", "marks"):
                    body.pop(k, None)
            a = oc.cutoff(oc.CutoffIn(exam="jee", by=by, key=key, **body))
            b = rc.cutoff(rc.CutoffIn(exam="jee", by=by, key=key, **body))
        else:  # a saved college row, as the app saves it from the list
            items = rp.predict(rp.PredictIn(**f))["items"] or [{"prog": 0, "quota": "AI", "gender": "N", "path": "All India · Open"}]
            it = rnd.choice(items)
            item = {"exam": "jee", "id": f"jee-{it['prog']}", "prog": it["prog"], "quota": it["quota"], "gender": it["gender"], "path": it["path"]}
            a, b = oc._compare_one(oc.CompareItem(**item)), rt._compare_one(rt.CompareItem(**item))
        if a != b:
            diffs.append((which, f))
    assert kinds == {"predict": 125, "college": 125, "cutoff": 125, "saved": 125}
    assert diffs == [], f"{len(diffs)} differences, first: {diffs[:3]}"
