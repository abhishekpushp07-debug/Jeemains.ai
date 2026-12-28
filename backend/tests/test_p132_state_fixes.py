# Iteration 132 fixes: KL P3 column order (full-row vs PDF), BR per-round sources, BR empty-category rounds, MH unchanged
import os, sys, subprocess, re
import pytest, requests
from dotenv import load_dotenv

load_dotenv('/app/mobile/.env')
BASE_URL = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/')
B = f"{BASE_URL}/api/rank/neet/state"
sys.path.insert(0, "/app/backend/e1_tests")
from p126_spot import kl_table, txt, KLF  # noqa


def get(**p):
    r = requests.get(B, params=p, timeout=60)
    assert r.status_code == 200
    return r.json()


# KL: every served row of every phase must equal the PDF cell under the header's column
@pytest.mark.parametrize("rnd", ["P1", "P2", "P3"])
def test_kl_full_rows_match_pdf(rnd):
    if not os.path.exists("/tmp/p126/" + KLF[rnd]):
        pytest.skip("pdf missing")
    d = get(state="KL", course="MBBS", round=rnd)
    tab = kl_table(txt(KLF[rnd]))
    bad, miss = [], 0
    for r in d["rows"]:
        q = {"Government": "G", "Self-financing": "S"}.get(r[2], r[2][0])
        v = tab.get((r[1], r[0], q, r[3]))
        if v is None:
            miss += 1
        elif v != str(r[5]):
            bad.append((r, v))
    print(rnd, "rows", len(d["rows"]), "mismatch", len(bad), "unparsed", miss)
    assert len(d["rows"]) > 100
    assert not bad, bad[:10]


def test_kl_p3_alp_gov():
    d = get(state="KL", course="MBBS", round="P3")
    m = {r[3]: r[5] for r in d["rows"] if r[0] == "ALP" and r[2] == "Government"}
    assert (m["BH"], m["LA"], m["DV"], m["VK"]) == (1242, 2103, 5062, 1392)
    assert [x["key"] for x in d["rounds"]] == ["P1", "P2", "P3"]
    assert all(x.get("title") and x.get("dated") and x.get("source") for x in d["rounds"])
    assert len({x["source"] for x in d["rounds"]}) == 3


def test_br_round_sources():
    d = get(state="BR", course="MBBS")
    assert d["label"] == "State quota 85 % · BCECEB · 2025"
    rs = {r["key"]: r for r in d["rounds"]}
    print({k: (v["label"], v.get("title"), v.get("dated"), v.get("source")) for k, v in rs.items()})
    exp = {"R1": "UGMAC25_FALT", "R2": "UGMAC25_SOCRANK", "R3": "REV_UGMAC25_TOCRANK", "STRAY": "UGMAC25_SVR_OCRANK"}
    for k, s in exp.items():
        assert k in rs, k
        assert s in (rs[k].get("title", "") + rs[k].get("source", "")), (k, rs[k])
    assert "24-08-2025" in rs["R1"]["dated"] and "22-09-2025" in rs["R2"]["dated"]


def test_br_ur_female_no_stray_rows():
    d = get(state="BR", course="MBBS", category="UR · FEMALE")
    assert d["status"] == "ok"
    rounds = {r[4] for r in d["rows"]}
    print("UR FEMALE rounds with rows:", rounds)
    assert "STRAY" not in rounds and rounds


def test_mh_unchanged():
    d = get(state="MH", course="MBBS", category="OPEN")
    assert d["status"] == "ok" and len(d["rows"]) > 0
    assert d["rounds"][0]["key"] == "R1" and d["final_round"] == "S1"  # P127: every proven MH round
