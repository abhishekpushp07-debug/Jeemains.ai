"""P130 JRN-13001: Delhi (MCC DU / IP / CW) rows present in the MCC round PDFs whose SHA-256 is served/registered."""
import pytest, p130_dl as d, p130b_andaza as a

def test_label_rounds_sha():
    j = a.served("DL")
    assert j["status"] == "ok" and j["label"] == "MCC · Delhi quota (DU / GGSIPU) · AIR"
    assert [x["key"] for x in j["rounds"]][:4] == ["R1", "R2", "R3", "STRAY"]
    for f in j["source"]["files"]:
        assert d.sha(f["round"]) == f["sha256"], f["round"]
    assert all(x["source"].startswith("https://cdnbbsr.s3waas.gov.in/") for x in j["rounds"])

def test_every_dl_row_in_round_pdf():
    tot, bad = 0, []
    for rnd in d.ROUNDS:
        B = d.blocks_by_rank(rnd)
        for c in ["MBBS", "BDS"]:
            k = a.served("DL", round=rnd, course=c)
            names = {x: v["official"] for x, v in k.get("colleges", {}).items()}
            for x in [x for x in k.get("rows", []) if x[4] == rnd]:
                tot += 1
                if not d.row_ok(B, x, names[x[0]]): bad.append(x)
    assert tot >= 30 and not bad, (tot, bad[:5])
