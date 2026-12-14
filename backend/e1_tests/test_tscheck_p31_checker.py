import json, copy
from pathlib import Path
from p31_helpers import FIX, scratch_db, cli, doc, live_counts
from features.colleges.check import parse_text
def trichy():
    objs, _ = parse_text((FIX / "good_chatgpt_three.md").read_text())
    return copy.deepcopy([o for o in objs if o.get("short_name") == "NIT Trichy"][0])
def test_bad_sections_blocked_good_publish(tmp_path):
    before = live_counts(); scratch_db()
    c = trichy(); s = c["sections"]
    s["fees"].pop("year")                                  # number without year
    s["about"]["summary"] = "As an AI language model, I cannot browse. Lorem ipsum."  # AI/placeholder
    s["placements"]["percent_placed"] = "140%"             # out of range
    s["about"]["sources"] = ["ftp://nirf.example.com/x"]  # bad link
    f = tmp_path / "tscheck-p31-bad.md"
    f.write_text("Here you go!\n```json\n" + json.dumps([c]) + "\n```\n")
    p = cli(f)
    out = p.stdout
    assert "coming soon rahega" in out, out[-1500:]
    d = doc("nit-trichy")["sections"]
    for k in ("fees", "about", "placements"):
        assert d[k]["status"] == "coming soon", (k, d[k])
    assert d["rankings"]["status"] == "published", "good section in same file should still publish"
    assert d["rankings"]["data"]["NIRF"]["rank"] == 9
    for k in ("fees", "about", "placements"):
        line = [l for l in out.splitlines() if l.strip().startswith(f"… {k}:")]
        assert line and len(line[0]) > 25, (k, out[-1500:])
    assert live_counts() == before
def test_seeded_bad_fixtures_never_publish():
    scratch_db()
    files = [f for f in sorted((FIX / "bad").glob("*.md")) if "ambiguous" not in f.name]  # 09 needs twin rows seeded; covered by builder test
    assert len(files) >= 40
    p = cli("--check", *files)
    assert p.stdout.count("File:") == len(files)
    import re
    for block in p.stdout.split("File:")[1:]:
        assert ("✗" in block) or ("coming soon rahega" in block), block[:400]
