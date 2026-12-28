"""Phase 127 (REQ-12701..12714): MH later rounds + West Bengal behind the P127 flag, Gujarat discovery, full-row check."""
import asyncio
import gzip
import json
import re

import httpx
import pytest

DIR = "/app/backend/data/rank/neet_state"
P = "/app/memory/product/phase127"


def load(n):
    return json.loads(gzip.open(f"{DIR}/{n}.json.gz", "rt", encoding="utf-8").read())


def call(paths, on=True):
    import features.rank.neet_state as ns
    from server import app
    old = ns.p127_on
    ns.p127_on = (lambda: True) if on else (lambda: False)
    ns.index.cache_clear()
    ns.state_data.cache_clear()

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return [await c.get("/api" + p) for p in paths]
    try:
        return asyncio.run(go())
    finally:
        ns.p127_on = old
        ns.index.cache_clear()
        ns.state_data.cache_clear()


def test_full_row_check_zero_every_round():
    fc = json.load(open(f"{P}/fullcheck.json"))
    for st, rounds in (("MH", ["R1", "R2", "R3", "S1", "S2", "S3", "BS1", "BS2", "BS3"]), ("WB", ["R1", "R2", "R3"]), ("KL", ["P1", "P2", "P3"]), ("BR", ["R1", "R2", "R3", "STRAY"])):
        for r in rounds:
            v = fc[st][r]
            assert v["mismatches"] == 0 and v["served"] == v["printed"] > 0, (st, r, v)


def test_spot_samples_pass():
    assert all(v["passed"] == v["cells"] for v in json.load(open(f"{P}/spot_mh.json")).values())
    assert load("WB")["spot_check_rounds"] == {k: {"cells": 20, "passed": 20} for k in ("R1", "R2", "R3")}


def test_mh_r1_byte_equal_and_rounds():
    old, new = load("MH"), load("MH_p127")
    assert new["rows"][:len(old["rows"])] == old["rows"] and {r[4] for r in old["rows"]} == {"R1"}
    assert [r["key"] for r in new["rounds"]] == ["R1", "R2", "R3", "S1", "S2", "S3", "BS1", "BS2", "BS3"]
    assert all(r.get("title") and r.get("dated") for r in new["rounds"])


def test_privacy_no_candidate_fields():
    for n in ("WB", "MH_p127"):
        d = load(n)
        body = json.dumps([d["rows"], d["colleges"], d["categories"]], ensure_ascii=False)  # (file URLs / hashes aside)
        assert not re.search(r"\d{9,}", body), n  # roll / application / form numbers never stored (AIR <= 7 digits)
        assert all(len(r) == 8 for r in d["rows"])


def test_flag_off_unchanged():
    m, mh, wb = call(["/rank/neet/state/meta", "/rank/neet/state?state=MH&course=MBBS&category=OPEN", "/rank/neet/state?state=WB&course=MBBS"], on=False)
    on = {s["code"]: s["on"] for s in m.json()["states"]}
    assert on["WB"] is False and on["GJ"] is False
    assert [r["key"] for r in mh.json()["rounds"]] == ["R1"]
    assert wb.json()["status"] == "not_published"


def test_flag_on_wb_and_mh():
    m, wb, wbu, mh, mhb, empty, gj = call(["/rank/neet/state/meta", "/rank/neet/state?state=WB&course=MBBS", "/rank/neet/state?state=WB&course=MBBS&category=UR",
                                            "/rank/neet/state?state=MH&course=MBBS&category=OPEN", "/rank/neet/state?state=MH&course=BDS&category=OPEN",
                                            "/rank/neet/state?state=WB&course=BDS&category=SC%20PwD", "/rank/neet/state?state=GJ&course=MBBS"])
    on = {s["code"]: s for s in m.json()["states"]}
    assert on["WB"]["on"] is True and on["GJ"]["on"] is False and "Last Rank" in on["GJ"]["reason"]
    j = wb.json()
    assert j["status"] == "ok" and j["rank_label"] == "AIR" and j["close_label"] == "Last rank allotted" and j["final_round"] == "R3"
    assert [r["line"] for r in j["rounds"]] == [f"Last rank allotted · Round {n} · official allotment list" for n in (1, 2, 3)]
    assert all(r["title"].startswith(f"WBMCC · Round {n} · 2025") for n, r in zip((1, 2, 3), j["rounds"]))
    assert {r[2] for r in wbu.json()["rows"]} <= {"State Quota", "Private Management Quota", "NRI Quota"}
    assert all(r[5] >= r[6] for r in wbu.json()["rows"])
    jm = mh.json()
    assert [r["key"] for r in jm["rounds"]] == ["R1", "R2", "R3", "S1", "S2", "S3"] and jm["final_round"] == "S1"  # BDS-only strays never for MBBS
    assert [r["key"] for r in mhb.json()["rounds"]][-3:] == ["BS1", "BS2", "BS3"]
    assert empty.json()["status"] in ("ok", "not_published")
    assert gj.json()["status"] == "not_published"
    for r in (wb, wbu, mh, mhb):
        assert len(gzip.compress(r.content)) <= 60 * 1024


def test_register_has_every_p127_url_with_outcome():
    reg = json.load(open("/app/memory/product/phase125/register.json"))["files"]
    p127 = [f for f in reg if f.get("phase") == "p127"]
    assert len(p127) >= 16 and all(f["outcome"] in ("fetched", "failed", "rejected") for f in p127)
    assert all(f.get("linked_from") for f in p127 if "statecetcell" in f["url"])
    ocr = next(f for f in reg if f["url"].endswith("/2025/06/2025061472.pdf"))
    assert ocr["ocr"]["cycle"] == "2025" and "rejected" in ocr["ocr"]["use"]
    gj = [f for f in reg if f["state"] == "GJ" and "last_merit" in f["url"].lower() and "UG2025" in f["url"]]
    assert gj and all(f["outcome"] == "failed" for f in gj)
