import httpx, pytest

B = "http://localhost:8001/api/witcards"
CH = "jee-phy-11-laws-of-motion"
OK_LIC = ("PD", "CC0", "CC BY", "CC BY-SA", "Public domain")
BAD_HOSTS = ("pinterest", "reddit", "quora", "ncert.nic.in")


@pytest.fixture(scope="module")
def cards():
    r = httpx.get(f"{B}/chapter/{CH}", timeout=30)
    assert r.status_code == 200
    return r.json()["cards"]


def test_deck_all_figures_ncert(cards):
    # p60's 120-card/38-key deck superseded by phase 61 (118 v3, unique keys) - see test_tscheck_p61_gold
    assert len(cards) >= 104  # phase 62 dedup / repass + iteration-99/100 main-fact dedups retired some (was >= 110)
    assert all(c.get("figure", {}).get("url", "").startswith("/api/witcards/fig/") for c in cards)
    assert all(c.get("ncert") for c in cards)


def test_free_licences_hosts(cards):
    for f in {c["figure"]["key"]: c["figure"] for c in cards}.values():
        if f["kind"] != "free":
            continue
        assert f["source_url"].startswith(("https://commons.wikimedia.org/wiki/File:", "https://openstax.org/", "https://github.com/openstax/")), f
        assert f.get("credit") and f["licence"].startswith(OK_LIC) and "NC" not in f["licence"] and "ND" not in f["licence"], f
        assert not any(h in f["source_url"].lower() for h in BAD_HOSTS)


def test_webp_size_cache(cards):
    for k in {c["figure"]["key"] for c in cards}:
        r = httpx.get(f"{B}/fig/{k}", timeout=30)
        assert r.status_code == 200 and r.content[8:12] == b"WEBP", k
        assert len(r.content) <= 80 * 1024
        assert "max-age=31536000" in r.headers.get("cache-control", ""), r.headers


@pytest.mark.parametrize("ch", ["jee-chem-11-some-basic-concepts-of-chemistry", "jee-math-12-integrals", "neet-bio-11-cell-the-unit-of-life"])
def test_other_chapters_10(ch):
    r = httpx.get(f"{B}/chapter/{ch}", timeout=30)
    assert r.status_code == 200 and len(r.json()["cards"]) >= 60  # phase 62: every live chapter meets the 60-card floor
