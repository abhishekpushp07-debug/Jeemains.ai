import re
from acc_helpers import *
def test_create_signin_and_validation():
    cl=c(); p,d=make(cl)
    assert d.get("recovery_code") is None  # Revision 2 (REQ-204): recovery codes are switched off
    assert d["account"]["name"]=="Tscheck User" and p not in str(d["account"])
    assert cl.post("/account/create", json={"name":"Tscheck X","phone":p,"pin":"1111","pin2":"1111"}).json()["detail"]=="This number already has an account. Sign in instead."
    assert cl.post("/account/create", json={"name":"Tscheck X","phone":"12345","pin":"1111","pin2":"1111"}).json()["detail"]=="Enter a valid 10-digit mobile number"
    assert cl.post("/account/create", json={"name":"Tscheck X","phone":"6000000299","pin":"1111","pin2":"1112"}).json()["detail"]=="PINs don't match"
    assert cl.post("/account/create", json={"name":"Tscheck X","phone":"6000000299","pin":"11","pin2":"11"}).json()["detail"]=="PIN must be 4 digits"
    r=cl.post("/account/signin", json={"phone":p,"pin":"1234"}); assert r.status_code==200
    t=r.json()["token"]; assert cl.get("/me", headers=H(t)).json()["name"]=="Tscheck User"
    w1=cl.post("/account/signin", json={"phone":p,"pin":"9999"}); w2=cl.post("/account/signin", json={"phone":"6000000298","pin":"9999"})
    assert w1.status_code==w2.status_code==401 and w1.json()==w2.json()=={"detail":"Wrong mobile number or PIN"}
    drop(cl,t,"1234")
