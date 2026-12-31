"""P129 API: provenance, OFF states, privacy, never-500, size."""
import re, json, subprocess, httpx, pytest
B = "http://localhost:8001/api/rank/neet/state"
REG = json.load(open("/app/memory/product/phase125/register.json"))
ITEMS = [v for v in REG.values() if isinstance(v, list)][0]
SHA = {x["url"]: x.get("sha256") for x in ITEMS}
DOM = {"MP": "https://dme.mponline.gov.in/", "PB": "https://bfuhs.ac.in/"}

@pytest.mark.parametrize("st,q", [(st, q) for st, rs in [("MP", ["R1", "R2", "MOPUP"]), ("PB", ["R1", "R2", "R3", "STRAY"])]
                                  for q in [None] + rs])
def test_on_states_source_privacy(st, q):
    p = {"state": st}; p.update({"round": q} if q else {})
    for c in ["MBBS", "BDS"]:
        r = httpx.get(B, params={**p, "course": c}, timeout=30); assert r.status_code == 200
        j = r.json(); assert j["status"] == "ok" and j["rows"]
        rk = {x["key"]: x for x in j["rounds"]}
        for row in j["rows"]:
            src = rk[row[4]]["source"]; assert src.startswith(DOM[st]) and SHA.get(src), src
            if q: assert row[4] == q
        t = r.text
        assert not re.search(r"\b\d{10}\b", t), "roll number leaked"
        assert not re.search(r"\b(JAPJIT|KHUSHNEEN|RALHAN|SEERAT|SIMARMEET|VAMIKA)\b", t), "candidate name leaked"
        assert "rollno" not in t.lower() and "mno" not in t.lower()

# iteration_151: superseded by P130b/P130c (root-approved). A state with no official file now serves an "andaza" estimate,
# clearly marked (source_kind andaza, chip "Andaza · official nahi"), never official rows; RJ is official since P130b.
def _off_ok(j):
    return j["link"].startswith("https://") and "rows" not in j and (j["status"] == "not_published" or (j["status"] == "andaza" and j["source_kind"] == "andaza" and "official nahi" in j["chip"]))


@pytest.mark.parametrize("st", ["UP"])
@pytest.mark.parametrize("q", [None, "R1"])
def test_off_states_not_published(st, q):
    j = httpx.get(B, params={"state": st, **({"round": q} if q else {})}).json()
    assert _off_ok(j), j.get("status")

def test_register_rejects_rajugneet():
    md = open("/app/memory/product/phase125/register.md").read()
    rows = [l for l in md.splitlines() if "rajugneet2025.in" in l]
    assert rows and all("rejected" in l for l in rows if l.startswith("| RJ"))

@pytest.mark.parametrize("q", [{"state": "ZZ"}, {"state": "MP", "round": "R9"}, {"state": "PB", "course": "XX"}, {"state": "mp"}, {}])
def test_unknown_never_500(q): assert httpx.get(B, params=q).status_code < 500

@pytest.mark.parametrize("q", ["state=MP", "state=MP&course=BDS", "state=MP&round=R1", "state=PB", "state=PB&round=R1", "state=PB&course=BDS"])
def test_size_gz(q):
    o = subprocess.run(["curl", "-s", "--compressed", "-o", "/dev/null", "-w", "%{size_download}", f"{B}?{q}"], capture_output=True, text=True).stdout
    assert int(o) <= 60 * 1024, o
