import random, uuid, httpx
BASE = "http://localhost:8001/api"
def account(story_days=None):
    for _ in range(10):
        phone = "6001" + "".join(random.choices("0123456789", k=6))
        body = {"name": "tscheck-streak", "phone": phone, "pin": "5172", "pin2": "5172", "exam": "JEE", "guest_id": f"tscheck-{uuid.uuid4()}"}
        if story_days is not None: body["story_days"] = story_days
        r = httpx.post(f"{BASE}/account/create", json=body, timeout=30)
        if r.status_code in (200, 201):
            return {"Authorization": f"Bearer {r.json()['token']}"}
    raise AssertionError(r.text)
