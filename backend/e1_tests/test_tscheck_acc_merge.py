import uuid
from acc_helpers import *
def test_guest_merge_once():
    cl=c(); gid="tscheck-"+uuid.uuid4().hex[:16]
    assert cl.post("/guest", json={"guest_id":gid,"exam":"NEET"}).status_code==200
    p,d=make(cl, guest_id=gid, exam="NEET"); t=d["token"]
    assert d["account"]["exam"]=="NEET"
    for _ in range(3):
        r=cl.post("/account/merge", json={"guest_id":gid,"exam":"JEE"}, headers=H(t)); assert r.json()["merged"] is False
    assert DB.guest_merges.count_documents({"guest_id":gid})==1
    assert cl.get("/me", headers=H(t)).json()["exam"]=="NEET"
    drop(cl,t,"1234")
