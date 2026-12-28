"""Phase 126 (REQ-12601..12617, Q-12601..12606): Bihar every round + Kerala Phases 1-3 + the exact AIR->KEAM lookup."""
import gzip
import json
import subprocess

import asyncio

import httpx
import pytest
import requests

B = "http://localhost:8001/api/rank/neet/state"


class _R:
    def __init__(self, r):
        self.r = r
        self.status_code = r.status_code

    def json(self):
        return self.r.json()


@pytest.fixture
def on(monkeypatch):
    """The P126 release flag ON, in-process (the served preview keeps it OFF until the flip)."""
    from features.rank import neet_state as ns
    monkeypatch.setattr(ns, "p126_on", lambda: True)
    ns.index.cache_clear(); ns.state_data.cache_clear()
    from server import app

    def get(url, timeout=None):
        async def go():
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
                return await c.get(url.replace("http://localhost:8001", ""))
        return _R(asyncio.run(go()))
    yield get
    monkeypatch.undo()
    ns.index.cache_clear(); ns.state_data.cache_clear()
DIR = "/app/backend/data/rank/neet_state"
load = lambda s: json.loads(gzip.open(f"{DIR}/{'BR_p126' if s == 'BR' else s}.json.gz", "rt").read())


def test_bihar_r1_unchanged_and_all_rounds():  # REQ-12602
    old = json.loads(gzip.decompress(subprocess.run(["git", "show", "39116e80:backend/data/rank/neet_state/BR.json.gz"], cwd="/app", capture_output=True).stdout))
    d = load("BR")
    assert [r for r in d["rows"] if r[4] == "R1"] == old["rows"]
    assert [r["key"] for r in d["rounds"]] == ["R1", "R2", "R3", "STRAY"] and d["final_round"] == "STRAY" and d["rank_label"] == "NEET AIR"
    assert all(v == {"cells": 20, "passed": 20} for v in d["spot_check_rounds"].values())
    assert all(r[6] <= r[5] for r in d["rows"] if r[4] != "R1")  # opening <= closing as printed


def test_kerala_keam_rank_never_air():  # REQ-12604/12605
    d = load("KL")
    assert d["rank_label"] == "KEAM rank (state)" and "AIR" not in d["rank_label"]
    assert [r["key"] for r in d["rounds"]] == ["P1", "P2", "P3"] and all("final" in r["source"] for r in d["rounds"])  # provisional never served
    assert all(v == {"cells": 20, "passed": 20} for v in d["spot_check_rounds"].values())
    assert set(r[2] for r in d["rows"]) == {"Government", "Self-financing"}


def test_api_backward_compatible_and_rounds(on):  # REQ-12611/12612
    j = on(f"{B}?state=BR&course=MBBS", timeout=20).json()
    assert j["status"] == "ok" and {r[4] for r in j["rows"]} == {"R1", "R2", "R3", "STRAY"} and j["final_round"] == "STRAY"
    k = on(f"{B}?state=KL&course=MBBS&category=SM", timeout=20).json()
    assert k["status"] == "ok" and k["rank_label"] == "KEAM rank (state)" and k["lookup"]["to"] == "KEAM rank (state)" and k["final_round"] == "P3"
    assert requests.get("http://localhost:8001/api/openapi.json", timeout=20).status_code == 200


def test_exact_lookup_only_printed_rows(on):  # REQ-12606..12608
    lk = json.loads(gzip.open(f"{DIR}/KL_lookup.json.gz", "rt").read())
    assert set(lk) >= {"air", "state_rank", "source"} and all(isinstance(x, int) for x in lk["air"][:1000] + lk["state_rank"][:1000])
    a, k = lk["air"][500], lk["state_rank"][500]
    j = on(f"{B}/lookup?state=KL&air={a}", timeout=20).json()
    assert j["status"] == "ok" and j["row_air"] == a and j["rank"] == k and "Official KEAM list" in j["line"]
    j = on(f"{B}/lookup?state=KL&air={a + 1}", timeout=20).json()  # not printed -> the printed row at or below
    assert j["row_air"] <= a + 1 and j["row_air"] in lk["air"]
    assert on(f"{B}/lookup?state=MH&air=5000", timeout=20).json()["status"] == "not_published"
    if lk["air"][0] > 1:  # better than every printed row: no fake "KEAM rank" (iteration 107)
        assert on(f"{B}/lookup?state=KL&air=1", timeout=20).json()["status"] == "not_published"


def test_picker_12_states(on):  # REQ-12615
    m = on(f"{B}/meta", timeout=20).json()
    by = {s["code"]: s for s in m["states"]}
    assert set(by) == {"UP", "MH", "KA", "TN", "RJ", "BR", "PB", "DL", "MP", "KL", "GJ", "WB"}
    assert by["KL"]["on"] and by["MH"]["on"] and by["BR"]["on"]
    assert by["WB"]["on"]  # P127
    for c in ("GJ",):
        assert not by[c]["on"] and by[c]["link"].startswith("https://") and by[c]["reason"]


def test_mh_mcc_jee_snapshot_unchanged():  # Q-12606
    out = subprocess.run(["python3", "/app/memory/product/phase126/snap126.py", "diff"], capture_output=True, text=True, timeout=120).stdout
    assert "diffs 0" in out, out


def test_flag_off_serves_exactly_the_old_picker_and_bihar():  # root: nothing student-visible until the flip
    m = requests.get(f"{B}/meta", timeout=20).json()
    if json.load(open(f"{DIR}/release_p126.json"))["on"]:
        pytest.skip("flipped")
    assert [s["code"] for s in m["states"]] == ["UP", "MH", "KA", "TN", "RJ", "BR", "PB", "DL", "MP"]
    assert {r[4] for r in requests.get(f"{B}?state=BR&course=MBBS", timeout=20).json()["rows"]} == {"R1"}
    assert requests.get(f"{B}?state=KL&course=MBBS", timeout=20).json()["status"] == "not_published"


def test_iter132_kl_p3_header_order_and_full_row_zero():
    """Iteration 132: Kerala P3 prints BH before LA DV VK - every value must follow each table's own header."""
    d = json.loads(gzip.open(f"{DIR}/KL.json.gz", "rt").read())
    alp = {r[3]: r[5] for r in d["rows"] if r[0] == "ALP" and r[4] == "P3" and r[2] == "Government" and r[1] == "MBBS"}
    assert (alp["BH"], alp["LA"], alp["DV"], alp["VK"]) == (1242, 2103, 5062, 1392)
    fc = json.load(open("/app/memory/product/phase127/fullcheck.json"))
    for st in ("KL", "BR", "MH"):
        for rnd, v in fc[st].items():
            assert v["mismatches"] == 0 and v["served"] == v["printed"] > 0, (st, rnd, v)
    assert fc["KL"]["P3"]["header_orders"] == ["SM EZ MU BH LA DV VK BX KN KU SC ST EW"]


def test_iter132_rounds_name_their_own_document():
    d = json.loads(gzip.open(f"{DIR}/BR_p126.json.gz", "rt").read())
    t = {r["key"]: r["title"] for r in d["rounds"]}
    assert "FALT" in t["R1"] and "SOCRANK" in t["R2"] and "REV_UGMAC25_TOCRANK" in t["R3"] and "SVR_OCRANK" in t["STRAY"]
    assert all(r.get("dated") for r in d["rounds"])
