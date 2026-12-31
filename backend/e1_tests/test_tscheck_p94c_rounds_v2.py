import time, uuid
import httpx
from p91_helpers import B, CH_P, H, pack, _db

CREATED = []


def gid(tag):
    return f"tscheck-p94c-{tag}-{uuid.uuid4().hex[:8]}"


def start2(g, level=17, ch=CH_P):
    r = httpx.post(f"{B}/sessions", json={"chapter_id": ch, "level": level, "rules_version": "2.0.0"}, headers=H(g), timeout=30)
    if r.status_code == 201:
        CREATED.append(r.json()["session_id"])
    return r


def play2(cfg, sets, seed=7, max_n=400):
    from features.match.engine.v2 import start_round, step, deck_content
    from features.match.engine.core import rng_next, seed_state
    c = deck_content(cfg, sets)
    r, _ = start_round(cfg, sets)
    rs, mv = seed_state(seed), ""
    while not r["over"] and len(mv) < max_n:
        x, rs = rng_next(rs)
        ch = "ULDR"[int(x * 4)]
        r, _ = step(r, ch, 80, c)
        mv += ch
    return r, {"rules_version": cfg["rules_version"], "config": cfg, "moves": mv, "ms": [80] * len(mv), "tail_ms": 0 if r["over"] else 100, "timeouts": []}


def fin(g, sid, log):
    return httpx.post(f"{B}/sessions/{sid}/finish", json={"log": log}, headers=H(g), timeout=60)


def teardown_module():
    if CREATED:
        _db["match_sessions"].delete_many({"session_id": {"$in": CREATED}})


def test_start_fields_and_genuine_finish():
    g = gid("ok")
    r = start2(g, 17)
    assert r.status_code == 201, r.text[:300]
    d = r.json()
    assert d["rules_version"] == "3.0.0" and d["time_limit_s"] == 300 and d["round_no"] == 0  # P140 tv7: fresh rounds 3.0.0, 300 s flat
    assert d["deck_set_ids"] and len(d["deck_set_ids"]) == 3 and "best" in d and len(d["sets"]) == 3
    best = None
    for seed in range(1, 40):
        rr, log = play2(d["config"], d["sets"], seed)
        if rr["over"] == "cleared":
            best = (rr, log); break
    rr, log = best or play2(d["config"], d["sets"], 1)
    time.sleep(max(0, (sum(log["ms"]) + log["tail_ms"]) / 1000 - 1.5))
    f = fin(g, d["session_id"], log)
    assert f.status_code == 200, f.text[:300]
    j = f.json()
    assert j["verified"] and j["score"] == rr["score"] and j["stars"] == rr["stars"]
    if j["cleared"]:
        assert j["next_level"] == 18 and j["best"]["score"] == j["score"]
    else:
        assert j["next_level"] == 17
    print("cleared", j["cleared"], "score", j["score"], "stars", j["stars"])


def test_tampered_logs_bad_timer():
    g = gid("bad")
    for tamper in ("short", "timeouts", "beyond"):
        d = start2(g, 17).json()
        _, log = play2(d["config"], d["sets"], 3, max_n=6)
        log["tail_ms"] = 100
        if tamper == "short":
            log["ms"][1] = 50
        elif tamper == "timeouts":
            log["timeouts"] = [2]
        else:
            log["tail_ms"] = 46000 + 5 * 15000 + 1000
        f = fin(g, d["session_id"], log)
        assert f.status_code == 422 and f.json()["error"]["code"] == "bad_timer", (tamper, f.text[:200])


def test_rotation_unseen_and_failed_return():
    g = gid("rot")
    decks = []
    for i in range(4):
        d = start2(g, 17).json()
        assert d["round_no"] == i
        decks.append(set(d["deck_set_ids"]))
        _, log = play2(d["config"], d["sets"], 5, max_n=3)  # not cleared -> failed round
        time.sleep(0.4)
        f = fin(g, d["session_id"], log)
        assert f.status_code == 200 and not f.json()["cleared"], f.text[:200]
    assert not (decks[0] & decks[1]) and not (decks[1] & decks[2]), decks  # unseen preferred
    assert decks[0] <= (decks[1] | decks[2] | decks[3]), decks  # failed round 0 sets back within 3 rounds


def test_back_compat_101():
    from p91_helpers import play
    g = gid("v1")
    r = httpx.post(f"{B}/sessions", json={"chapter_id": CH_P, "level": 40}, headers=H(g), timeout=30)
    assert r.status_code == 201, r.text[:200]
    d = r.json(); CREATED.append(d["session_id"])
    assert d["config"]["rules_version"] == "1.0.1"
    _, log = play(d["config"], pack(CH_P)["sets"])
    f = fin(g, d["session_id"], log)
    assert f.status_code == 200 and f.json()["verified"], f.text[:200]
