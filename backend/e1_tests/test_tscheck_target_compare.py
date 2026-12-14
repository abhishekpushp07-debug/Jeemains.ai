from tscheck_p29_helpers import c, WHO
def test_target(c):
    r = c.post("/rank/target/jee", json={"inst": 0, **WHO}); assert r.status_code == 200
    t = r.json(); assert t["rows"] and set(t["rows"][0]["final"]["marks"]) == {"tough","normal","easy"}
    assert c.post("/rank/target/jee", json={"inst": 99999, **WHO}).status_code == 404
def test_compare_colleges(c):
    r = c.post("/rank/compare/colleges", json={"items": [{"exam":"jee","id":"0"},{"exam":"jee","id":"1"},{"exam":"jee","id":"2"}], **WHO})
    assert r.status_code == 200 and len(r.json()["items"]) == 3
    assert c.post("/rank/compare/colleges", json={"items": [{"exam":"comedk","id":"E001"}], **WHO}).status_code == 422
