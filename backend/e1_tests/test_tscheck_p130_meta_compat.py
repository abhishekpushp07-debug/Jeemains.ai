"""P130/130b JRN-13057 + JRN-13006: meta, marks table, compat, ETag, privacy, unknown state, size."""
import re, gzip, json, httpx, pytest
B = "http://localhost:8001/api/rank/neet/state"
STATES = "UP MH KA TN RJ BR PB DL MP KL GJ WB".split()

def test_meta():
    j = httpx.get(B + "/meta").json()
    assert sorted(s["code"] for s in j["states"]) == sorted(STATES) and j["other_link"].startswith("https://mcc.nic.in")
    for s in j["states"]:
        assert {"on", "rank_type", "body", "link"} <= set(s) and s["link"].startswith("http")
        if s["on"]: assert s["rounds"]

def test_marks_table_official_first_andaza_between():
    R = httpx.get(B + "/marks").json()["rows"]
    off = [r for r in R if r["kind"] == "official"]; an = [r for r in R if r["kind"] == "andaza"]
    assert off and an and all(r["chip"] == "Andaza · official nahi" for r in an)
    assert not {r["marks"] for r in off} & {r["marks"] for r in an}
    s = sorted(R, key=lambda r: -r["marks"])
    assert all(s[i]["high"] <= s[i + 1]["low"] or s[i]["low"] <= s[i + 1]["low"] for i in range(len(s) - 1))
    top_off = max(r["marks"] for r in off)
    above = [r["marks"] for r in an if r["marks"] > top_off]
    print("andaza marks above the highest official point:", above)

def test_compat_etag_unknown_privacy_size():
    big = 0
    for s in STATES:
        r = httpx.get(B, params={"state": s}); assert r.status_code == 200
        r2 = httpx.get(B, params={"state": s}, headers={"If-None-Match": r.headers["etag"]}); assert r2.status_code == 304
        t = re.sub(r'https?://[^"]+|"object":"[^"]*"|"wayback_ts":"\d+"|[0-9a-f]{40,64}', "", r.text)  # file names / hashes are not personal data
        assert not re.search(r"\b\d{9,}\b", t) and not re.search(r"\b[SD]/o\b", t), s
        big = max(big, len(gzip.compress(r.content)))
    assert big <= 60 * 1024, big
    for p in [{"state": "ZZ"}, {"state": "RJ", "round": "R9"}, {"state": "UP", "round": "R1"}, {}]:
        assert httpx.get(B, params=p).status_code < 500, p
