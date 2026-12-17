import time
from conftest import start_and_submit, get_results
def _score(r):
    s=r.get("summary") if isinstance(r.get("summary"),dict) else r
    return s.get("score")
def test_bonus_all_regrades(owner, runner):
    student = runner   # a fresh TEST student: never the preview fixture students
    r=owner.post("/api/admin/master/types/neet-ug:mocks/written",json={"title":f"tscheck-key-{int(time.time())}"})
    assert r.status_code==200; W=r.json()["data"]["id"]
    opts=[{"text":x} for x in "abcd"]
    # Phase 102: NeetLive holds a NEET paper that is not 180 = 45 x Physics / Chemistry / Botany / Zoology (content check), so the TEST paper is
    # full size. Q1-Q4 are the same as before (keys A, B, C, D); Q5-Q180 are left unanswered, so the scores (7, then 12) are unchanged.
    for n in range(180):
        subj = ("Physics", "Chemistry", "Botany", "Zoology")[n // 45]
        assert owner.put(f"/api/admin/master/written/{W}/questions",json={"subject":subj,"type":"mcq","text":f"tscheck {subj} {n + 1}","options":[{"text":f"{x} {n + 1}"} for x in "abcd"],"answer":"ABCD"[n % 4]}).status_code==200
    try:
        assert owner.post("/api/admin/master/status",json={"items":[{"kind":"set","id":W}],"to":"live"}).status_code==200
        aid,qs,res=start_and_submit(student,W,{1:"A",2:"A",3:"C"})
        assert _score(res)==7, str(res)[:400]
        kc=owner.post(f"/api/admin/key-corrections/{W}",json={"changes":[{"question_id":qs[2],"disposition":"bonus_all"}],"note":"tscheck bonus"})
        assert kc.status_code==200, kc.text[:300]
        gv=[]
        for _ in range(30):
            res=get_results(student,aid); gv=[v for v in res.get("grade_versions",[]) if v.get("score_changed")]
            if gv: break
            time.sleep(1)
        assert gv and "Answer key update" in gv[0]["note"], str(res.get("grade_versions"))[:400]
        # Phase 46 T1 (DECISIONS.md): the latest key version is the default score; "Original score" stays one tap away.
        assert _score(res)==12 and res["score_version"]==gv[0]["id"], str(res)[:300]
        org=student.get(f"/api/attempts/{aid}/results",params={"score_version":"original"}).json()["data"]
        assert _score(org)==7, str(org)[:300]  # original kept
        up=student.get(f"/api/attempts/{aid}/results",params={"score_version":gv[0]["id"]}).json()["data"]
        assert _score(up)==12 and "Answer key update" in up["change_note"], str(up.get("change_note"))
        g=owner.get(f"/api/admin/key-corrections/{W}").json()["data"]
        assert g["version"]>=2 and len(g["versions"])>=1, str(g)[:300]
    finally:
        owner.post(f"/api/admin/key-corrections/{W}",json={"changes":[{"question_id":qs[2] if 'qs' in dir() else "x","disposition":"standard","answer":"B"}],"note":"tscheck revert"})
        owner.post("/api/admin/master/status",json={"items":[{"kind":"set","id":W}],"to":"library"})
