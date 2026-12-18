"""Phase 111 preview (read-only): switches summary, auth gates, Rank live, Student Choice empty pool."""
import httpx
B = "http://localhost:8001"


def test_switches_summary_owner(owner):
    r = owner.get("/api/admin/switches")
    assert r.status_code == 200, r.text[:200]
    sw = r.json()["data"]["switches"]
    assert len(sw) == 18, len(sw)
    assert sum(1 for s in sw if s["on"]) == 10
    for s in sw:
        assert s.get("reason") and s.get("link") and isinstance(s["on"], bool)


def test_switches_gate():
    assert httpx.get(B + "/api/admin/switches").status_code == 401


def test_switches_student_403(student):
    assert student.get("/api/admin/switches").status_code == 403


def test_rank_meta_live(student):
    r = student.get("/api/rank/neet")
    assert r.status_code == 200 and r.json().get("tables"), r.text[:300]
    e = student.post("/api/rank/neet/estimate", json={"mode": "marks", "value": 600})
    assert e.status_code == 200 and e.json()["years"][0]["rank"]["mid"] > 0, e.text[:300]


def test_choice_empty_pool_422(student):
    st = student.get("/api/choice/status")
    assert st.status_code == 200, st.text[:200]
    import uuid
    for body in ({"mode": "random", "count": 3}, {"mode": "pick", "question_ids": ["tscheck-p111-none"]}):
        r = student.post("/api/choice/papers", json={"exam": "neet-ug", "request_key": "tscheck-p111-" + uuid.uuid4().hex, **body})
        assert r.status_code == 422, (r.status_code, r.text[:300])
        assert "detail" in r.json() and not isinstance(r.json()["detail"], list) or "aa" in r.text, r.text[:300]
