import re
import httpx

API = "http://localhost:8001/api"


def test_app_files_owner_only():
    with httpx.Client(timeout=30) as c:
        assert c.get(f"{API}/admin/app-files").status_code == 401
    with httpx.Client(timeout=30) as s:
        r = s.post(f"{API}/auth/phone", json={"phone": "9000107001", "pin": "1071"})
        assert r.status_code == 200, r.text[:200]
        s.headers["Cookie"] = "access_token=" + r.cookies["access_token"]
        assert s.get(f"{API}/admin/app-files").status_code == 403
    with httpx.Client(timeout=30) as o:
        r = o.post(f"{API}/auth/login", json={"email": "preview-owner@neetlive.ai", "password": "Nl-Z39OpybLpMPfGHFyyN33jAm2"})
        assert r.status_code == 200
        o.headers["Cookie"] = "access_token=" + r.cookies["access_token"]
        d = o.get(f"{API}/admin/app-files").json()
        d = d.get("data", d)
        assert len(d["files"]) == 4 and d["open_questions"] == 6
        t = o.get(f"{API}/admin/app-files/APP_TEAM_HANDOVER.md")
        assert t.status_code == 200
        txt = t.text
        assert txt.count("answered ✓") == 5
        assert not re.search(r"witcards", txt, re.I)
        assert not re.search(r"(nlk|sk)_[A-Za-z0-9]{16,}", txt)
