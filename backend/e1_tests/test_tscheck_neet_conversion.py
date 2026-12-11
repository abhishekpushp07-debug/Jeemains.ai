import collections, httpx
B = "http://localhost:8001"


def test_catalogue_neet_only(student):
    r = student.get("/api/catalog/exams")
    assert r.status_code == 200
    items = r.json()["data"]["items"]
    assert [i["slug"] for i in items] == ["neet-ug"]
    assert items[0]["subjects"] == ["Physics", "Chemistry", "Botany", "Zoology"]


def test_syllabus_82(student):
    r = student.get("/api/high-chance/chapters")
    assert r.status_code == 200
    s = r.json()["data"]["syllabus"]
    c = collections.Counter(i["subject"] for i in s)
    assert len(s) == 82 and dict(c) == {"Physics": 29, "Chemistry": 21, "Botany": 17, "Zoology": 15}, dict(c)


def test_series_neet(student):
    for p in ("/api/series/all-india-neet", "/api/series/all-india-jee"):
        r = student.get(p)
        assert r.status_code == 200, (p, r.text[:200])
        assert r.json()["data"]["title"] == "All India NEET Test Series"


def test_health_openapi(owner):
    r = httpx.get(B + "/api/health")
    assert r.status_code == 200 and r.json()["data"]["service"] == "neetlive.ai"
    assert httpx.get(B + "/api/openapi.json").status_code == 401
    r = owner.get("/api/openapi.json")
    assert r.status_code == 200 and len(r.json()["paths"]) >= 492
