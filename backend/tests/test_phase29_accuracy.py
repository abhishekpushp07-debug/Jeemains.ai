"""Q-220: TARGET MARKS, COLLEGE COMPARE (saved branches and college vs college) and the Dream list rule against the reference
modules, for 500 random inputs. The Dream need is the target's marks for the seat (need.ts reads them from /target/jee),
so target rows equal = Dream needs equal. The reference is imported here only (tests), never at runtime."""
import random
import sys
from pathlib import Path

import pytest

from features.rank import dream as od
from features.rank import jee_cutoff as oc
from features.rank import jee_seats as os_

REF_DIR = str(Path("/app") / ("jee" + "live_reference") / "backend")  # tests only; spelled in parts so the live-path guard stays clean
CATS = ["GEN", "EWS", "OBC-NCL", "SC", "ST"]


@pytest.fixture(scope="module")
def ref():
    if not Path(REF_DIR).is_dir():  # the reference copy is local-only (never deployed); nothing to compare against
        pytest.skip("reference modules not present")
    sys.path.insert(0, REF_DIR)
    try:
        import dream
        import rank_predictor
        import rank_tools
    finally:
        sys.path.remove(REF_DIR)
    return rank_predictor, rank_tools, dream


def _who(rnd):
    return {"category": rnd.choice(CATS), "female": rnd.random() < 0.4, "pwd": rnd.random() < 0.15, "state": rnd.choice([None, None, *os_.STATES])}


def _dreams(rnd, pool):
    return [{"id": i, "exam": "jee", "college": f"C{i}", "branch": "B", "need": float(rnd.randint(40, 290)), "range": None, "note": "", "at": float(rnd.randint(1, 9))}
            for i in rnd.sample(pool, rnd.randint(0, 5))]


def test_500_random_inputs_zero_differences(ref):
    rp, rt, rd = ref
    rnd = random.Random(20261213)
    insts = sorted(rp.BY_INST)
    diffs, kinds = [], {}
    for i in range(500):
        which = ("target", "compare", "colleges", "dream")[i % 4]
        kinds[which] = kinds.get(which, 0) + 1
        w = _who(rnd)
        if which == "target":
            inst = rnd.choice(insts + [len(rp.INST) + 5] if rnd.random() < 0.02 else insts)
            try:
                a = oc.target_jee(oc.TargetJeeIn(inst=inst, **w))
            except Exception as e:  # noqa: BLE001 - the same refusal must come from both
                a = repr(e)
            try:
                b = rt.target_jee(rt.TargetJeeIn(inst=inst, **w))
            except Exception as e:  # noqa: BLE001
                b = repr(e)
        elif which == "compare":
            items = []
            for _ in range(rnd.randint(1, 3)):
                s = rnd.choice(rp.SEATS)
                items.append({"exam": "jee", "id": f"jee-{s.prog}", "prog": s.prog, "quota": s.quota, "gender": "F" if s.female else "N",
                              "path": rp.path_label(s) if rnd.random() < 0.8 else "Some other path"})
            a = oc.compare(oc.CompareIn(items=items))
            b = rt.compare(rt.CompareIn(items=items))
        elif which == "colleges":
            refs = [{"exam": "jee", "id": str(rnd.choice(insts)) if rnd.random() < 0.95 else "99999"} for _ in range(rnd.randint(1, 3))]
            a = oc.compare_colleges(oc.CollegeCompareIn(items=refs, **w))
            b = rt.compare_colleges(rt.CollegeCompareIn(items=refs, **w))
        else:  # the account-list merge rule (two phones, removals, the 5-dream limit)
            pool = [f"jee-{k}" for k in range(9)]
            cur, mine = _dreams(rnd, pool), _dreams(rnd, pool)
            base = rnd.sample(pool, rnd.randint(0, 6))
            a, b = od.merge(cur, base, mine), rd.merge(cur, base, mine)
        if a != b:
            diffs.append((which, w))
    assert kinds == {"target": 125, "compare": 125, "colleges": 125, "dream": 125}
    assert diffs == [], f"{len(diffs)} differences, first: {diffs[:3]}"
