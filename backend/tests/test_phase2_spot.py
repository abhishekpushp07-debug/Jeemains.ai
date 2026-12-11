# Phase 2 spot checks (T1): content syllabus/chapters/report, ETag 304, openapi, home stories row
import os
import pytest
import requests
from dotenv import load_dotenv

load_dotenv('/app/frontend/.env')
BASE = os.environ.get('EXPO_PUBLIC_BACKEND_URL').rstrip('/') + '/api'


def test_syllabus_neet_biology_groups():
    r = requests.get(f"{BASE}/content/syllabus", params={"exam": "NEET"})
    assert r.status_code == 200
    d = r.json()
    print(list(d.keys()))
    subjects = d.get("subjects")
    names = [s.get("name") or s.get("subject") for s in subjects]
    print(names)
    bio = [s for s in subjects if (s.get("name") or s.get("subject")) == "Biology"][0]
    groups = bio.get("groups")
    gnames = [g.get("name") for g in groups]
    assert gnames == ["Botany", "Zoology"], gnames
    for g in groups:
        classes = [str(c.get("class") or c.get("cls") or c.get("name")) for c in g.get("classes")]
        print(g["name"], classes)
        assert any("11" in c for c in classes) and any("12" in c for c in classes)


@pytest.mark.parametrize("q", [{}, {"exam": "BITSAT"}, {"exam": "jee"}])
def test_syllabus_400(q):
    r = requests.get(f"{BASE}/content/syllabus", params=q)
    assert r.status_code == 400 and r.json()["detail"] == "exam must be JEE or NEET"


def test_chapter_404():
    r = requests.get(f"{BASE}/content/chapters/TEST_nope")
    assert r.status_code == 404 and r.json()["detail"] == "chapter not found"


def test_etag_304_and_gzip():
    r = requests.get(f"{BASE}/content/syllabus", params={"exam": "JEE"}, headers={"Accept-Encoding": "gzip"})
    assert r.status_code == 200
    et = r.headers.get("ETag")
    print("ETag", et, "enc", r.headers.get("Content-Encoding"))
    assert et
    assert r.headers.get("Content-Encoding") == "gzip"
    r2 = requests.get(f"{BASE}/content/syllabus", params={"exam": "JEE"}, headers={"If-None-Match": et})
    assert r2.status_code == 304 and not r2.content


def test_chapter_ok_and_304():
    syl = requests.get(f"{BASE}/content/syllabus", params={"exam": "NEET"}).json()
    import json
    txt = json.dumps(syl)
    import re
    ids = re.findall(r'"id": "([^"]+)"', txt)
    cid = None
    for i in ids:
        r = requests.get(f"{BASE}/content/chapters/{i}")
        if r.status_code == 200:
            cid = i
            break
    assert cid, "no chapter id resolved"
    print("chapter", cid, list(r.json().keys()))
    r2 = requests.get(f"{BASE}/content/chapters/{cid}", headers={"If-None-Match": r.headers["ETag"]})
    assert r2.status_code == 304


def test_report_neet_shared():
    r = requests.get(f"{BASE}/content/report")
    assert r.status_code == 200
    d = r.json()
    import json
    s = json.dumps(d)
    print(s[:1500])
    assert "NEET" in s and ("shared" in s.lower())


def test_openapi_routes():
    paths = requests.get(f"{BASE}/openapi.json").json()["paths"]
    for p in ["/api/content/syllabus", "/api/content/chapters/{chapter_id}", "/api/content/report"]:
        assert p in paths, p


def test_home_stories_rows():
    d = requests.get(f"{BASE}/app/home").json()
    by = d["stories"]["by_exam"]
    assert [s["id"] for s in by["JEE"]] == [f"jee-{s}-{c}" for s in ["physics", "chemistry", "maths"] for c in ["11", "12"]]
    assert [s["id"] for s in by["NEET"]] == [f"neet-{s}-{c}" for s in ["physics", "chemistry", "botany", "zoology"] for c in ["11", "12"]]
    assert all(s["state"] == "soon" for s in by["JEE"] + by["NEET"])
