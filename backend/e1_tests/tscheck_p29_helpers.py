import uuid, httpx, pytest
BASE = "http://localhost:8001/api"
WHO = {"category": "GEN", "female": False, "pwd": False, "state": "Delhi"}



def new_guest(c):
    g = "tscheck-" + uuid.uuid4().hex[:10]
    c.get("/rf/shop", headers={"X-Guest-Id": g}); return g
def dream(i):
    return {"id": f"jee-{i}", "exam": "jee", "college": f"tscheck NIT {i}", "branch": "CSE", "need": 180.0, "range": [170, 195], "note": "estimate", "at": 1.7e12}
@pytest.fixture
def c():
    with httpx.Client(base_url=BASE, timeout=60) as cl: yield cl
