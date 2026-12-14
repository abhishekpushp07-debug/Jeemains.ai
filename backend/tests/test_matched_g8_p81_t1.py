import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
# Phase 81 G8 Matched read-only checks (T1, iteration 410). Only GET + login + guard probes; nothing saved.
import os
import re
import json
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')
OWNER = {"email": "preview-owner@neetlive.ai", "password": os.environ['ADMIN_PASSWORD']}
STUDENT = {"phone": "9000062062", "pin": "6262"}
UA = {"User-Agent": "Mozilla/5.0 T1-tester"}
AIW = re.compile(r"\b(AI|model|gpt|claude)\b", re.I)


def unwrap(r):
    j = r.json()
    return j.get("data", j) if isinstance(j, dict) else j


@pytest.fixture(scope="module")
def owner():
    s = requests.Session(); s.headers.update(UA)
    r = s.post(f"{BASE_URL}/api/auth/login", json=OWNER)
    if r.status_code != 200:
        pytest.skip(f"owner login {r.status_code}")
    return s


@pytest.fixture(scope="module")
def student():
    s = requests.Session(); s.headers.update(UA)
    r = s.post(f"{BASE_URL}/api/auth/phone", json=STUDENT)
    if r.status_code != 200:
        pytest.skip(f"student login {r.status_code} {r.text[:200]}")
    return s


# Students tak owner view: card off, TEST paper listed, not published
def test_owner_students_view(owner):
    r = owner.get(f"{BASE_URL}/api/admin/matched-students")
    assert r.status_code == 200, r.text[:300]
    d = unwrap(r); print(json.dumps(d)[:1500])
    assert d["card"] == "off"
    rows = [x for x in d["shifts"] if x.get("set_id") == "TEST-g8-neet-paper"]
    assert len(rows) == 1
    assert not rows[0].get("published")


# Real papers: TEST G8 paper counted, unlive
def test_owner_papers(owner):
    r = owner.get(f"{BASE_URL}/api/admin/matched/papers")
    assert r.status_code == 200
    txt = r.text
    print(txt[:2000])
    assert "TEST G8 NEET paper (fixture)" in txt


# Review: 8 pairs grade A
def test_owner_review(owner):
    r = owner.get(f"{BASE_URL}/api/admin/matched/review")
    assert r.status_code == 200
    print(r.text[:2500])
    d = unwrap(r)
    cards = sorted({i["card"] for i in d["items"] if i["paper"] == "TEST-g8-neet-paper"})
    assert cards == ["M01-Q001", "M01-Q002", "M01-Q003", "M01-Q004"]
    assert all(i["pct"] == 100 for i in d["items"])
    assert all(not re.search(r"shift", i["shift"], re.I) for i in d["items"])


# Papers row reports 8 pairs, 10 read, counted, unlive
def test_owner_paper_row(owner):
    d = unwrap(owner.get(f"{BASE_URL}/api/admin/matched/papers"))
    row = [x for x in d["auto"] if x["set_id"] == "TEST-g8-neet-paper"][0]
    assert row["pairs"] == 8 and row["work"]["read"] == 10 and row["counted"] is True
    assert row["site"]["state"] == "unlive"


# Student matched list empty
def test_student_matched_empty(student):
    r = student.get(f"{BASE_URL}/api/matched")
    assert r.status_code == 200, r.text[:300]
    d = unwrap(r); print(d)
    assert d.get("shifts") == [] and d.get("mocks") == [] and d.get("card") == "off"
    assert not AIW.search(json.dumps(d))


# Student cannot start the Off TEST paper
def test_student_start_404(student):
    r = student.post(f"{BASE_URL}/api/sets/TEST-g8-neet-paper/start", json={"start_key": "t1probe" + "0" * 24})
    print(r.status_code, r.text[:300])
    assert r.status_code == 404


# Student matched shift doc hidden
def test_student_shift_doc_hidden(student):
    r = student.get(f"{BASE_URL}/api/matched/TEST-g8-neet-paper")
    print(r.status_code, r.text[:300])
    assert r.status_code in (404, 422)


# Student 403 on admin matched + matched-students
@pytest.mark.parametrize("ep", ["matched/summary", "matched/papers", "matched/review", "matched/issues",
                                "matched/trial", "matched-students", "matched/yaad/cards/list"])
def test_student_403(student, ep):
    r = student.get(f"{BASE_URL}/api/admin/{ep}")
    assert r.status_code == 403, f"{ep} {r.status_code}"


# Yaad card list with subject/level filters (owner, GET only)
@pytest.mark.parametrize("q", ["subject=Physics", "subject=Zoology&level=hard", "level=extremely_hard", "subject=&level="])
def test_yaad_filters(owner, q):
    r = owner.get(f"{BASE_URL}/api/admin/matched/yaad/cards/list?page=1&{q}")
    assert r.status_code == 200, r.text[:300]
    d = unwrap(r); print(q, d.get("total"), d.get("pages"))
    assert "items" in d and "total" in d


# Bad level value rejected or ignored (not 500)
def test_yaad_filter_bad(owner):
    r = owner.get(f"{BASE_URL}/api/admin/matched/yaad/cards/list?page=1&level=bogus&subject=Mathematics")
    print(r.status_code, r.text[:200])
    assert r.status_code in (200, 400, 422)
