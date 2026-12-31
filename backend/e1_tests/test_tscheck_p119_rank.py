from acc_helpers import c
def test_jee_comedk_bitsat():
    cl=c()
    r=cl.post("/rank/predict",json={"marks":180}); assert r.status_code==200, r.text
    r=cl.post("/rank/comedk",json={"rank":5000}); assert r.status_code==200 and r.json()["items"]
    r=cl.post("/rank/bitsat",json={"score":300}); assert r.status_code==200 and r.json()["items"]
def test_neet_state_quota():
    cl=c(); m=cl.get("/rank/neet/state/meta").json()
    assert m["label"]=="State quota 85 %"
    on={s["code"]:s for s in m["states"]}
    assert on["MH"]["on"] and on["BR"]["on"] and not on["UP"]["on"] and on["UP"]["link"].startswith("https://")
    # MH, BR (P111-113) + KL (P126) + WB (P127) + TN (P128) + MP, PB (P129) + DL, RJ (P130/P130b flip, root-approved);
    # the official files are byte-identical to release_manifest_p132.json (iteration_151 check), so 9 is the released state
    assert sum(s["on"] for s in m["states"])==9
    for st in ("MH","BR"):
        d=cl.get("/rank/neet/state",params={"state":st,"rank":5000}).json()
        assert d["status"]=="ok" and "State quota 85 %" in d["label"] and d["rounds"][0]["source"].startswith("http"), d
    u=cl.get("/rank/neet/state",params={"state":"UP","rank":5000}); assert u.status_code<500
    assert u.json().get("status")!="ok", u.text[:200]
