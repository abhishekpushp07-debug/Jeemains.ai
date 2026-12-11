import glob, re
from acc_helpers import *
def test_no_plaintext_secrets():
    cl=c(); p,d=make(cl, pin="8642"); code=d.get("recovery_code") or "\x00no-code"; t=d["token"]  # Revision 2: no recovery code is issued
    bodies=[str(d["account"]), cl.get("/me",headers=H(t)).text, cl.post("/account/signin",json={"phone":p,"pin":"8642"}).text]
    for b in bodies: assert "8642" not in b and code not in b
    acc=DB.accounts.find_one({"phone":p,"deleted_at":None}); s=str(acc)
    assert "8642" not in s.replace(acc["pin_hash"],"").replace(acc.get("code_hash") or "\x00","") and code not in s and code.replace("-","") not in s
    for doc in DB.sessions.find({"account_id":acc["_id"]}): assert t not in str(doc) and "8642" not in str({k:v for k,v in doc.items() if k!="token_hash"})
    for f in glob.glob("/var/log/supervisor/backend*.log"):
        txt=open(f,errors="ignore").read(); assert code not in txt and t not in txt and '"pin":"8642"' not in txt
    drop(cl,t,"8642")
