from acc_helpers import c, make, H, free_phone
def test_forgot_pin_banner_and_delete_block():
    a=c(); p,d=make(a,pin="1234"); tok=d["token"]
    b=c(); r=b.post("/account/forgot-pin",json={"phone":p,"pin":"5678","pin2":"5678"}); assert r.status_code==200
    me=a.get("/me",headers=H(tok)); assert me.status_code==200 and me.json().get("pin_reset_notice") is True, me.text[:300]
    t2=b.post("/account/signin",json={"phone":p,"pin":"5678"}).json()["token"]
    r=b.post("/account/delete",json={"pin":"5678","confirm":"DELETE"},headers=H(t2))
    assert r.status_code>=400, r.text
    assert b.get("/me",headers=H(t2)).status_code==200
def test_unknown_number_same_reply():
    cl=c(); p=free_phone()
    r=cl.post("/account/forgot-pin",json={"phone":p,"pin":"5678","pin2":"5678"})
    assert r.status_code==200 and "new PIN is set" in r.text, r.text
def test_legal_logged_out():
    cl=c()
    for d in ("privacy","terms"):
        assert cl.get(f"/legal/{d}").status_code==200
