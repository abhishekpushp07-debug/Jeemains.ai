import httpx
B="http://localhost:8001/api"
def test_college_detail_has_stories():
    for cid in ["test-engineering","test-medical","iit-bombay"]:
        r=httpx.get(f"{B}/colleges/{cid}",timeout=20)
        assert r.status_code==200, (cid,r.status_code)
        d=r.json(); c=d.get("college",d)
        assert c.get("stories"), cid
def test_unknown_college_404():
    r=httpx.get(f"{B}/colleges/tscheck-p40-nope",timeout=20)
    assert r.status_code==404
