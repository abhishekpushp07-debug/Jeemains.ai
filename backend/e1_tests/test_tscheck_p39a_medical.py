import uuid, httpx
from p39a_helpers import *

def test_medical_v2_scratch(tmp_path):
    scratch()
    c = med(); suf = uuid.uuid4().hex[:6]
    c["name"] = f"Tscheck AIIMS {suf}"; c["short_name"] = f"TAI {suf}"; c["city"] = "Tscheckgarh"
    r = cli("--no-pictures", write(tmp_path / "med.md", c, fence=True))
    assert r.returncode == 0, r.stdout + r.stderr
    cid = r.stdout.split("[", 1)[1].split("]", 1)[0]
    d = doc(cid)
    assert d["stream"] == "medical" and d["type"] == "AIIMS" if "type" in d else d["stream"] == "medical"
    st = {s["key"]: s for s in d["stories"]}
    assert st["admission"]["data"]["rows"][0]["counselling"] == "MCC" and st["admission"]["data"]["rows"][0]["quota"] == "AIQ 15%"
    f = st["fees"]["data"]
    assert f["by_quota"]["govt"] == 1628 and f["bond"] == "No bond" and f["stipend_per_month_inr"] == 26300
    assert st["clinical"]["status"] == "published" and st["clinical"]["data"]["beds"] == 2478
    assert cid in {x["id"] for x in index("medical")}
    assert cid not in {x["id"] for x in index("engineering")}

def test_stream_param_validation_live():
    assert httpx.get(f"{API}/colleges/index?stream=foo").status_code == 422
    assert httpx.get(f"{API}/colleges/index?stream=medical").status_code == 200
