import json
from p31_helpers import FIX, scratch_db, cli, doc, live_counts
from test_tscheck_p31_checker import trichy
def test_reimport_keeps_old(tmp_path):
    before = live_counts(); db = scratch_db()
    c = trichy()
    f = tmp_path / "tscheck-p31-v1.md"; f.write_text("```json\n" + json.dumps([c]) + "\n```")
    assert cli(f).returncode == 0
    assert "pehle jaisa hi" in cli(f).stdout  # same file -> unchanged
    v1 = doc("nit-trichy")["sections"]["fees"]
    c["sections"]["fees"]["tuition_per_year_inr"] = "₹1,30,000"
    f2 = tmp_path / "tscheck-p31-v2.md"; f2.write_text("```json\n" + json.dumps([c]) + "\n```")
    assert cli(f2).returncode == 0
    v2 = doc("nit-trichy")["sections"]["fees"]
    assert v2["data"]["tuition_per_year_inr"] == 130000 and v2["version"] > v1["version"]
    fees = list(db.college_sections.find({"college_id": "nit-trichy", "section": "fees"}))
    assert len(fees) == 2 and sum(bool(x.get("live")) for x in fees) == 1
    old = [x for x in fees if not x.get("live")][0]
    assert old["data"]["tuition_per_year_inr"] == 125000
    assert db.college_imports.count_documents({}) == 3
    assert live_counts() == before
