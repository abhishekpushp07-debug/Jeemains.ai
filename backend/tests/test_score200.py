"""Score 200 (backend/score200.py): the two banks' DNA reconciles with the brief, every published form keeps the paper
rules, the checker catches broken papers, and the website's answer is shaped for the phone. No network, no database."""
import random

import pytest

import score200 as s


@pytest.mark.parametrize("track", s.TRACKS)
def test_bank_reconciles(track):
    inv = s.inventory(track)
    assert inv["items"] == inv["distinct"] == inv["released"] == 1800
    assert inv["subjects"] == {"Physics": 600, "Chemistry": 600, "Mathematics": 600}
    assert (inv["mcq"], inv["numerical"]) == (1440, 360)
    assert inv["credited"] == 576
    assert inv["figures"] == {"bloodline": 599, "wingfire": 597}[track]
    want = {"bloodline": [1260, 540], "wingfire": [540, 900, 360]}[track]
    assert [b["count"] for b in inv["bands"]] == want
    assert all(m["valid"] for m in inv["mocks"]), [m for m in inv["mocks"] if not m["valid"]]
    assert all(m["credited"] == [8, 8, 8] for m in inv["mocks"])


@pytest.mark.parametrize("track", s.TRACKS)
def test_published_forms_recognised(track):
    d = s.dna(track)
    for m in range(1, 25):
        r = s.check(track, d["published"][m])
        assert r["valid"] and r["mode"] == "published" and r["published_mock"] == m


def test_band_edges_are_exact():
    bl, wf = s.dna("bloodline"), s.dna("wingfire")
    assert s.band_of(bl, 49.99) == 0 and s.band_of(bl, 50.0) == 1 and s.band_of(bl, 60.0) == 1 and s.band_of(bl, 60.01) == -1
    assert s.band_of(wf, 55.0) == -1 and s.band_of(wf, 55.01) == 0 and s.band_of(wf, 65.0) == 1 and s.band_of(wf, 80.0) == 2 and s.band_of(wf, 85.0) == 2


def test_broken_papers_are_caught():
    d = s.dna("bloodline")
    one = d["published"][1]
    assert "exactly 75" in s.check("bloodline", one[:74])["problems"][0]
    assert any("Repeated" in p for p in s.check("bloodline", one[:74] + one[:1])["problems"])
    r = s.check("bloodline", one[:74] + ["WF-01-01"])
    assert not r["valid"] and any("other series" in p for p in r["problems"])
    r = s.check("bloodline", list(reversed(one)))
    assert not r["valid"] and any("must all be Physics" in p for p in r["problems"])
    r = s.check("bloodline", [one[1], one[0], *one[2:]])  # the same 75, two swapped: not a new paper
    assert r["mode"] == "generated" and any("Same 75 questions as published Mock 1" in p for p in r["problems"])


def test_generated_paper_on_a_recipe_passes():
    """Swap every question of Mock 5 for another mock's question of the same subject, format, chapter, score bin and
    figure credit: the recipe holds, so a generated paper against Mock 5 is valid (routes allowing)."""
    d = s.dna("wingfire")
    form = d["published"][5]
    used, out = set(form), []
    rnd = random.Random(7)
    for k, qid in enumerate(form):
        a = d["by_id"][qid]
        taken = {d["by_id"][x]["rt"] for x in out} | {d["by_id"][x]["rt"] for x in form[k + 1:]}  # a kept original keeps its route
        twins = [i for i in d["items"] if i["mock"] != 5 and i["id"] not in used and i["s"] == a["s"] and i["f"] == a["f"] and i["ch"] == a["ch"]
                 and s.bin_of(d, i["sc"]) == s.bin_of(d, a["sc"]) and s.band_of(d, i["sc"]) == s.band_of(d, a["sc"]) and i["cr"] == a["cr"]
                 and i["rt"] not in taken]
        pick = rnd.choice(twins)["id"] if twins else qid
        used.add(pick)
        out.append(pick)
    r = s.check("wingfire", out, reference=5)
    assert r["mode"] == "generated"
    assert not r["cells"], r["cells"][:3]
    assert r["valid"], r["problems"]


def test_shape_track():
    assert s.shape_track(None) == {"ready": False, "mocks": [{"n": n, "state": "soon"} for n in range(1, 25)], "fresh_open": False, "fresh": []}
    w = {"open": True, "generated": {"open": True}, "fresh": [{"set_id": "f1", "reference_mock": 7, "attempt": None}], "mocks": [
        {"n": 1, "set_id": "p1", "attempt": {"id": "a1", "status": "submitted", "score": 168, "maximum": 300, "result_available": True}},
        {"n": 2, "set_id": "p2", "attempt": {"id": "a2", "status": "in_progress", "remaining_seconds": 4000}},
        {"n": 3, "set_id": "p3", "attempt": {"id": "a3", "status": "submitted", "score": 99, "maximum": 300, "result_available": False}},
        {"n": 4, "set_id": "p4"}, {"n": 4, "set_id": "dup"}, {"n": 30, "set_id": "x"}, {"n": 5, "set_id": "bad id!"}]}
    o = s.shape_track(w)
    assert o["ready"] and o["fresh_open"] and o["fresh"] == [{"paper": "f1", "reference": 7, "state": "start"}]
    assert o["mocks"][0] == {"n": 1, "paper": "p1", "state": "done", "attempt": "a1", "score": 168, "max": 300}
    assert o["mocks"][1] == {"n": 2, "paper": "p2", "state": "resume", "attempt": "a2", "left": 4000}
    assert o["mocks"][2] == {"n": 3, "paper": "p3", "state": "done", "attempt": "a3"}  # no score before the result is out
    assert o["mocks"][3] == {"n": 4, "paper": "p4", "state": "start"}
    assert o["mocks"][4] == {"n": 5, "state": "soon"} and len(o["mocks"]) == 24
    assert not s.shape_track({**w, "open": False})["ready"]
    # the website's other likely names for the same fields
    o = s.shape_track({"open": True, "mocks": [{"mock_no": 2, "paper_id": "pp2", "attempt": {"id": "x2", "state": "in_progress"}}]})
    assert o["mocks"][1] == {"n": 2, "paper": "pp2", "state": "resume", "attempt": "x2"}
    assert s.shape_track({"open": True, "mocks": [{"n": "3", "set_id": "p3"}]})["mocks"][2] == {"n": 3, "paper": "p3", "state": "start"}
