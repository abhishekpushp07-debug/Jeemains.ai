import httpx, uuid
from features.accounts.test_accounts import T  # TEST phones/PINs: untracked file, never in code
B="http://localhost:8001/api"
def test_badla_guest_refused_and_account_shape():
    g="tscheck-p23-"+uuid.uuid4().hex[:8]
    r=httpx.get(B+"/rf/badla",headers={"X-Guest-Id":g},timeout=20)
    assert r.status_code in (401,403), r.text
    t=httpx.post(B+"/account/signin",json={"phone":T.phone(4),"pin":T.pin(4)},timeout=20).json()["token"]
    r=httpx.get(B+"/rf/badla",headers={"Authorization":"Bearer "+t},timeout=20)
    assert r.status_code==200, r.text
def test_lazy_art_route():
    spec=httpx.get(B+"/openapi.json",timeout=20).json()
    assert any("badla" in p for p in spec["paths"])
    assert any("/rf/art/arena" in p for p in spec["paths"])
