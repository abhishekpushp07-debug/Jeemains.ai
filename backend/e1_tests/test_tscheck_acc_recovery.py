import pytest
pytestmark = pytest.mark.skip(reason="Superseded by Phase 3 Revision 2 (REQ-204..208): recovery codes are switched off; forgot PIN is number + new PIN. See test_tscheck_rev2_forgot.py.")
from acc_helpers import *
def test_forgot_pin_and_new_code():
    cl=c(); p,d=make(cl); old=d["recovery_code"]; t_other=d["token"]
    r=cl.post("/account/forgot-pin", json={"phone":p,"code":old,"pin":"5678","pin2":"5678"}); assert r.status_code==200, r.text
    new=r.json()["recovery_code"]; assert new!=old; t=r.json()["token"]
    assert cl.get("/me", headers=H(t_other)).status_code==401
    assert cl.post("/account/signin", json={"phone":p,"pin":"1234"}).status_code==401
    assert cl.post("/account/signin", json={"phone":p,"pin":"5678"}).status_code==200
    w=cl.post("/account/forgot-pin", json={"phone":p,"code":old,"pin":"1111","pin2":"1111"})
    assert w.status_code==401 and w.json()["detail"]=="Wrong mobile number or recovery code"
    r=cl.post("/account/recovery-code", json={"pin":"5678"}, headers=H(t)); assert r.status_code==200; newer=r.json()["recovery_code"]
    assert cl.post("/account/forgot-pin", json={"phone":p,"code":new,"pin":"1111","pin2":"1111"}).status_code==401
    assert cl.post("/account/recovery-code", json={"pin":"0000"}, headers=H(t)).status_code==401
    for _ in range(3): cl.post("/account/forgot-pin", json={"phone":p,"code":"ZZZZ-ZZZZ","pin":"1111","pin2":"1111"})
    # 5 wrong codes total now -> locked even for right code
    assert cl.post("/account/forgot-pin", json={"phone":p,"code":newer,"pin":"1111","pin2":"1111"}).status_code==429
    drop(cl,t,"5678")
