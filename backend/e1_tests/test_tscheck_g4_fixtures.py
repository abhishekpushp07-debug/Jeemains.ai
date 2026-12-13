PYQ="978049ee-6885-4574-adff-34a14898a281"; DRAFT="67f24993-7d49-5031-86fe-3de514d025e2"
def test_draft_owner_only(owner, student):
    fx=owner.get("/api/admin/master/fix").json()["data"]
    assert any(i["id"]==DRAFT and "G4 Draft" in i["source"] for i in fx["ready"])
    ids=[i["id"] for i in student.get("/api/sets?exam=NEET%20UG").json()["data"]["items"]]
    assert DRAFT not in ids and "TEST_NEET_FIXTURE_MOCK_1" in ids and PYQ in ids
    assert student.get(f"/api/sets/{DRAFT}").status_code==404
def test_pyq_score(runner):
    student = runner   # a fresh TEST student: never the preview fixture students
    from conftest import start_and_submit
    # key ABCD[(n-1)%4]: Q1 A,Q2 B,Q3 C,Q4 D -> 3 right, 1 wrong
    aid,qs,res=start_and_submit(student,PYQ,{1:"A",2:"B",3:"C",4:"A"})
    s=str(res)
    sc=res.get("summary",res).get("score") if isinstance(res.get("summary",res),dict) else None
    assert sc==11, s[:600]
