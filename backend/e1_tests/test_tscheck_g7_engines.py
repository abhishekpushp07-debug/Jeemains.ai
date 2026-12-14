import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
import httpx, pytest
B = "http://localhost:8001"


def login(phone, pin):
    c = httpx.Client(base_url=B, timeout=20)
    r = c.post("/api/auth/phone", json={"phone": phone, "pin": pin})
    assert r.status_code == 200, r.text[:200]
    c.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in r.cookies.items())
    tok = (r.json().get("data") or {}).get("access_token") if isinstance(r.json().get("data"), dict) else None
    if tok:
        c.headers["Authorization"] = f"Bearer {tok}"
    return c


@pytest.fixture(scope="module")
def own():
    c = httpx.Client(base_url=B, timeout=30)
    r = c.post("/api/auth/login", json={"email": "preview-owner@neetlive.ai", "password": os.environ['ADMIN_PASSWORD']})
    assert r.status_code == 200
    c.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in r.cookies.items())
    return c


def test_owner_hc_list_and_switches(own):
    r = own.get("/api/high-chance/subjects/Botany/questions")
    assert r.status_code == 200, r.text[:200]
    assert "BOT-00" in r.text or len(str(r.json())) > 50
    s = own.get("/api/admin/high-chance/neet-ug")
    assert s.status_code == 200, s.text[:200]
    assert "JEE" not in s.text and "24 mocks" not in s.text


@pytest.mark.parametrize("phone,pin", [("9000062062", "6262"), ("9000062999", "6299")])
def test_students_see_nothing(phone, pin):
    c = login(phone, pin)
    assert c.get("/api/high-chance/subjects/Botany/questions").status_code == 404
    b = c.get("/api/high-chance/bank")
    assert b.status_code == 200
    subs = b.json()["data"]["subjects"]
    assert all(not v["open"] for v in subs.values()), subs


@pytest.mark.parametrize("name", ["format.pdf", "sample_bank.pdf", "dna_template.xlsx"])
def test_score650_format_downloads(own, name):
    r = own.get(f"/api/admin/score200/format/{name}")
    assert r.status_code == 200 and len(r.content) > 500, (r.status_code, len(r.content))
    assert r.content[:4] in (b"%PDF", b"PK\x03\x04")


def test_ai_solve_410():
    c = login("9000062062", "6262")
    r = c.post("/api/attempts/tscheck-x/solutions/tscheck-q", json={})
    assert r.status_code == 410, (r.status_code, r.text[:200])


def test_earlier_gates(own):
    h = httpx.get(B + "/api/health").json()
    assert "neetlive.ai" in str(h) and "'storage_root_ok': True" in str(h), str(h)[:300]
    assert httpx.get(B + "/api/openapi.json").status_code == 401
    j = own.get("/api/openapi.json").json()
    assert len(j["paths"]) >= 501
