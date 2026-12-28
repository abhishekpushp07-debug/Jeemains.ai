"""P129: every served MP / PB row vs official PDFs, header-driven (p129_spot)."""
import re, pytest, p129_spot as s

REG = {"R1": "6185511c35f4", "R2": "f583d2edc228", "MOPUP": "108b52bc9fa5"}

@pytest.mark.parametrize("rnd", ["R1", "R2", "MOPUP"])
def test_mp_every_row_matches_pdf(rnd):
    assert s.sha(s.MPF[rnd]).startswith(REG[rnd])
    x = s.mp_check(rnd)
    assert x["served"] == x["groups"] and not x["bad"], x["bad"][:5]
    if rnd == "MOPUP": assert x["two_row"] == 129 and x["records"] - x["groups"] == 129

def test_mp_mopup_two_row_display_and_info():
    j = s.get("MP", round="MOPUP"); pr = j["printed_ranks"]
    assert pr["101|MBBS|GOVT · MP domicile YES|ST/X/OP|MOPUP"][0] == "268,665 · 229,261 (do rows printed)"
    assert all("(do rows printed)" in v[0] and " · " in v[0] for v in pr.values())
    assert j["info"] and "do lines" in j["info"] and j["rank_label"] == "AIR"
    assert [r["key"] for r in j["rounds"]] == ["R1", "R2", "MOPUP"]
    assert "V002_34" in j["rounds"][0]["source"] and "SR_REPORT_65" in j["rounds"][1]["source"] and "V2_93" in j["rounds"][2]["source"]

@pytest.fixture(scope="module")
def pb(): return s.pb_served()

@pytest.mark.parametrize("rnd", ["R1", "R2", "R3", "STRAY"])
def test_pb_last_rank_matches_pdf(rnd, pb):
    served, cols = pb
    x = s.pb_check(rnd, served, cols)
    # close (last rank allotted) and open must match exactly; allotted-count drift tolerated only where the
    # tester's reader could not place a record's college (reported as unknown_college)
    hard = [b for b in x["bad"] if b[0] != "val" or (b[1][5], b[1][6]) != (b[2], b[3])]
    soft = [b for b in x["bad"] if b not in hard]
    assert x["served"] > 0 and not hard, hard[:5]
    assert len(soft) <= sum(x["unknown_college"].values()), (soft, x["unknown_college"])
    assert not x["pdf_groups_not_served"]

def test_pb_rounds_labels_bds(pb):
    served, _ = pb
    j = served[("R3", "MBBS")]
    assert [r["key"] for r in j["rounds"]] == ["R1", "R2", "R3", "STRAY"] and j["final_round"] == "R3"
    assert all(r["line"].startswith("Last rank allotted") for r in j["rounds"])
    assert "Revised" in j["rounds"][1]["source"] and "AfterWeedingOut" in j["rounds"][2]["source"]
    assert all(served[(r, "BDS")]["rows"] for r in s.PBF)
