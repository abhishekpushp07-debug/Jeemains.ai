"""Phase 62 retest (iteration 102): card-face chips and NEET-plus grounding retirements."""
import httpx
B = "http://localhost:8001/api/witcards"


def _card(ch, cid):
    return next(x for x in httpx.get(f"{B}/chapter/{ch}", timeout=60).json()["cards"] if x["id"] == cid)


def test_chips_meaningful():
    bad = {}
    for ch, cid in [("jee-math-11-permutations-and-combinations", "wc-math11-pac-v3-042"),
                    ("neet-bio-12-biodiversity-and-conservation", "wc-bio12-bac-v3-072"),
                    ("neet-bio-12-organisms-and-populations", "wc-bio12-oap-v3-012"),
                    ("jee-math-12-inverse-trigonometric-functions", "wc-math12-itf-v3-044")]:
        try:
            s = _card(ch, cid)["figure"]["spec"]
        except StopIteration:
            continue
        chip = s.get("chip") or ""
        if chip.endswith(" d") or "Think" in chip or chip == "Individual = Sex" or (cid.endswith("044") and chip == "(0, π)"):
            bad[cid] = (s["term"], chip)
    assert not bad, bad


def test_grounding_retirements_no_false_positives():
    in_old_ncert = {"wc-bio11-soia-v3-140", "wc-bio11-soia-v3-092", "wc-bio11-mofp-v3-080",
                    "wc-bio11-mofp-v3-081", "wc-bio11-mofp-v3-092", "wc-bio11-mofp-v3-077"}
    got = set()
    for ch in ("neet-bio-11-structural-organisation-in-animals", "neet-bio-11-morphology-of-flowering-plants"):
        r = httpx.get(f"{B}/retired", params={"chapter": ch, "reason": "grounding"})
        assert r.status_code == 200
        got |= {x["id"] for x in r.json()["cards"]}
    assert not (got & in_old_ncert), sorted(got & in_old_ncert)
