import uuid, httpx
from p39a_helpers import *

def test_no_public_import_route():
    paths = httpx.get(f"{API}/openapi.json").json()["paths"]
    assert not [p for p in paths if "import" in p.lower()]

def test_ambiguous_engineering_skipped_and_unknown_medical_created(tmp_path):
    scratch()
    e = eng(); e["name"] = "Indian Institute of Technology (BHU) Varanasi"; e["short_name"] = "IIHT Varanasi"; e["city"] = "Varanasi"; e["state"] = "Uttar Pradesh"
    r = cli("--check", write(tmp_path / "amb.json", e))
    print(r.stdout)
    assert "import NAHI hua" in r.stdout and "2 colleges se milta" in r.stdout, r.stdout
    m = med(); suf = uuid.uuid4().hex[:6]; m["name"] = f"Tscheck Unknown Medical College {suf}"; m["city"] = "Tscheckabad"; m["type"] = "Govt Medical"
    r = cli("--no-pictures", write(tmp_path / "m.json", m))
    assert "naya college banaya" in r.stdout, r.stdout
    cid = r.stdout.split("[", 1)[1].split("]", 1)[0]
    assert doc(cid)["stream"] == "medical"
    row = scratch(False).colleges.find_one({"id": cid}) or scratch(False).colleges.find_one({"_id": cid})
    assert row and row.get("stream") == "medical", row
