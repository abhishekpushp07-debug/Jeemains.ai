import time, httpx
from launch_state import launched, flag_on  # Phase 111
def test_dream_mission_503_fast(student):
    for p in ["/api/dream","/api/mission/me"]:
        t=time.time(); r=student.get(p); assert r.status_code==503,(p,r.status_code,r.text[:200]); assert time.time()-t<2
    assert student.get("/api/auth/me").status_code==200
def test_rapid_fire_not_available(student):
    r=student.get("/api/rapid-fire/state"); assert r.status_code in (200,404,503) and ("true" not in r.text or flag_on("rapid_fire")), r.text[:200]   # Phase 111: one sign-in On; the button hides while the arena link is empty
    for p,b in [("/api/rapid-fire/check",{"links":["tscheck-x"]}),("/api/rapid-fire/exchange",{"code":"a"*43,"verifier":"b"*43,"return_to":"/home"})]:
        r=student.post(p,json=b); print(p,r.status_code,r.text[:200])
        assert r.status_code in (404,410,501,503) or (r.status_code==200 and "true" not in r.text), (p,r.status_code,r.text[:200])
def test_ceo_no_key():
    r=httpx.get("http://localhost:8001/api/ceo/v1/summary"); assert r.status_code in (401,503); assert "students" not in r.text.lower() or len(r.text)<300
