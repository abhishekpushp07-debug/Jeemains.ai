from p31_helpers import FIX, scratch_db, cli, doc, live_counts
def test_import_good_chatgpt_file():
    before = live_counts()
    scratch_db()
    p = cli(FIX / "good_chatgpt_three.md")
    assert p.returncode == 0, p.stdout[-800:] + p.stderr[-800:]
    assert "live ho gaya" in p.stdout and "hamari list ke college se mila" in p.stdout and "naya college banaya" in p.stdout
    s = doc("nit-trichy")["sections"]
    assert s["fees"]["status"] == "published" and s["fees"]["data"]["tuition_per_year_inr"] == 125000
    assert s["fees"]["data"]["one_time_admission_inr"] == "Not available"
    assert s["placements"]["data"]["median_lpa"] == 14.5
    assert s["cutoffs"]["from"] == "rank_data"
    vit = doc("vit-vellore"); assert vit and vit["sections"]["about"]["status"] == "published"
    assert live_counts() == before  # preview DB untouched
