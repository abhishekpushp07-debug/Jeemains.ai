import uuid
from p39a_helpers import *

ORDER = ["campus","campus_life","hostel_life","about","rankings","courses","admission","fees","placements","opportunities","updates","contact"]

def test_engineering_v2_full_twelve_stories(tmp_path):
    scratch()
    c = eng(); suf = uuid.uuid4().hex[:6]
    c["name"] = f"Tscheck Institute of Technology {suf}"; c["short_name"] = f"TSC {suf}"; c["city"] = "Tscheckpur"
    f = write(tmp_path / "eng.json", c)
    r = cli("--no-pictures", f)
    assert r.returncode == 0, r.stdout + r.stderr
    assert "naya college banaya" in r.stdout
    cid = r.stdout.split("[", 1)[1].split("]", 1)[0]
    d = doc(cid)
    assert d["format"] == "college.v2" and d["stream"] == "engineering"
    assert [s["key"] for s in d["stories"]] == ORDER
    assert all(s["status"] == "published" for s in d["stories"]), [(s["key"], s["status"]) for s in d["stories"]]
