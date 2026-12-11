import time
def test_neet_written_rejects_E_and_numeric(owner):
    r=owner.post("/api/admin/master/types/neet-ug:mocks/written",json={"title":f"tscheck-mcq-{int(time.time())}"})
    assert r.status_code==200, r.text[:200]; W=r.json()["data"]["id"]
    try:
        opts=[{"text":x} for x in "abcd"]
        ok=owner.put(f"/api/admin/master/written/{W}/questions",json={"subject":"Physics","type":"mcq","text":"tscheck","options":opts,"answer":"A"})
        assert ok.status_code==200
        e=owner.put(f"/api/admin/master/written/{W}/questions",json={"subject":"Physics","type":"mcq","text":"t","options":opts+[{"text":"e"}],"answer":"E"})
        assert e.status_code==422 and "four options" in e.text
        i=owner.put(f"/api/admin/master/written/{W}/questions",json={"subject":"Physics","type":"integer","text":"t","answer":"5"})
        assert i.status_code==422 and "MCQ only" in i.text
        k=owner.post(f"/api/admin/master/written/{W}/key-import",json={"text":"1 E"}).json()["data"]
        assert k["rows"]==0 and "not A–D" in k["rejected"][0]["reason"]
        k=owner.post(f"/api/admin/master/written/{W}/key-import",json={"text":"1 7"}).json()["data"]
        assert k["rows"]==0 and "not A–D" in k["rejected"][0]["reason"]
    finally:
        owner.post("/api/admin/master/status",json={"items":[{"kind":"set","id":W}],"to":"library"})
