"""High chance questions (backend/high_chance.py): what the phone is handed from the website's two doors."""
import high_chance as hc


def test_a_subject_is_open_only_on_an_exact_true_with_questions():
    bank = hc.shape_bank({"subjects": {"Physics": {"open": True, "count": 100}, "Chemistry": {"open": "true", "count": 100},
                                       "Mathematics": {"open": True, "count": 0}, "Biology": {"open": True, "count": 9}}})
    assert [s["name"] for s in bank["subjects"]] == ["Physics", "Chemistry", "Mathematics"]  # always these three, in order
    assert [(s["open"], s["count"]) for s in bank["subjects"]] == [(True, 100), (False, 0), (False, 0)]
    assert bank["max_questions"] == 75 and bank["max_minutes"] == 180 and bank["marks"] == {"correct": 4, "wrong": -1}
    assert "look" not in bank and "sample" not in bank


def test_nothing_from_the_website_is_every_subject_closed():
    for said in ({}, None, [], {"subjects": []}, {"subjects": {"Physics": True}}, {"subjects": {"Physics": {"open": True, "count": 1.5}}}):
        assert all(not s["open"] and s["count"] == 0 for s in hc.shape_bank(said)["subjects"]), said


def test_the_website_may_lower_the_top_never_raise_it():
    assert hc.shape_bank({"max_questions": 30})["max_questions"] == 30
    assert hc.shape_bank({"max_questions": 90})["max_questions"] == 75
    assert hc.shape_bank({"minutes_per_question": {"Physics": 2, "Chemistry": True}})["minutes"] == {"Physics": 2.0, "Chemistry": 1.6, "Mathematics": 3.2}


def test_the_look_and_the_sample_are_said_only_when_asked():
    assert hc.shape_bank({}, look=True)["look"] is True
    assert hc.shape_bank({}, look=True, sample=True)["sample"] is True


def test_time_is_the_rule_three_hours_at_most():
    assert hc.mock_minutes({"Physics": 10, "Chemistry": 10, "Mathematics": 10}) == 72
    assert hc.mock_minutes({"Physics": 25, "Chemistry": 25, "Mathematics": 25}) == 180
    assert hc.mock_minutes({"Physics": 75}) == 180 and hc.mock_minutes({"Chemistry": 75}) == 120
    assert hc.mock_minutes({"Mathematics": 56}) == 180 and hc.mock_minutes({"Mathematics": 75}) == 180  # never more, the count stays


def test_questions_carry_their_chapter_and_never_their_options():
    page = {"items": [{"id": "hcq-001", "number": 3, "type": "integer", "text": "Find $x$", "chapter": "Kinematics", "options": ["a"], "answer": "2", "solution": "s"},
                      {"id": "hcq-001", "text": "twice"}, {"id": "hcq-002", "text": "", "stem": []}, {"id": "hcq-003", "stem": [{"url": "https://x.test/a.png", "w": 300, "h": 80}]}]}
    got = hc.shape_questions("Physics", [page])
    assert got["subject"] == "Physics" and got["total"] == 2
    assert got["items"][0] == {"id": "hcq-001", "n": 3, "type": "integer", "text": "Find $x$", "stem": [], "chapter": "Kinematics"}
    assert got["items"][1]["chapter"] == "" and got["items"][1]["stem"][0]["url"] == "https://x.test/a.png"
    assert hc.shape_questions("Physics", [{"items": []}]) is None


class _Res:
    status_code, is_success = 404, False

    def json(self):
        return {}


class _Cursor:
    def __init__(self, rows):
        self.rows = rows

    def sort(self, *a):
        return self

    async def to_list(self, n):
        return self.rows


class _Db:
    class rf_meta:
        @staticmethod
        async def find_one(*a, **k):
            return {"value": True}

    class jl_jars:
        @staticmethod
        async def find_one(*a, **k):
            return None

    class high_chance_sample:
        @staticmethod
        def find(query, *a):
            rows = [{"_id": "s-p-1", "subject": "Physics", "n": 1, "chapter": "Kinematics", "type": "mcq", "text": "Made up"},
                    {"_id": "s-c-1", "subject": "Chemistry", "n": 1, "chapter": "Redox", "type": "mcq", "text": "Made up"}]
            return _Cursor([r for r in rows if not query or r["subject"] == query["subject"]])


def _bank(monkeypatch, mongo):
    """GET /api/high-chance/bank while the website's door answers 404 and the look row says yes."""
    import asyncio
    from starlette.requests import Request

    async def grant(db, token):
        return {"sid": "sid-1"}

    async def site(*a, **k):
        return _Res()

    monkeypatch.setenv("MONGO_URL", mongo)
    monkeypatch.setenv("JEELIVE_API", "https://site.test/api")
    monkeypatch.setattr(hc, "verified_grant", grant)
    monkeypatch.setattr(hc, "canonical_request", site)
    monkeypatch.setattr(hc.cache, "disabled", True, raising=False)
    hc._look.update(value=False, read=float("-inf"))
    route = next(r for r in hc.make_router(_Db(), lambda: object()).routes if r.path == "/high-chance/bank")
    res = asyncio.run(route.endpoint(Request({"type": "http", "headers": [(b"authorization", b"Bearer t")]})))
    import json
    return json.loads(res.body)


def test_the_sample_shows_on_the_workspace_only(monkeypatch):
    home = _bank(monkeypatch, "mongodb://localhost:27017")
    assert home["look"] is True and home["sample"] is True
    assert [(s["name"], s["open"], s["count"]) for s in home["subjects"]] == [("Physics", True, 1), ("Chemistry", True, 1), ("Mathematics", False, 0)]
    away = _bank(monkeypatch, "mongodb+srv://user:pw@cluster.example.net/db")  # production: the row is never read
    assert "look" not in away and "sample" not in away and not any(s["open"] for s in away["subjects"])
