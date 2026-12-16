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


def test_deck_120_all_figures_ncert(cards):
    assert len(cards) == 120
    assert all(c.get("figure", {}).get("url", "").startswith("/api/witcards/fig/") for c in cards)
    assert all(c.get("ncert") for c in cards)
    for i in range(1, 11):
        pass
    figs = {c["figure"]["key"]: c["figure"] for c in cards}
    free = [f for f in figs.values() if f["kind"] == "free"]
    assert len(figs) == 38 and len(free) == 5
    assert sum(1 for c in cards if c["figure"]["kind"] == "free") == 23
    byid = {c["id"]: c for c in cards}
    OLD = ("Rectangular_object_with_horizontal_force","Freebodydiagram.jpg","Torque_at_angle","Rownia","Friction_relative_to_normal_force","Free_body_diagram.png","Inclined_plane_with_forces","Free_body_diagram.svg","Friction_diagram","Free_body_diagram_mod","Atwood_23")
    for f in figs.values():
        assert not any(o in (f.get("source_url") or "") for o in OLD), f


def test_free_licences_hosts(cards):
    for f in {c["figure"]["key"]: c["figure"] for c in cards}.values():
        if f["kind"] != "free":
            continue
        assert f["source_url"].startswith("https://commons.wikimedia.org/wiki/File:"), f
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
    assert r.status_code == 200 and len(r.json()["cards"]) == 10
