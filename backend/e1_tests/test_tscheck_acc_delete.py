from acc_helpers import *
def test_delete_and_recreate():
    cl=c(); p,d=make(cl); t=d["token"]
    assert cl.post("/account/delete", json={"pin":"1234","confirm":"delete"}, headers=H(t)).status_code==400
    r=cl.post("/account/delete", json={"pin":"1234","confirm":"DELETE"}, headers=H(t))
    assert r.status_code==200 and r.json()["message"]=="Your account is deleted"
    assert cl.get("/me", headers=H(t)).status_code==401
    assert cl.post("/account/signin", json={"phone":p,"pin":"1234"}).status_code==401
    r=cl.post("/account/create", json={"name":"Tscheck Again","phone":p,"pin":"2222","pin2":"2222"}); assert r.status_code==201, r.text
    DB.accounts.update_one({"phone":p,"deleted_at":None},{"$set":{"is_test":True}})
    drop(cl,r.json()["token"],"2222")
