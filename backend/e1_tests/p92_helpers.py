import gzip, json, httpx
API = "http://localhost:8001/api/match/v1"


def catalog():
    return httpx.get(f"{API}/catalog", timeout=30).json()


def phy_chapters():
    d = catalog()
    for e in d["exams"]:
        if e["exam"] == "JEE":
            for s in e["subjects"]:
                if s["subject"] == "Physics":
                    return s["chapters"]
    return []


def pack(ch):
    r = httpx.get(f"{API}/packs/{ch}", timeout=30)
    assert r.status_code == 200, (ch, r.status_code)
    return json.loads(gzip.decompress(r.content))
