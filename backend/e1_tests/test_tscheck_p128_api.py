import re, subprocess, httpx, pytest
B = "http://localhost:8001/api/rank/neet/state"
def get(**p): return httpx.get(B, params={"state": "TN", **p}, timeout=30)
Q = [{}, {"round": "R1"}, {"round": "R2"}, {"round": "R3"}, {"round": "STRAY"}, {"course": "BDS"}, {"course": "BDS", "round": "R2"}]
@pytest.mark.parametrize("q", Q)
def test_tn_rows_source_privacy(q):
    r = get(**q); assert r.status_code == 200; j = r.json(); assert j["status"] == "ok" and j["rows"]
    rk = {x["key"]: x for x in j["rounds"]}
    for row in j["rows"]:
        assert row[4] in rk and rk[row[4]]["source"].startswith("https://tnmedicalselection.net/")
        assert rk[row[4]]["title"].startswith("Selection Committee, Tamil Nadu")
    assert not re.search(r"25UG\d+", r.text) and not re.search(r"\b\d{10}\b", r.text)
    assert "arno" not in r.text.lower()
def test_tn_groups_rounds_labels():
    j = get().json()
    assert [x["key"] for x in j["rounds"]] == ["R1", "R2", "R3", "STRAY"] and j["final_round"] == "R3"
    g = {}
    for c in ["MBBS", "BDS"]:
        for x in get(course=c).json()["rows"]: g.setdefault(x[2].split(" · ")[0], set()).add(x[4])
    assert g["Government Quota"] == {"R2", "R3"} and g["7.5 % Govt school reservation"] == {"R2"}
    assert g["Management Quota"] == {"R1", "R2", "STRAY"}
    assert j["close_label"] == "Last rank allotted" and j["info"] == "TN list candidate ki community chhaapti hai, seat ki category nahi"
    assert "cut-off" not in (j["close_label"] + j["legend"]).lower() and j["rank_label"] == "TN merit rank (state)"
    assert {"OC", "BC", "BCM", "MBC&DNC", "SC", "SCA", "ST"} <= set(j["categories"])
def test_tn_75_separate_and_suffix_kept():
    j = get().json()
    for k, v in j["printed_ranks"].items(): assert any(re.fullmatch(r"\d+[A-Z]", s) for s in v)
    assert "TN068|MBBS|7.5 % Govt school reservation|SC|R2" in j["printed_ranks"]
    assert not [x for x in j["rows"] if "7.5" in x[2] and x[4] != "R2"]
# iteration_151: superseded by P130b/P130c (root-approved). A state with no official file now serves an "andaza" estimate,
# clearly marked (source_kind andaza, chip "Andaza · official nahi"), never official rows; RJ is official since P130b.
def _off_ok(j):
    return j["link"].startswith("https://") and "rows" not in j and (j["status"] == "not_published" or (j["status"] == "andaza" and j["source_kind"] == "andaza" and "official nahi" in j["chip"]))
def test_ka_not_published():
    j = httpx.get(B, params={"state": "KA"}).json(); assert _off_ok(j), j.get("status")
@pytest.mark.parametrize("q", [{"state": "ZZ"}, {"state": "TN", "round": "R9"}, {"state": "TN", "course": "XX"}, {"state": "TN", "round": "S1"}])
def test_unknown_never_500(q): assert httpx.get(B, params=q).status_code < 500
@pytest.mark.parametrize("q", ["state=TN", "state=TN&course=BDS", "state=TN&round=R2"])
def test_size_gz(q):
    o = subprocess.run(["curl", "-s", "--compressed", "-o", "/dev/null", "-w", "%{size_download}", f"{B}?{q}"], capture_output=True, text=True).stdout
    assert int(o) <= 60 * 1024, o
