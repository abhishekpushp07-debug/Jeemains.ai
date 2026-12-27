"""Phase 13 checks (Rapid Fire, JRN-115..129 server side, Q-37, Q-38). Run: cd /app/backend && python -m pytest tests/test_phase13.py -q
Writes only sprints of throwaway guest ids (rf-test-...); nothing is deleted."""
import time
import uuid

import httpx
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from phones import aged, free_phone  # noqa: E402

API = "http://localhost:8001/api/rf"
LOM = {"subject": "Physics", "chapter": "jee-phy-11-laws-of-motion"}


def guest():
    return {"X-Guest-Id": f"rf-test-{uuid.uuid4().hex[:16]}"}


def deal(h, picks=None, count=30, exam="JEE", **kw):
    return httpx.post(f"{API}/sessions", headers=h, json={"exam": exam, "picks": picks or [LOM], "count": count, "request_id": uuid.uuid4().hex, **kw}, timeout=20)


def test_catalog_tabs():  # JRN-116, JRN-117
    j = httpx.get(f"{API}/catalog?exam=JEE").json()
    assert [t["name"] for t in j["tabs"]] == ["ALL PCM", "English", "Logical Reasoning"]
    assert [s["name"] for s in j["tabs"][0]["subjects"]] == ["Physics", "Chemistry", "Mathematics"]
    heads = [b["heading"] for b in j["tabs"][0]["subjects"][0]["blocks"]]
    assert heads == ["Class 11", "Class 12"]
    n = httpx.get(f"{API}/catalog?exam=NEET").json()
    assert [t["name"] for t in n["tabs"]] == ["ALL PCB"]
    bio = [s for s in n["tabs"][0]["subjects"] if s["name"] == "Biology"][0]
    assert [b["heading"] for b in bio["blocks"]] == ["Botany · Class 11", "Zoology · Class 11", "Botany · Class 12", "Zoology · Class 12"]


def test_deal_counts_and_no_repeat():  # JRN-118, JRN-123
    h = guest()
    for n in (30, 50, 100):
        s = deal(h, [{"subject": "Physics", "chapter": None}], n).json()
        assert len(s["cards"]) == n and s["seconds_per_card"] == 20
        assert len({c["prompt"].strip().lower() for c in s["cards"]}) == n
        assert all(len(c["options"]) == 4 for c in s["cards"])
    assert deal(h, count=40).status_code == 422
    assert deal(h, [{"subject": "Physics", "chapter": "jee-nope"}]).status_code == 404  # REQ-235
    assert deal(h, exam="NEET", picks=[{"subject": "Biology", "chapter": None}]).status_code == 200


def test_recent_cards_dealt_last():  # REQ-215
    h = guest()
    pool = httpx.get(f"{API}/catalog?exam=JEE").json()
    lom = [c for b in pool["tabs"][0]["subjects"][0]["blocks"] for c in b["chapters"] if c["id"] == LOM["chapter"]][0]["count"]
    first = {c["id"] for c in deal(h).json()["cards"]}
    second = {c["id"] for c in deal(h).json()["cards"]}
    if lom >= 60:
        assert not first & second


def test_scoring_tamper_and_idempotent():  # Q-37 (20 scripted sprints incl. tampered), JRN-122
    bad = 0
    for k in range(20):
        h = guest()
        s = deal(h).json()
        cards = s["cards"]
        res = []
        for j, c in enumerate(cards[:12]):
            choice = c["answer"] if j % 3 == 0 else (c["answer"] + 1) % 4
            res.append({"card_id": c["id"], "outcome": "correct", "choice": choice, "ms": 999999})  # claims all correct
        res += [{"card_id": "not-a-card", "outcome": "correct", "choice": 0, "ms": 5}, dict(res[0])]  # unknown + duplicate
        if k % 4 == 0:
            res.append({"card_id": cards[13]["id"], "outcome": "timed_out", "choice": None, "ms": 25000})
        aged(s["id"])  # P116 triage: a scripted round, answered at once
        done = httpx.post(f"{API}/sessions/{s['id']}/complete", headers=h, json={"results": res}).json()
        expect = sum(1 for j in range(12) if j % 3 == 0)
        sm = done["summary"]
        ok = sm["correct"] == expect and sm["incorrect"] == 12 - expect and sm["total"] == 30 and max(r["ms"] for r in done["results"]) <= 21000
        ok &= sm["skipped"] == 30 - 12 - (1 if k % 4 == 0 else 0) and len(done["results"]) == 30
        again = httpx.post(f"{API}/sessions/{s['id']}/complete", headers=h, json={"results": [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 1} for c in cards]}).json()
        ok &= again["summary"] == sm
        bad += not ok
    print(f"Q-37 mismatches: {bad} / 20")
    assert bad == 0


def test_offline_sent_three_times_is_one_sprint():  # Q-38, JRN-124
    h = guest()
    cards = deal(h).json()["cards"]
    body = {"request_id": "off-" + uuid.uuid4().hex, "exam": "JEE", "picks": [LOM], "card_ids": [c["id"] for c in cards],
            "results": [{"card_id": c["id"], "outcome": "correct", "choice": c["answer"], "ms": 3000} for c in cards[:5]], "played_at": "2026-12-10T10:00:00Z"}
    ids = {httpx.post(f"{API}/sessions/offline", headers=h, json=body).json()["id"] for _ in range(3)}
    hist = httpx.get(f"{API}/history?exam=JEE", headers=h).json()["items"]
    dup = sum(1 for x in hist if x["id"] in ids) - 1
    print(f"Q-38 duplicates: {dup}")
    assert len(ids) == 1 and dup == 0
    assert hist[0]["label"] == "Laws of Motion" and hist[0]["summary"]["correct"] == 5


def test_history_newest_first_review_and_repeat():  # JRN-121, JRN-125
    h = guest()
    for _ in range(2):
        s = deal(h).json()
        httpx.post(f"{API}/sessions/{s['id']}/complete", headers=h, json={"results": [{"card_id": s["cards"][0]["id"], "outcome": "incorrect", "choice": (s["cards"][0]["answer"] + 1) % 4, "ms": 100}]})
        time.sleep(0.01)
    items = httpx.get(f"{API}/history?exam=JEE", headers=h).json()["items"]
    assert len(items) == 2 and items[0]["completed_at"] >= items[1]["completed_at"]
    rv = httpx.get(f"{API}/sessions/{items[0]['id']}", headers=h).json()
    missed = [r["card_id"] for r in rv["results"] if r["outcome"] != "correct"]
    rep = deal(h, card_ids=missed[:7], picks=None).json()
    assert [c["id"] for c in rep["cards"]] == missed[:7] and rep["mode"] == "repeat_missed"
    assert httpx.get(f"{API}/sessions/{items[0]['id']}", headers=guest()).status_code == 404  # not someone else's


def test_bank_parts():  # REQ-226
    b = httpx.get(f"{API}/bank?exam=NEET").json()
    assert {p["subject"] for p in b["parts"]} == {"Physics", "Chemistry", "Biology"}
    p = b["parts"][0]
    r = httpx.get(f"{API}/bank/part?exam=NEET&subject={p['subject']}", timeout=30)
    assert len(r.json()["cards"]) == p["cards"] and r.headers["etag"].strip('"') == p["hash"]
    assert httpx.get(f"{API}/bank/part?exam=NEET&subject={p['subject']}", headers={"If-None-Match": r.headers["etag"]}).status_code == 304


def test_needs_a_player():
    assert httpx.post(f"{API}/sessions", json={"exam": "JEE", "picks": [LOM], "count": 30, "request_id": "x" * 10}).status_code == 401


def test_guest_sprints_merge_once():  # JRN-127, REQ-234
    import random
    gid = f"rf-test-{uuid.uuid4().hex[:16]}"
    h = {"X-Guest-Id": gid}
    s = deal(h).json()
    httpx.post(f"{API}/sessions/{s['id']}/complete", headers=h, json={"results": []})
    phone = free_phone()
    r = httpx.post("http://localhost:8001/api/account/create", json={"name": "RF Test", "phone": phone, "pin": "5172", "pin2": "5172", "guest_id": gid})
    if r.status_code == 409:  # number taken by an earlier run: sign in with the same guest (merge must not repeat)
        r = httpx.post("http://localhost:8001/api/account/signin", json={"phone": phone, "pin": "5172", "guest_id": gid})
    tok = r.json()["token"]
    items = httpx.get(f"{API}/history?exam=JEE", headers={"Authorization": f"Bearer {tok}"}).json()["items"]
    assert sum(1 for x in items if x["id"] == s["id"]) == 1
    assert httpx.get(f"{API}/history?exam=JEE", headers=h).json()["items"] == []
