"""Phase 131 (REQ-13101..13116): NEET "Meri chances" API contract. Q-13103 honesty, Q-13104 no conversion, flag OFF = 404 + no ux131."""
import asyncio
import re

import httpx

STATES = ("MH", "TN", "RJ", "BR", "PB", "DL", "MP", "KL", "WB", "UP", "GJ", "KA")


def call(paths, on=True):
    import features.rank.neet_chances as nc
    from server import app
    old = nc.on
    nc.on = (lambda: True) if on else (lambda: False)

    async def go():
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://t") as c:
            return [await c.get("/api" + p) for p in paths]
    try:
        return asyncio.run(go())
    finally:
        nc.on = old


def test_off_is_404_and_no_flag_in_meta():
    a, m = call(["/rank/neet/chances?state=UP", "/rank/neet/state/meta"], on=False)
    assert a.status_code == 404 and "ux131" not in m.json()


def test_every_state_answers_one_list_honestly():
    res = call([f"/rank/neet/chances?state={s}&course=MBBS&category=Open" for s in STATES])
    for s, r in zip(STATES, res):
        j = r.json()
        assert j["status"] == "ok" and j["items"], s
        assert {i["tag"] for i in j["items"]} >= {"AIQ"}
        for i in j["items"]:
            if i["kind"] == "andaza":  # Q-13103: every andaza value chipped, with tier + sites + tap text
                assert i["chip"] == "Andaza · official nahi" and i["tier"] and i["sites"] and i["tap"].startswith("Yeh official PDF se nahi hai.")
                assert "low" in i and "high" in i and "close" not in i
            else:
                assert isinstance(i["close"], int) and i["rounds"] and i["source"].startswith("http") and "chip" not in i
        assert j["rule"]["official"] == "Safe: aapka rank closing se 10 % behtar · Possible: ±10 % · Reach: 10–30 % peeche"
        assert j["sources"]["link"] and "domicile" in j
    up = res[STATES.index("UP")].json()
    assert up["source_kind"] == "andaza" and any(i["kind"] == "andaza" and i["tag"] == "State" for i in up["items"]) and not up["sources"]["official"]


def test_rank_types_never_mixed():
    tn, kl, mh = call(["/rank/neet/chances?state=TN", "/rank/neet/chances?state=KL", "/rank/neet/chances?state=MH"])
    assert {i["rt"] for i in tn.json()["items"] if i["tag"] == "State"} <= {"TN_MERIT", "STATE_MERIT"} and tn.json()["rank_ask"] == "Apna Tamil Nadu merit rank daalo"
    assert {i["rt"] for i in kl.json()["items"] if i["tag"] == "State"} == {"KEAM"}
    assert {i["rt"] for i in mh.json()["items"]} == {"AIR"} and {i["rt"] for i in tn.json()["items"] if i["tag"] == "AIQ"} == {"AIR"}
    src = open("/app/frontend/src/jl/rank/chances/band.ts").read() + open("/app/frontend/src/jl/rank/chances/ChancesScreen.tsx").read()
    assert "ranks[it.rt]" in src and not re.search(r"\*\s*1[14](\.5)?\b|\* 11\b", src)  # the band reads the rank of the item's own type; no conversion arithmetic
    assert "0.9 * c" in src and "1.1 * c" in src and "1.3 * c" in src


def test_share_card_has_no_exact_rank():
    src = open("/app/frontend/src/jl/rank/chances/ChancesScreen.tsx").read()
    share = src[src.index("function ShareSheet"):src.index("const styles")]
    assert "rankBand(air)" in share and "fmtRank(air" not in share and "p.name" not in share and "phone" not in share.lower()


def test_fee_sort_hidden():
    assert "fee" not in open("/app/frontend/src/jl/rank/chances/ChancesScreen.tsx").read().lower()
