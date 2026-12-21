import httpx, pytest

B = "http://localhost:8001/api"
CEIL = {"jee-phy-11-laws-of-motion": 70, "jee-chem-11-chemical-bonding-and-molecular-structure": 90}


@pytest.mark.parametrize("ch", list(CEIL))
def test_why_never_empty_and_ceiling(ch):
    r = httpx.get(f"{B}/match/v1/pilot/sets", params={"chapter": ch}, timeout=30)
    assert r.status_code == 200
    d = r.json()
    assert d["content_ceiling"] == CEIL[ch]
    empty = [s["set_id"] for s in d["sets"] if not (s["anchor"].get("why") or "").strip()]
    assert empty == [], empty
