"""Phase 87 G10: NEET PYQ public pages (TEST scope only) + NEET Guides. Restores TEST scope Off and any hold/key it changed."""
import os  # noqa: E402
from dotenv import load_dotenv as _load_env  # noqa: E402
_load_env(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.env'))   # the preview owner's password comes from backend/.env, never written here
import json, re, time, uuid
import httpx, pytest
from launch_state import launched  # Phase 111

B = "http://localhost:8001"
SET = "TEST-p87-neet-pyq-2024"
FX = "/app/memory/neetlive/fixtures/"


def D(r):
    j = r.json()
    return j.get("data", j) if isinstance(j, dict) else j


@pytest.fixture(scope="module")
def own():
    c = httpx.Client(base_url=B, timeout=30)
    r = c.post("/api/auth/login", json={"email": "preview-owner@neetlive.ai", "password": os.environ['ADMIN_PASSWORD']})
    assert r.status_code == 200
    c.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in r.cookies.items())
    yield c
    c.put("/api/admin/seo/test-scope", json={"pyq": False, "google_pages": False})


def scope(c, pyq, g):
    r = c.put("/api/admin/seo/test-scope", json={"pyq": pyq, "google_pages": g})
    assert r.status_code == 200, r.text[:200]


def test_off_state_and_owner_card(own):
    scope(own, False, False)
    d = D(own.get("/api/admin/seo/neet"))
    assert d["switches"] == ({"google_pages": True, "pyq": True} if launched() else {"google_pages": False, "pyq": False})
    p = next(x for x in d["papers"] if x["set_id"] == SET)
    assert p["ready"] == 8 and p["total"] == 12
    held = {int(h["n"]): h["reason"] for h in d["held"] if h["set_id"] == SET}
    assert held == {2: "key", 5: "dropped", 8: "held", 11: "options"}
    assert len(d["sample"]) == 10 and d["scan"]["hits"] == []
    r = httpx.get(B + "/api/pages/neet-ug/pyq/2024/q1")
    assert r.status_code == 404 and "noindex" in r.text


def test_pages_on_test_scope(own):
    scope(own, True, False)
    try:
        r = httpx.get(B + "/api/pages/neet-ug/pyq/2024/q1")
        assert r.status_code == 200, r.text[:200]
        h = r.text
        assert "Answer: (B)" in h, h[:1500]
        assert 'href="https://neetlive.ai/neet-ug/pyq/2024/q1"' in h
        assert re.search(r'name="robots" content="noindex', h)
        assert '"Quiz"' in h or '"Question"' in h
        cc = r.headers.get("cache-control", "")
        m = re.search(r"max-age=(\d+)", cc)
        assert "public" in cc and m and int(m.group(1)) >= 300, cc
        y = httpx.get(B + "/api/pages/neet-ug/pyq/2024").text
        for n in (1, 3, 4, 6, 7, 9, 10, 12):
            assert f"/neet-ug/pyq/2024/q{n}\"" in y, n
        for n in (2, 5, 8, 11):
            assert f"/neet-ug/pyq/2024/q{n}\"" not in y
            assert httpx.get(B + f"/api/pages/neet-ug/pyq/2024/q{n}").status_code == 404
        all_txt = y
        for n in (1, 3, 4, 6, 7, 9, 10, 12):
            t = httpx.get(B + f"/api/pages/neet-ug/pyq/2024/q{n}").text
            assert t, n
            all_txt += t
        q4 = httpx.get(B + "/api/pages/neet-ug/pyq/2024/q4").text
        assert re.search(r"[\u0900-\u097F]", q4)
        plain = re.sub(r"<[^>]+>", " ", all_txt)
        assert not re.search(r"\b(JEE|IIT|JoSAA|BITSAT)\b", plain)
        assert not re.search(r"\bshift\s*[12]\b|morning shift", plain, re.I)
        assert not re.search(r"\+91|\b[6-9]\d{9}\b", plain)
        assert "Answer: (A" in httpx.get(B + "/api/pages/neet-ug/pyq/2024/q9").text
    finally:
        scope(own, False, False)


def test_q3_owner_solution(own):
    scope(own, True, False)
    try:
        t = httpx.get(B + "/api/pages/neet-ug/pyq/2024/q3").text
        mine = D(own.get("/api/admin/one-solution"))["on"]
        # REQ-448: owner's solution only where "Sirf mera hal" allows it (preview switch Off -> no solution)
        assert "Answer: (C)" in t and (("TEST own solution" in t) == mine)
    finally:
        scope(own, False, False)


def test_hold_release_ready(own):
    scope(own, True, False)
    try:
        r = own.put("/api/admin/seo/neet/hold", json={"set_id": SET, "number": 6, "held": True})
        assert r.status_code == 200, r.text[:200]
        assert httpx.get(B + "/api/pages/neet-ug/pyq/2024/q6").status_code == 404
        p = next(x for x in D(own.get("/api/admin/seo/neet"))["papers"] if x["set_id"] == SET)
        assert p["ready"] == 7
    finally:
        own.put("/api/admin/seo/neet/hold", json={"set_id": SET, "number": 6, "held": False})
    try:
        assert httpx.get(B + "/api/pages/neet-ug/pyq/2024/q6").status_code == 200
        p = next(x for x in D(own.get("/api/admin/seo/neet"))["papers"] if x["set_id"] == SET)
        assert p["ready"] == 8
    finally:
        scope(own, False, False)


def test_key_correction_shows_immediately(own):
    scope(own, True, False)
    kp = D(own.get(f"/api/admin/key-corrections/{SET}"))
    q1 = next(q for q in kp["questions"] if str(q["number"]) == "1")
    try:
        r = own.post(f"/api/admin/key-corrections/{SET}", json={"changes": [{"question_id": q1["id"], "disposition": "standard", "answer": "D"}], "note": "tscheck-p87"})
        assert r.status_code == 200, r.text[:300]
        assert "Answer: (D)" in httpx.get(B + "/api/pages/neet-ug/pyq/2024/q1").text
    finally:
        r = own.post(f"/api/admin/key-corrections/{SET}", json={"changes": [{"question_id": q1["id"], "disposition": "standard", "answer": "B"}], "note": "tscheck-p87 restore"})
        assert r.status_code in (200, 422), r.text[:200]
        assert "Answer: (B)" in httpx.get(B + "/api/pages/neet-ug/pyq/2024/q1").text
        scope(own, False, False)


def test_google_switch_sitemap(own):
    scope(own, True, True)
    try:
        sm = httpx.get(B + "/api/pages/neet-ug/pyq/sitemap.xml").text
        assert "/neet-ug/pyq/2024/q1<" in sm
        h = httpx.get(B + "/api/pages/neet-ug/pyq/2024/q1").text
        assert 'content="noindex' not in h
    finally:
        scope(own, False, False)
    sm = httpx.get(B + "/api/pages/neet-ug/pyq/sitemap.xml").text
    assert "/neet-ug/pyq/2024" not in sm
    scope(own, True, False)
    try:
        assert 'content="noindex' in httpx.get(B + "/api/pages/neet-ug/pyq/2024/q1").text
    finally:
        scope(own, False, False)


def test_guides_upload_and_publish(own):
    md = open(FX + "p87_upload.md", encoding="utf-8").read()
    r = own.post("/api/admin/guides/docx", files={"file": ("p87_upload.docx", open(FX + "p87_upload.docx", "rb").read(),
                 "application/vnd.openxmlformats-officedocument.wordprocessingml.document")})
    assert r.status_code == 200, r.text[:200]
    dx = D(r)
    assert dx["pictures"] == 2 and "data:image" not in dx["text"] and "/media/guides/" in dx["text"]
    assert "|" in dx["text"] and re.search(r"[\u0900-\u097F]", dx["text"])
    bad = own.post("/api/admin/guides/docx", files={"file": ("p87_broken.pdf", open(FX + "p87_broken.pdf", "rb").read(), "application/pdf")})
    assert bad.status_code in (400, 415, 422), bad.text[:200]
    a = D(own.post("/api/admin/guides", json={"text": md, "publish": False}))
    b = D(own.post("/api/admin/guides", json={"text": dx["text"], "publish": True}))
    assert b["status"] == "published"
    pub = httpx.get(B + "/api/pages/guides").text
    assert f"/guides/{b['slug']}" in pub
    if a["status"] == "draft":
        assert f"/guides/{a['slug']}\"" not in pub
    pic = re.search(r"/api/media/guides/[0-9a-f]{64}\.\w+", httpx.get(B + f"/api/pages/guides/{b['slug']}").text)
    assert pic and httpx.get(B + pic.group(0)).status_code == 200


def test_public_guides_html():
    idx = httpx.get(B + "/api/pages/guides").text
    assert "NEET Guides" in idx and "test-p87-draft-note" not in idx and "JEE" not in re.sub(r"<[^>]+>", " ", idx)
    g = httpx.get(B + "/api/pages/guides/test-p87-docx-hindi")
    assert g.status_code == 200 and '"Article"' in g.text and 'href="https://neetlive.ai/guides/test-p87-docx-hindi"' in g.text
    assert "<table" in g.text and re.search(r"[\u0900-\u097F]", g.text)
    assert httpx.get(B + "/api/pages/guides/test-p87-draft-note").status_code == 404


def test_indexnow_preview_never_sends(own):
    r = own.post("/api/admin/seo/indexnow")
    assert r.status_code == 200
    d = D(r)
    assert d.get("refused") == "preview never sends" and d.get("sent") is False
