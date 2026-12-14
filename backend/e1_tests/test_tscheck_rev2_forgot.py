from acc_helpers import c, make, drop, H


def test_create_no_code_and_forgot_pin():
    cl = c()
    p, d = make(cl)
    assert not d.get("recovery_code"), d
    r = cl.post("/account/forgot-pin", json={"phone": p, "pin": "4321", "pin2": "4321"})
    assert r.status_code == 200 and "Your new PIN is set." in r.text, r.text
    r = cl.post("/account/signin", json={"phone": p, "pin": "4321"})
    assert r.status_code == 200
    drop(cl, r.json()["token"], "4321")


def test_forgot_unknown_number():
    cl = c()
    r = cl.post("/account/forgot-pin", json={"phone": "6000000399", "pin": "4321", "pin2": "4321"})
    assert r.status_code == 404 and "No account with this number. Create one instead." in r.text, r.text
