"""Phase 128 (REQ-12801..12813): Tamil Nadu behind the P128 flag; Karnataka discovery; full-row check."""
import asyncio
import gzip
import json
import re

import httpx

DIR = "/app/backend/data/rank/neet_state"
P = "/app/memory/product/phase128"


def load():
    return json.loads(gzip.open(f"{DIR}/TN.json.gz", "rt", encoding="utf-8").read())


def call(paths, on=True):
    import features.rank.neet_state as ns
    from server import app
    old = ns.p128_on
    ns.p128_on = (lambda: True) if on else (lambda: False)
    ns.index.cache_clear()
    ns.state_data.cache_clear()

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return [await c.get("/api" + p) for p in paths]
    try:
        return asyncio.run(go())
    finally:
        ns.p128_on = old
        ns.index.cache_clear()
        ns.state_data.cache_clear()


def test_full_row_zero_and_samples():
    fc = json.load(open(f"{P}/fullcheck.json"))
    for r in ("R1", "R2", "R3", "STRAY"):
        assert fc[r]["mismatches"] == 0 and fc[r]["served"] == fc[r]["printed"] > 0, (r, fc[r])
    assert all("SNO" in h[0] and "GRANK" in h[0] for h in fc["headers"].values())
    assert all(v["passed"] == v["cells"] == 20 for v in json.load(open(f"{P}/spot_tn.json")).values())


def test_groups_labels_and_privacy():
    d = load()
    g = {x["key"]: x for x in d["quota_groups"]}
    assert g["GQ"]["rank_label"] == "TN merit rank (state)" and g["GQ"]["typed_rank"] and not g["G75"]["typed_rank"] and not g["MQ"]["typed_rank"]
    assert g["GQ"]["line"] == "Last rank allotted to {cat} candidates · GQ · {round}" and "cut-off" not in json.dumps(d).lower()
    assert d["info"] == "TN list candidate ki community chhaapti hai, seat ki category nahi"
    assert set(g["GQ"]["categories"][:7]) == {"OC", "BC", "BCM", "MBC&DNC", "SC", "SCA", "ST"}
    assert all(r[2].startswith("7.5 % Govt school reservation") for r in d["rows"] if r[2].startswith("7.5"))
    body = json.dumps([d["rows"], d["colleges"], d["categories"]], ensure_ascii=False)
    assert not re.search(r"\d{9,}|25UG\d", body)  # no roll / application (ARNO) numbers
    assert all(len(r) == 8 for r in d["rows"])


def test_flag_off_unchanged():
    m, tn = call(["/rank/neet/state/meta", "/rank/neet/state?state=TN&course=MBBS"], on=False)
    on = {s["code"]: s["on"] for s in m.json()["states"]}
    assert on["TN"] is False and on["KA"] is False and tn.json()["status"] == "not_published"


def test_flag_on_tn_and_ka():
    m, tn, tnb, ka, no_round = call(["/rank/neet/state/meta", "/rank/neet/state?state=TN&course=MBBS&category=OC", "/rank/neet/state?state=TN&course=BDS&category=BC",
                                     "/rank/neet/state?state=KA&course=MBBS", "/rank/neet/state?state=TN&course=MBBS"])
    on = {s["code"]: s for s in m.json()["states"]}
    assert on["TN"]["on"] is True and on["KA"]["on"] is False and "time out" in on["KA"]["reason"]
    j = tn.json()
    assert j["status"] == "ok" and j["rank_label"] == "TN merit rank (state)" and j["final_round"] == "R3" and j["quota_groups"] and j["info"]
    assert all(r["title"].startswith("Selection Committee, Tamil Nadu · ") and r["title"].endswith(" · 2025") for r in j["rounds"])
    assert all(r[3] == "OC" for r in j["rows"]) and tnb.json()["status"] == "ok"
    assert ka.json()["status"] == "not_published" and no_round.json()["status"] == "ok"
    for r in (tn, tnb, no_round):
        assert len(gzip.compress(r.content)) <= 60 * 1024


def test_ka_every_url_has_an_outcome():
    reg = json.load(open("/app/memory/product/phase125/register.json"))["files"]
    ka = [f for f in reg if f["state"] == "KA"]
    assert ka and all(f["outcome"] in ("fetched", "failed", "rejected", "duplicate") for f in ka)
    assert any(k.startswith("p128_retry_") for f in ka if f["outcome"] == "failed" for k in f.get("tries", {}))
