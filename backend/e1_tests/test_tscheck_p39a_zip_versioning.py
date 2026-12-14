import json, uuid, zipfile
from p39a_helpers import *

def _college(i, suf):
    c = eng(); c["name"] = f"Tscheck Zip College {i} {suf}"; c["short_name"] = f"TZ{i}{suf}"; c["city"] = f"Tscheckzip{i}"; return c

def test_zip_ten_files_one_report_and_versions(tmp_path):
    scratch(); suf = uuid.uuid4().hex[:5]
    z = tmp_path / "tscheck_batch.zip"
    with zipfile.ZipFile(z, "w") as f:
        for i in range(9):
            s = json.dumps(_college(i, suf))
            f.writestr(f"b/{i:02d}.md" if i % 2 else f"b/{i:02d}.json", f"```json\n{s}\n```" if i % 2 else s)
        f.writestr("b/09_broken.json", '{"format": "college.v2", "name": "oops", ')
    r = cli("--no-pictures", z)
    out = r.stdout
    assert "BATCH KUL: 10 files, 9 college" in out, out[-600:]
    assert "09_broken.json" in out and "padh nahi" in out, out[-1500:]
    db = scratch(False)
    assert db.college_imports.count_documents({"batch": "tscheck_batch.zip"}) == 1
    r2 = cli("--no-pictures", z)
    assert "pehle jaisi hi" in r2.stdout and "live ho gayi" not in r2.stdout, r2.stdout[-800:]
    # changed fee for college 0
    c = _college(0, suf); c["stories"]["fees"]["tuition_per_year_inr"] = "₹1,40,000"
    r3 = cli("--no-pictures", write(tmp_path / "chg.json", c))
    cid = r3.stdout.split("[", 1)[1].split("]", 1)[0]
    vs = [(v["version"], v["live"], v["data"]["tuition_per_year_inr"]) for v in db.college_stories.find({"college_id": cid, "story": "fees"}).sort("version", 1)]
    assert vs == [(1, False, 125000), (2, True, 140000)], vs
