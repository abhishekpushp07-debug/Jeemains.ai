import httpx
def test_rerun_would_add_zero(db, src):
    # dry-run: copy upserts by id; any source id absent from our store would be an insert
    missing={c["id"] for f,c in src}-set(db.content_cards.distinct("id"))
    assert not missing
    r=httpx.get("http://localhost:8001/api/content/report"); assert r.status_code==200
    j=r.json(); assert j["copy"]["ours"]==23761 and j["copy"]["complete"] is True
