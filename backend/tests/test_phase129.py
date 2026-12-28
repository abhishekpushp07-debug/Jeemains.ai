"""Phase 129 (REQ-12901..12910): MP ON from DME's official opening/closing reports; RJ / UP / PB Not published with reasons."""
import asyncio
import gzip
import json
import re

import httpx

DIR = "/app/backend/data/rank/neet_state"
P = "/app/memory/product/phase129"


def call(paths, on=True):
    import features.rank.neet_state as ns
    from server import app
    old = ns.p129_on
    ns.p129_on = (lambda: True) if on else (lambda: False)
    ns.index.cache_clear()
    ns.state_data.cache_clear()

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return [await c.get("/api" + p) for p in paths]
    try:
        return asyncio.run(go())
    finally:
        ns.p129_on = old
        ns.index.cache_clear()
        ns.state_data.cache_clear()


def test_mp_full_row_zero_and_samples():
    fc = json.load(open(f"{P}/fullcheck.json"))
    for r in ("R1", "R2", "MOPUP"):
        assert fc[r]["mismatches"] == 0 and fc[r]["served"] == fc[r]["printed"] > 0, (r, fc[r])
    assert all(v["passed"] == v["cells"] == 20 for v in json.load(open(f"{P}/spot_mp.json")).values())


def test_mp_data_privacy_and_labels():
    d = json.loads(gzip.open(f"{DIR}/MP.json.gz", "rt", encoding="utf-8").read())
    assert d["rank_label"] == "AIR" and [r["key"] for r in d["rounds"]] == ["R1", "R2", "MOPUP"] and d["final_round"] == "MOPUP"
    assert all(r["title"].startswith("DME Madhya Pradesh · ") and " · 2025 · " in r["title"] for r in d["rounds"])
    body = json.dumps([d["rows"], d["colleges"], d["categories"]], ensure_ascii=False)
    assert not re.search(r"\d{9,}", body) and all(len(r) == 8 for r in d["rows"])
    assert all(f["url"].startswith("https://dme.mponline.gov.in/") and len(f["sha256"]) == 64 for f in d["source"]["files"])


def test_flag_off_unchanged():
    m, mp = call(["/rank/neet/state/meta", "/rank/neet/state?state=MP&course=MBBS"], on=False)
    assert {s["code"]: s["on"] for s in m.json()["states"]}["MP"] is False and mp.json()["status"] == "not_published"


def test_flag_on():
    m, mp, rj, up, pb, xx = call(["/rank/neet/state/meta", "/rank/neet/state?state=MP&course=MBBS&category=UR%2FX%2FOP", "/rank/neet/state?state=RJ&course=MBBS",
                                  "/rank/neet/state?state=UP&course=MBBS", "/rank/neet/state?state=PB&course=MBBS", "/rank/neet/state?state=XX&course=MBBS"])
    on = {s["code"]: s for s in m.json()["states"]}
    assert on["MP"]["on"] and on["PB"]["on"] and not any(on[c]["on"] for c in ("RJ", "UP"))
    assert all(on[c]["reason"] and on[c]["link"].startswith("https://") for c in ("RJ", "UP"))
    j = mp.json()
    assert j["status"] == "ok" and j["rows"] and all(r[3] == "UR/X/OP" for r in j["rows"]) and len(gzip.compress(mp.content)) <= 60 * 1024
    assert all(x.json()["status"] == "not_published" for x in (rj, up)) and xx.status_code < 500
    jp = pb.json()
    assert jp["status"] == "ok" and jp["rank_label"] == "AIR" and [r["key"] for r in jp["rounds"]] == ["R1", "R2", "R3", "STRAY"]
    d = json.loads(gzip.open(f"{DIR}/PB.json.gz", "rt", encoding="utf-8").read())
    assert {r[1] for r in d["rows"]} == {"MBBS", "BDS"}  # iteration 117: "B.D.S" (no final dot) is BDS


def test_pb_full_row_zero_and_samples():
    fc = json.load(open(f"{P}/fullcheck_pb.json"))
    for r in ("R1", "R2", "R3", "STRAY"):
        assert fc[r]["mismatches"] == 0 and fc[r]["served"] == fc[r]["printed"] > 0, (r, fc[r])
    assert all(v["passed"] == v["cells"] for v in json.load(open(f"{P}/spot_pb.json")).values())
    d = json.loads(gzip.open(f"{DIR}/PB.json.gz", "rt", encoding="utf-8").read())
    assert not re.search(r"\d{9,}", json.dumps([d["rows"], d["colleges"], d["categories"]])) and all(len(r) == 8 for r in d["rows"])


def test_register_outcomes_and_rj_provenance_rule():
    reg = json.load(open("/app/memory/product/phase125/register.json"))["files"]
    p129 = [f for f in reg if f.get("phase") == "p129"]
    assert len(p129) >= 13 and all(f["outcome"] in ("fetched", "failed", "rejected") for f in p129)
    assert all(f["outcome"] == "rejected" and "REQ-12902" in f["reason"] for f in p129 if "rajugneet2025.in" in f["url"])


def test_mp_two_row_groups_shown_as_printed():
    """Root (29 Dec): the 129 Mop-up two-row groups are never combined: both printed values are shown, the fit band uses the larger."""
    out = json.load(open(f"{P}/fullcheck_mp_served.json"))
    assert all(v["mismatches"] == 0 for v in out.values()) and out["MOPUP"]["two_row_groups"] == 129
    d = json.loads(gzip.open(f"{DIR}/MP.json.gz", "rt", encoding="utf-8").read())
    for k, rows2 in d["printed_rows"].items():
        r = next(x for x in d["rows"] if "|".join(map(str, x[:5])) == k)
        assert r[5] == max(x[0] for x in rows2) and d["printed_ranks"][k][0].endswith("(do rows printed)")
