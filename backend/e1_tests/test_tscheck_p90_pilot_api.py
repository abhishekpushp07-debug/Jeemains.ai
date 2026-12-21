import httpx, pytest

B = "http://localhost:8001/api"
CH = {
    "jee-phy-11-laws-of-motion": (26, 3),
    "jee-chem-11-chemical-bonding-and-molecular-structure": (37, 10),
}


def _get(ch):
    r = httpx.get(f"{B}/match/v1/pilot/sets", params={"chapter": ch}, timeout=30)
    assert r.status_code == 200, r.text[:200]
    return r.json()["sets"]


@pytest.mark.parametrize("ch", list(CH))
def test_sets_shape_counts_and_sources(ch):
    sets = _get(ch)
    cards = [s for s in sets if s["kind"] != "question"]
    qa = [s for s in sets if s["kind"] == "question"]
    assert (len(cards), len(qa)) == CH[ch]
    live = {c.get("id") or c.get("card_id") for c in httpx.get(f"{B}/witcards/chapter/{ch}", timeout=30).json()["cards"]}
    ids = set()
    for s in cards:
        assert s["anchor"]["text"] and isinstance(s["level"], int)
        assert 2 <= len(s["fact_pool"]) <= 5, s["set_id"]
        assert all(isinstance(f["level"], int) and f["text"] for f in s["fact_pool"])
        assert s["source_card_ids"] and s["source_quotes"]
        assert s["anchor"].get("why") or s.get("learned_line"), s["set_id"]
        assert s.get("learned_line"), s["set_id"]
        ids.update(s["source_card_ids"])
    rm = httpx.post(f"{B}/witcards/resolve", json={"ids": sorted(ids)}, timeout=30).json()["map"]
    resolved = {rm.get(i, i) for i in ids}
    missing = resolved - live
    assert not missing, f"source ids not live: {sorted(missing)[:5]}"


@pytest.mark.parametrize("m", ["PUT", "DELETE", "POST", "PATCH"])
def test_read_only(m):
    r = httpx.request(m, f"{B}/match/v1/pilot/sets", params={"chapter": "jee-phy-11-laws-of-motion"}, timeout=30)
    assert r.status_code == 405


def test_pilot3_high_levels():
    chem = [s for s in _get("jee-chem-11-chemical-bonding-and-molecular-structure") if s["kind"] != "question"]
    assert sum(1 for s in chem if 60 <= s["level"] <= 90) >= 8
    phy = _get("jee-phy-11-laws-of-motion")
    assert any(s["anchor"]["text"] == "Pseudo Force" and s["level"] == 85 for s in phy)
