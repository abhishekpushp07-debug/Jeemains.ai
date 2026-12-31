from acc_helpers import c, make, drop, H, free_phone


def test_create_no_code_and_forgot_pin():
    cl = c()
    p, d = make(cl)
    assert not d.get("recovery_code"), d
    r = cl.post("/account/forgot-pin", json={"phone": p, "pin": "4321", "pin2": "4321"})
    # P116-P118 security lockdown: one uniform reply whether or not the number has an account (no enumeration)
    assert r.status_code == 200 and "If this number has an account, its new PIN is set." in r.text, r.text
    r = cl.post("/account/signin", json={"phone": p, "pin": "4321"})
    assert r.status_code == 200
    drop(cl, r.json()["token"], "4321")


def test_forgot_unknown_number():
    cl = c()
    r = cl.post("/account/forgot-pin", json={"phone": free_phone(), "pin": "4321", "pin2": "4321"})  # fresh number: <= 3 resets a number a day
    # P116-P118: an unknown number gets the same uniform reply as a known one (was 404 "No account..." = enumeration)
    assert r.status_code == 200 and "If this number has an account, its new PIN is set." in r.text, r.text
