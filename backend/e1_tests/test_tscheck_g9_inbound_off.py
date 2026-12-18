import os
import httpx
from launch_state import launched, flag_on  # Phase 111
REAL_RANK = bool(os.environ.get("WITCIRCLE_APP_API"))  # Phase 109: Rank may be On with only the real Rank API address
B = "http://localhost:8001"
CALM = "Abhi jud nahi paaya. Thodi der baad try karein."
def test_status_off():
    r = httpx.get(B + "/api/witcircle/status"); d = r.json()["data"]
    assert r.status_code == 200 and set(d) == {"rank", "rapid_fire"} and d["rapid_fire"] is flag_on("witcircle_rapid_fire") and (d["rank"] is False or REAL_RANK), r.text
def test_student_doors_calm_and_signed_in(student):
    for p in ("/api/witcircle/dream", "/api/witcircle/mission", "/api/witcircle/rapid-fire", "/api/witcircle/rank/meta"):
        r = student.get(p); assert r.status_code == 503 and r.json().get("message") == CALM, (p, r.status_code, r.text[:150])
    r = student.post("/api/witcircle/rank/predict", json={"score": 612, "category": "General", "state": "Delhi"})
    assert r.status_code == 503, r.text[:150]
    assert student.get("/api/auth/me").status_code == 200
def test_owner_card_and_409(owner):
    r = owner.get("/api/admin/witcircle-feed"); assert r.status_code == 200
    if not REAL_RANK:
        r = owner.put("/api/admin/witcircle-relays", json={"rank": True}); assert r.status_code == 409, r.text[:200]
    r = owner.put("/api/admin/witcircle-relays", json={"rapid_fire": True}); assert r.status_code == 409, r.text[:200]
    d = httpx.get(B + "/api/witcircle/status").json()["data"]
    assert d["rapid_fire"] is flag_on("witcircle_rapid_fire") and (d["rank"] is False or REAL_RANK)
def test_student_403(student):
    assert student.put("/api/admin/witcircle-relays", json={"rank": False}).status_code == 403
