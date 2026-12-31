import re, subprocess, httpx, pytest
B = "http://localhost:8001/api/rank/neet/state"
Q = [{"state": s} for s in ["MH", "WB", "KL", "BR"]] + [{"state": "MH", "round": "R2"}, {"state": "MH", "round": "BS1", "course": "BDS"},
     {"state": "WB", "round": "R3"}, {"state": "KL", "round": "P3"}, {"state": "BR", "round": "STRAY"}, {"state": "WB", "course": "BDS"}]
@pytest.mark.parametrize("q", Q)
def test_rows_have_source_and_private(q):
    r = httpx.get(B, params=q, timeout=30); assert r.status_code == 200; j = r.json(); assert j["status"] == "ok"
    rk = {x["key"]: x for x in j["rounds"]}
    for row in j["rows"]:
        assert row[4] in rk and rk[row[4]]["source"].startswith("https://") and (rk[row[4]].get("line") or rk[row[4]].get("title"))
    s = r.text.lower(); assert "sq2025_hints" not in s and "applno" not in s and "roll" not in s
    assert not re.search(r"\b\d{10}\b", r.text) and not re.search(r"\b2511202\d{6}\b", r.text)
def test_mh_rounds_and_bds_strays():
    m = [x["key"] for x in httpx.get(B, params={"state": "MH"}).json()["rounds"]]
    b = [x["key"] for x in httpx.get(B, params={"state": "MH", "course": "BDS"}).json()["rounds"]]
    assert m == ["R1", "R2", "R3", "S1", "S2", "S3"] and b == m + ["BS1", "BS2", "BS3"]
    assert httpx.get(B, params={"state": "MH", "round": "BS1"}).json()["status"] == "not_published"
def test_wb_meta():
    j = httpx.get(B, params={"state": "WB"}).json()
    assert j["close_label"] == "Last rank allotted" and [x["key"] for x in j["rounds"]] == ["R1", "R2", "R3"]
    assert all(x["title"].startswith(f"WBMCC · Round {i} · 2025") for i, x in enumerate(j["rounds"], 1))
    assert "State Quota" in j["quotas"] and "OBC-A (Non-Creamy Layer)" in j["categories"]
def test_br_round_sources():
    rk = {x["key"]: x for x in httpx.get(B, params={"state": "BR"}).json()["rounds"]}
    for k, doc in [("R2", "SOCRANK"), ("R3", "REV_UGMAC25_TOCRANK"), ("STRAY", "SVR_OCRANK")]:
        assert doc in rk[k]["title"] and doc in rk[k]["source"] and rk[k]["title"].startswith("BCECEB") and rk[k]["dated"]
# iteration_151: superseded by P130b/P130c (root-approved). A state with no official file now serves an "andaza" estimate,
# clearly marked (source_kind andaza, chip "Andaza · official nahi"), never official rows; RJ is official since P130b.
def _off_ok(j):
    return j["link"].startswith("https://") and "rows" not in j and (j["status"] == "not_published" or (j["status"] == "andaza" and j["source_kind"] == "andaza" and "official nahi" in j["chip"]))
def test_gj_not_published():
    j = httpx.get(B, params={"state": "GJ"}).json(); assert _off_ok(j), j.get("status")
@pytest.mark.parametrize("q", [{"state": "ZZ"}, {"state": "WB", "round": "R9"}, {"state": "MH", "course": "XX"}, {}, {"state": "<script>"}])
def test_unknown_never_500(q):
    assert httpx.get(B, params=q).status_code < 500
@pytest.mark.parametrize("q", ["state=WB", "state=MH", "state=MH&course=BDS"])
def test_size_gz(q):
    o = subprocess.run(["curl", "-s", "--compressed", "-o", "/dev/null", "-w", "%{size_download}", f"{B}?{q}"], capture_output=True, text=True).stdout
    assert int(o) <= 60 * 1024, o
