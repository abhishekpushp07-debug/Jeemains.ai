import hashlib, hmac, time, uuid, httpx, os
from urllib.parse import urlencode
from launch_state import launched, flag_on  # Phase 111
B = "http://localhost:8001"
FEEDS = ["catalogue","papers","series","score650","high-chance","chapter-wise","choice","misfire","keys","results","rank","matched","matched-cards","pictures"]
def sig(path, params, key="tscheck-any-key"):
    ts = str(int(time.time())); n = uuid.uuid4().hex
    m = f"{ts}\n{n}\nGET\n{path}\n{urlencode(sorted(params.items()))}".encode()
    return {"X-Feed-Timestamp": ts, "X-Feed-Nonce": n, "X-Feed-Signature": hmac.new(key.encode(), m, hashlib.sha256).hexdigest()}
def test_preview_key_unset():
    env = open("/app/backend/.env").read()
    assert "WITCIRCLE_FEED_KEY" not in env and not os.environ.get("WITCIRCLE_FEED_KEY")
def test_every_door_off_signed_and_unsigned():
    c = httpx.Client(base_url=B, timeout=15); prm = {"cursor": "0", "limit": "500"}
    paths = ["/api/feed/v1"] + [f"/api/feed/v1/{f}" for f in FEEDS + ["nosuch-feed"]]
    for p in paths:
        for h in ({}, sig(p, prm if p != "/api/feed/v1" else {})):
            r = c.get(p, params=prm if p != "/api/feed/v1" else None, headers=h)
            assert r.status_code == 503 and r.json() == {"off": True}, (p, r.status_code, r.text[:100])
    r = c.get("/api/media/feed/v1/" + "a"*64 + ".png"); assert r.status_code == 503 and r.json() == {"off": True}
def test_owner_card_off_no_key_and_switch_409(owner):
    r = owner.get("/api/admin/witcircle-feed"); assert r.status_code == 200, r.text
    t = r.text; d = r.json().get("data", r.json())
    assert d.get("on") is flag_on("witcircle_feed"), t[:300]
    r = owner.put("/api/admin/witcircle-feed", json={"on": True}); assert r.status_code == 409, r.text
    assert owner.get("/api/admin/witcircle-feed").json().get("data", {}).get("on", False) is flag_on("witcircle_feed")   # Phase 111: On, still refusing without its key
def test_student_403(student):
    assert student.get("/api/admin/witcircle-feed").status_code == 403
def test_student_paths_ok_while_feed_off(student):
    assert student.get("/api/auth/me").status_code == 200
