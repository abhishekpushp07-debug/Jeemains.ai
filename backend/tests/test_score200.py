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
    """The website's own series page (05_SCORE200_CONNECTION.md, section 2), as the phone draws it."""
    soon = {"ready": False, "mocks": [{"n": n, "state": "soon"} for n in range(1, 25)], "fresh_open": False, "fresh": []}
    assert s.shape_track(None) == soon
    now = 1_800_000_000.0

    def row(n, open_=True, pid=None, mine=None):
        return {"mock": n, "title": f"Mock {n}", "open": open_, "paper_id": pid, "mine": mine}

    w = {"series": "bloodline", "live": True, "weightage_on": True, "server_now": now,
         "rules": {"questions": 75, "minutes": 180, "correct": 4, "wrong": -1, "skipped": 0},
         "phases": [{"label": "01-04 · Accuracy baseline", "mocks": [
             row(1, pid="s200-bl-01-r1", mine={"attempt_id": "a1", "status": "completed", "summary": {"score": 150}, "best": 168, "deadline": now - 99}),
             row(2, pid="s200-bl-02-r1", mine={"attempt_id": "a2", "status": "active", "deadline": now + 4000, "best": None}),
             row(3, pid="s200-bl-03-r1", mine={"attempt_id": "a3", "status": "active", "deadline": now - 1, "best": None}),
             row(4, pid="s200-bl-04-r1")]},
             {"label": "05-08 · Fluency", "mocks": [row(5, open_=False), row(6, pid="bad id!"), row(7, open_=False, pid="s200-bl-07-r1")]}],
         "live_mocks": [1, 2, 3, 4],
         "weightage": [{"paper_id": "s200w-bl-abc", "title": "Bloodline · Weightage Precised Mock #2 · Mock 07 recipe", "mock": 7, "number": 2, "mine": None},
                       {"paper_id": "s200w-bl-def", "mock": 3, "number": 1, "mine": {"attempt_id": "a9", "status": "completed", "best": 212.5}}]}
    o = s.shape_track(w)
    assert o["ready"] and o["fresh_open"] and len(o["mocks"]) == 24
    assert o["mocks"][0] == {"n": 1, "paper": "s200-bl-01-r1", "state": "done", "attempt": "a1", "score": 168, "max": 300}  # the best, not the last
    assert o["mocks"][1] == {"n": 2, "paper": "s200-bl-02-r1", "state": "resume", "attempt": "a2", "left": 4000}
    assert o["mocks"][2] == {"n": 3, "paper": "s200-bl-03-r1", "state": "done", "attempt": "a3"}  # its clock ran out: Result, no score yet
    assert o["mocks"][3] == {"n": 4, "paper": "s200-bl-04-r1", "state": "start"}
    assert [m["state"] for m in o["mocks"][4:8]] == ["soon"] * 4  # not open, a bad id, open:false with a paper id, absent
    assert o["fresh"] == [{"paper": "s200w-bl-abc", "reference": 7, "number": 2, "state": "start"},
                          {"paper": "s200w-bl-def", "reference": 3, "number": 1, "state": "done", "attempt": "a9", "score": 212.5, "max": 300}]
    assert s.shape_track({**w, "live": False}) == soon
    assert s.shape_track({**w, "weightage_on": False})["fresh_open"] is False
    assert s.shape_track({**w, "rules": {"questions": 75, "correct": 4}, "server_now": None})["mocks"][3]["state"] == "start"


def test_owner_notes_name_the_wing_fire_figure():
    # The website's pack §6.2: WF-06-23 has a figure in the PDF the text does not list (598 vs 597); the owner page says so.
    wf, bl = s.inventory("wingfire"), s.inventory("bloodline")
    assert wf["figures"] == 597 and wf["credited"] == 576
    assert len(wf["notes"]) == 1 and "WF-06-23" in wf["notes"][0] and "598" in wf["notes"][0] and "597" in wf["notes"][0]
    assert bl["notes"] == []
