"""Phase 25: profiles head_to_head + privacy (JRN-295), stranger state, seed refusal (JRN-298)."""
import os, subprocess, time, uuid
import httpx

B = "http://localhost:8001/api"
CH = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}
c = httpx.Client(timeout=30)


def account(name):
    g = {"X-Guest-Id": "tscheck-" + uuid.uuid4().hex[:12]}
    for _ in range(5):
        r = c.post(f"{B}/account/create", headers=g, json={"name": name, "phone": f"600007{uuid.uuid4().int % 10000:04d}", "pin": "5172", "pin2": "5172"})
        if r.status_code != 409:
            break
    assert r.status_code in (200, 201), r.text
    h = {"Authorization": "Bearer " + r.json()["token"]}
    c.put(f"{B}/me/exam", headers=h, json={"exam": "JEE"})
    return h


def pid(h):
    return c.get(f"{B}/rf/players/me", headers=h).json()["pid"]


def test_friend_h2h_last_stranger_and_privacy():
    a, b, s = account("tscheck Ana"), account("tscheck Ben"), account("tscheck Sam")
    code = c.get(f"{B}/rf/friends/code", headers=b).json()["code"]
    assert c.post(f"{B}/rf/friends", headers=a, json={"code": code}).status_code == 200
    d = c.post(f"{B}/rf/duels", headers=a, json={"exam": "JEE", "picks": [CH], "mode": "invite", "count": 30, "request_id": uuid.uuid4().hex}).json()
    j = c.post(f"{B}/rf/duels/join", headers=b, json={"code": d["code"], "exam": "JEE"}).json()
    time.sleep(max(0, j["start_at"] - j["server_now"]) + 0.4)
    for i in range(30):
        c.post(f"{B}/rf/duels/{j['id']}/answer", headers=a, json={"index": i, "outcome": "skipped"})
        c.post(f"{B}/rf/duels/{j['id']}/answer", headers=b, json={"index": i, "outcome": "answer", "choice": 0})
    r = c.get(f"{B}/rf/players/{pid(b)}", headers=a)
    assert r.status_code == 200
    p = r.json()
    assert p["is_me"] is False and p["relation"]["friend"] is True
    assert p["head_to_head"]["last"]["id"] == j["id"] and p["head_to_head"]["last"]["picks"]
    assert "friend_code" not in p and "phone" not in r.text.lower() and code not in r.text
    st = c.get(f"{B}/rf/players/{pid(s)}", headers=a)
    assert st.status_code == 200 and st.json()["relation"]["friend"] is False and "friend_code" not in st.json()
    me = c.get(f"{B}/rf/players/me", headers=a).json()
    assert me["is_me"] is True and me["friend_code"] and "relation" not in me


def test_seed_refuses_without_flag():
    env = {k: v for k, v in os.environ.items() if k != "WC_ALLOW_TEST_SEED"}
    r = subprocess.run(["python3", "-m", "features.accounts.seed_test"], cwd="/app/backend", env=env, capture_output=True, text=True, timeout=60)
    assert r.returncode != 0, r.stdout + r.stderr
