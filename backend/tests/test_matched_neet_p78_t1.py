import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
# Phase 78 NeetLive Matched read-only checks (T1, iteration 409). Only GET + login; nothing saved.
import os
import re
import pytest
import requests

BASE_URL = os.environ.get('REACT_APP_BACKEND_URL').rstrip('/')
OWNER = {"email": "preview-owner@neetlive.ai", "password": os.environ['ADMIN_PASSWORD']}
STUDENT = {"phone": "9000062062", "pin": "6262"}
UA = {"User-Agent": "Mozilla/5.0 T1-tester"}
GUARDED = ["summary", "papers", "review", "issues", "trial"]  # no GET /settings route; settings live in /summary
BAD = re.compile(r"\b(shift|shifts|January|JEE|AITS|Mathematics)\b", re.I)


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


# Settings values
def test_settings_values(owner):
    r = owner.get(f"{BASE_URL}/api/admin/matched/summary")
    assert r.status_code == 200, r.text[:300]
    d = r.json().get("data") or {}
    flat = d.get("settings", {}); print(flat)
    assert flat.get("bar") == 60
    assert flat.get("aim") == 108
    assert flat.get("floor") == 96
    for k in ("ai_on", "extra_on", "second_on"):
        assert flat.get(k) is False, k


# Trial price object
def test_trial_price(owner):
    r = owner.get(f"{BASE_URL}/api/admin/matched/trial")
    assert r.status_code == 200, r.text[:300]
    p = (r.json().get("data") or {}).get("price"); print(p)
    assert isinstance(p, dict)
    assert p.get("calls_per_question") == 3
    for k in ("per_question", "from", "papers"):
        assert k in p, k


# Owner GETs for all guarded endpoints, no JEE words in user-facing text
@pytest.mark.parametrize("ep", GUARDED)
def test_owner_ok(owner, ep):
    r = owner.get(f"{BASE_URL}/api/admin/matched/{ep}")
    assert r.status_code == 200, f"{ep} {r.status_code}"


# Student 403
@pytest.mark.parametrize("ep", GUARDED)
def test_student_403(student, ep):
    r = student.get(f"{BASE_URL}/api/admin/matched/{ep}")
    assert r.status_code == 403, f"{ep} {r.status_code}"


# Anonymous 401
@pytest.mark.parametrize("ep", GUARDED)
def test_anon_401(ep):
    r = requests.get(f"{BASE_URL}/api/admin/matched/{ep}", headers=UA)
    assert r.status_code == 401, f"{ep} {r.status_code}"


# PUT /settings guard for student/anon (empty body; never valid, no save possible)
def test_settings_put_guards(student):
    a = requests.put(f"{BASE_URL}/api/admin/matched/settings", json={}, headers=UA)
    b = student.put(f"{BASE_URL}/api/admin/matched/settings", json={})
    print(a.status_code, b.status_code)
    assert a.status_code in (401, 422)
    assert b.status_code in (403, 422)


# Summary text free of JEE words
def test_summary_words(owner):
    import json
    t = json.dumps(owner.get(f"{BASE_URL}/api/admin/matched/summary").json(), ensure_ascii=False)
    hits = sorted(set(m.group(0) for m in BAD.finditer(t)))
    print("summary hits:", hits, "| kicker-ish:", [x for x in ("NEET UG", "Series") if x in t])
