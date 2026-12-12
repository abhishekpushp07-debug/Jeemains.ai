# Phase 66: HC ai-cost owner-only + Score 650 format files owner-only (public preview URL)
import os, time
import pytest
import requests

def _env(name):
    v = os.environ.get(name)
    if v:
        return v
    for line in open("/app/frontend/.env"):
        if line.startswith(name + "="):
            return line.split("=", 1)[1].strip()

BASE = _env("REACT_APP_BACKEND_URL").rstrip("/")

def _owner_creds():
    txt = open("/app/memory/test_credentials.md").read()
    email = txt.split("- Email: `")[1].split("`")[0]
    pw = txt.split("- Password: `")[1].split("`")[0]
    return email, pw

def _req(s, m, url, **kw):
    for _ in range(5):
        r = s.request(m, url, timeout=60, **kw)
        if r.status_code == 429 and "server-timing" not in {k.lower() for k in r.headers}:
            time.sleep(8); continue
        if "Performing security verification" in r.text[:3000]:
            time.sleep(8); continue
        return r
    return r

@pytest.fixture(scope="module")
def owner():
    s = requests.Session()
    e, p = _owner_creds()
    r = _req(s, "POST", f"{BASE}/api/auth/login", json={"email": e, "password": p})
    if r.status_code != 200:
        pytest.skip(f"owner login {r.status_code}")
    return s

@pytest.fixture(scope="module")
def student():
    s = requests.Session()
    r = _req(s, "POST", f"{BASE}/api/auth/phone", json={"phone": "9000054055", "pin": "5455"})
    if r.status_code != 200:
        pytest.skip(f"student login {r.status_code} {r.text[:200]}")
    return s

FILES = [("format.pdf", b"%PDF"), ("sample_bank.pdf", b"%PDF"), ("dna_template.xlsx", b"PK")]

@pytest.mark.parametrize("name,magic", FILES)
def test_format_owner_gets_file(owner, name, magic):
    r = _req(owner, "GET", f"{BASE}/api/admin/score200/format/{name}")
    assert r.status_code == 200, r.text[:300]
    assert r.content[:4].startswith(magic)
    assert len(r.content) > 500

@pytest.mark.parametrize("name,magic", FILES)
def test_format_student_refused(student, name, magic):
    r = _req(student, "GET", f"{BASE}/api/admin/score200/format/{name}")
    assert r.status_code in (401, 403)

@pytest.mark.parametrize("name,magic", FILES)
def test_format_anon_refused(name, magic):
    r = _req(requests.Session(), "GET", f"{BASE}/api/admin/score200/format/{name}")
    assert r.status_code in (401, 403)

def test_format_unknown_name(owner):
    r = _req(owner, "GET", f"{BASE}/api/admin/score200/format/evil.exe")
    assert r.status_code in (400, 404, 422)

def test_ai_cost_student_refused(student):
    r = _req(student, "GET", f"{BASE}/api/admin/high-chance/neet-ug/pdfs/book/TEST-any-id/ai-cost")
    assert r.status_code in (401, 403)

def test_ai_cost_anon_refused():
    r = _req(requests.Session(), "GET", f"{BASE}/api/admin/high-chance/neet-ug/pdfs/book/TEST-any-id/ai-cost")
    assert r.status_code in (401, 403)

def test_ai_cost_owner_unknown_book(owner):
    r = _req(owner, "GET", f"{BASE}/api/admin/high-chance/neet-ug/pdfs/book/TEST-any-id/ai-cost")
    assert r.status_code in (200, 404), r.text[:300]
    print(r.status_code, r.text[:300])
