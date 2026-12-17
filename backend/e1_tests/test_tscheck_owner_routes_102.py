import re
import httpx

B = "http://localhost:8001/api"
DRAFT = "f86bf3cf-18c5-4d9a-8167-c2afbe8b9d82"
ROUTES = [
    ("GET", f"/admin/content-check/sets/{DRAFT}", None),
    ("GET", "/admin/content-check/papers", None),
    ("POST", "/admin/content-check/bulk-preview", {"items": [DRAFT]}),
    ("POST", "/admin/content-check/bulk-publish", {"items": [DRAFT]}),
    ("GET", "/admin/content-check/chapters", None),
    ("GET", "/admin/next-steps", None),
    ("GET", "/admin/search?q=Mock", None),
    ("GET", "/admin/handbook", None),
]


def _call(c, m, p, body):
    return c.request(m, B + p, json=body) if body is not None else c.request(m, B + p)


def test_signed_out_401_student_403():
    with httpx.Client(timeout=30) as anon:
        for m, p, b in ROUTES:
            assert _call(anon, m, p, b).status_code == 401, p
    with httpx.Client(timeout=30) as st:
        r = st.post(B + "/auth/phone", json={"phone": "6000000933", "pin": "4821"})
        assert r.status_code == 200
        st.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in r.cookies.items())
        for m, p, b in ROUTES:
            assert _call(st, m, p, b).status_code == 403, p


def test_owner_reads_and_search_masks_phone():
    with httpx.Client(timeout=60) as o:
        r = o.post(B + "/auth/login", json={"email": "preview-owner@neetlive.ai", "password": "Nl-Z39OpybLpMPfGHFyyN33jAm2"})
        assert r.status_code == 200
        o.headers["Cookie"] = "; ".join(f"{k}={v}" for k, v in r.cookies.items())
        chk = o.get(B + f"/admin/content-check/sets/{DRAFT}")
        assert chk.status_code == 200
        assert o.get(B + "/admin/handbook").status_code == 200
        assert o.get(B + "/admin/next-steps").status_code == 200
        s = o.get(B + "/admin/search", params={"q": "Mock"})
        assert s.status_code == 200 and "Mock" in s.text
        s2 = o.get(B + "/admin/search", params={"q": "0933"})
        assert s2.status_code == 200 and "0933" in s2.text
        assert "•••••• 0933" in s2.json()["data"]["students"][0]["phone"]
        assert "6000000933" not in s2.text
