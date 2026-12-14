from p28_helpers import *
def test_trichy_options_and_sheet():
    o = httpx.get(B + "/rank/cutoff/options").json()["jee"]["colleges"]
    k = next(c["key"] for c in o if c["title"] == "NIT Trichy")
    c = cut(by="college", key=k).json(); assert c["title"] == "NIT Trichy" and c["rows"]
    s = httpx.post(B + "/rank/college", json={"inst": int(k), "rank": 15000, "category": "OBC-NCL", "female": True}).json()
    assert s["college"]["short"] == "NIT Trichy" and s["rows"] and len(s["rows"][0]["cells"]) == len(s["rounds"])
def test_rounds_seats_consistent():
    c = cut(by="college", key="25").json()
    assert any(r["seats"] for r in c["rows"])
    for r in c["rows"]:
        closes = [x["close"] for x in r["cells"] if x.get("close") and not x.get("crl")]
        assert r["final"]["close"] == closes[-1] if closes else True
