"""P130b Q-13055 / JRN-13056: Rajasthan official rounds vs archived board PDFs (tester's own position reader)."""
import json, pytest, p130b_rj as r, p130b_andaza as a

def test_register_and_board_page():
    reg = json.load(open(r.REG))["files"]
    rj = {f["url"]: f for f in reg if f["state"] == "RJ" and f["outcome"] == "fetched"}
    j = a.served("RJ")
    assert j["label"] == "NEET UG Medical & Dental Admission/Counseling Board, Rajasthan (rajugneet2025.in, archived)"
    assert "https://rajugneet2025.in/" in rj and rj["https://rajugneet2025.in/"]["doc_type"] == "index_page"
    assert j["source"]["board_page"]["url"] == "https://rajugneet2025.in/"
    for f in j["source"]["files"]:
        assert rj[f["url"]]["sha256"] == f["sha256"] == r.sha(r.FILES[f["round"]])

def test_every_served_rj_row_matches_pdf():
    tot, bad, unserved = 0, [], []
    for rnd, f in r.FILES.items():
        g, recs, badb = r.groups(f); assert not badb and len(recs) == max(1, len(recs))
        seen = set()
        for c in ["MBBS", "BDS"]:
            j = a.served("RJ", round=rnd, course=c)
            for row in j.get("rows", []):
                if row[4] != rnd: continue
                k = (row[1], r.norm(j["colleges"][row[0]]["official"]), row[2], row[3]); tot += 1; seen.add(k)
                v = g.get(k)
                if not v or (v[0], v[2]) != (row[5], row[7]): bad.append((rnd, k, row[5:], v))
        unserved += [(rnd, k) for k in g if k not in seen]
    assert tot >= 50 and not bad and not unserved, (tot, bad[:5], unserved[:5])

def test_rounds_and_andaza_chip():
    j = a.served("RJ", course="BDS")
    assert [x["key"] for x in j["rounds"]] == ["STRAY", "R5", "SPECIAL"]
    assert a.served("RJ")["andaza"] and all(x["chip"] == "Andaza · official nahi" for x in a.served("RJ")["andaza"])
