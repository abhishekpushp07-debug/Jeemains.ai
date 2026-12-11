from acc_helpers import *
def test_change_pin_revokes_others():
    cl=c(); p,d=make(cl); t1=d["token"]
    t2=cl.post("/account/signin", json={"phone":p,"pin":"1234"}).json()["token"]
    w=cl.post("/account/change-pin", json={"current_pin":"0000","pin":"4321","pin2":"4321"}, headers=H(t1))
    assert w.status_code==401 and w.json()["detail"]=="Current PIN is wrong"
    r=cl.post("/account/change-pin", json={"current_pin":"1234","pin":"4321","pin2":"4321"}, headers=H(t1))
    assert r.status_code==200 and r.json()["message"]=="PIN changed"
    assert cl.get("/me", headers=H(t2)).status_code==401 and cl.get("/me", headers=H(t1)).status_code==200
    assert cl.post("/account/signin", json={"phone":p,"pin":"4321"}).status_code==200
    drop(cl,t1,"4321")
