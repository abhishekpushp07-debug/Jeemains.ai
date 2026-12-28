"""P130b Q-13052 / JRN-13051..13055: andaza cells vs tester's own parse of owner doc section 7 (+ rules), labels, no mixing."""
import re, json, pytest, p130b_andaza as a

@pytest.fixture(scope="module")
def cmp(): return a.compare()

def test_csv_parse_sane():
    cells, bad = a.cells()
    assert not bad and len(cells) == 740

def test_every_served_andaza_cell_equals_csv(cmp):
    assert cmp["n"] == 328, cmp["by"]
    assert cmp["by"] == {"UP": 226, "GJ": 34, "KA": 27, "RJ": 26, "TN": 9, "MH": 3, "PB": 2, "WB": 1}
    # TN names where the builder dropped the duplicated city (Theni GMC, Theni) are matched by college only
    csv, _ = a.cells()
    for k in cmp["unmatched"]:
        hits = [c for c in csv if c["state"] == k[0] and a.norm(c["college"]) == k[1] and c["round"] == k[4] and c["cat"] == k[5]]
        assert len(hits) == 1, k
    # only cells with ONE printed side and no rule may be shown as low == high (doc defines no derivation for them)
    hard = [d for d in cmp["diffs"] if not (d[2][0] is None and d[1][0] == d[1][1] == d[2][1])]
    assert not hard, hard[:5]

def test_tn_labels():
    for x in a.served("TN")["andaza"]:
        assert x["air_low"] == a.r100(x["low"] * 11) and x["air_high"] == a.r100(x["high"] * 14.5)
        assert x["air_label"] == "Andaza AIR (state rank se convert kiya gaya)" and x["rank_type"] == "TN_MERIT"

REJECTED = [179936, 79056, 32397, 42320, 2989]
def test_section5_values_never_served():
    for s in a.STATES:
        j = a.served(s)
        for x in j.get("andaza") or []:
            assert x["low"] not in REJECTED and x["high"] not in REJECTED, (s, x)
            assert "2026" not in json.dumps(x), x

def test_chip_and_tap_text():
    for s in ["UP", "GJ", "KA"]:
        j = a.served(s); assert j["status"] == "andaza" and j["andaza"]
        for x in j["andaza"]:
            assert x["chip"] == "Andaza · official nahi" and x["tap"].startswith("Yeh official PDF se nahi hai")
            assert x["low"] and x["high"] and x["low"] <= x["high"] and x["tier"] and x["sites"]

def test_tn_never_mixed_with_official():
    for x in a.served("TN")["andaza"]:
        j = a.served("TN", round=x["round"])
        same = [r for r in j["rows"] if r[0] == x["code"] and r[1] == x["course"] and r[3] in x["cats"] and r[4] == x["round"] and r[2].startswith("Government Quota")]
        assert not same, (x["college"], same)

def test_no_state_empty():
    for s in a.STATES:
        j = a.served(s)
        assert j.get("rows") or j.get("andaza") or j.get("status") == "not_published", s
