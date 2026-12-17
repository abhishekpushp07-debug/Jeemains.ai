"""Phase 62: measurement templates - the readings and rules are computed, and checked here."""
from features.witcards.engine import kit


def _g(spec):
    g = kit.layout(spec)
    kit.render(spec)
    assert not kit.collisions(g)
    return getattr(g, "meta", {})


def test_vernier_and_screw_gauge_readings():
    m = _g({"family": "vernier", "reading_mm": 23.4})
    assert m["msr"] == 23 and m["coincident"] == 4 and abs(m["reading"] - 23.4) < 1e-9 and m["lc"] == 0.1
    m = _g({"family": "screw_gauge", "reading_mm": 3.27, "pitch": 0.5, "divisions": 50})
    assert m["sleeve"] == 3.0 and m["division"] == 27 and abs(m["lc"] - 0.01) < 1e-12


def test_rounding_rule_and_error_mean():
    assert _g({"family": "rounding", "value": "2.746", "keep": 2})["rounded"] == 2.75
    assert _g({"family": "rounding", "value": "2.745", "keep": 2})["rounded"] == 2.74  # 5 dropped, preceding even: unchanged
    assert _g({"family": "rounding", "value": "2.735", "keep": 2})["rounded"] == 2.74  # preceding odd: raised
    m = _g({"family": "error_bars", "values": [2.63, 2.56, 2.42, 2.71, 2.80]})
    assert abs(m["mean"] - 2.624) < 1e-9 and abs(m["dmean"] - 0.1072) < 1e-9


def test_meniscus_dims_parallax():
    w, hg = _g({"family": "meniscus"}), _g({"family": "meniscus", "liquid": "mercury"})
    assert w["read_y"] > hg["read_y"]  # water: read lower (bottom), mercury: read higher (top)
    assert _g({"family": "dims"})["balanced"]
    assert not _g({"family": "dims", "terms": [{"name": "v", "L": 1, "T": -1}, {"name": "a t²", "L": 1}]})["balanced"]
    _g({"family": "parallax"})


def test_sigfig_rules_and_order_of_magnitude():
    for v, n in (("0.002308", 4), ("12300", 3), ("3.500", 4), ("0.06900", 4), ("4.700 × 10^3", 4), ("2.03", 3), ("100.", 3)):
        assert _g({"family": "sigfig", "value": v})["count"] == n, v
    assert _g({"family": "magnitude", "a": 4.7, "b": 3})["order"] == 3
    assert _g({"family": "magnitude", "a": 5.2, "b": 3})["order"] == 4
