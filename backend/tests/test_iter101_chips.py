"""Root (iteration 101): a card-face chip is typed (number + unit, formula, symbol, short noun phrase) or there is none."""
from features.witcards.engine import chips101 as C

BAD = ["Other ranges like", "As x increases towards positive infinity", "Covalent but highly polar due", "Stable", "Simplify the fraction",
       "Measure of the overlap E ∩", "Globally standardized as [0", "Defined in the open", "SD", "AIDS", "S_{DNA} > S_{RNA}", "Up to 8 blastomeres"]
GOOD = {"37 °C": "number", "0.0003 mol": "number", "1.660539 × 10⁻²⁷ kg": "number", "F = m dv/dt + v dm/dt": "formula", "pV = nRT": "formula",
        "k(AB) = (kA)B": "formula", "sin⁻¹ x": "symbol", "[−π/2, π/2]": "symbol", "P(E ∩ F)": "symbol", "MnO₄⁻": "symbol", "CH₃COOH": "symbol",
        "Sickle cell anaemia": "noun", "Two moles of electrons": "noun", "Open interval": "noun"}


def test_bad_chips_are_not_chips():
    for c in BAD:
        assert C.kind(c) is None, c


def test_typed_chips():
    for c, k in GOOD.items():
        assert C.kind(c) == k, (c, C.kind(c))


def test_face_without_chip_shows_whole_gist():
    from features.witcards.engine import kit
    gist = "Some plants are partially heterotrophic, functioning as insectivores like Venus flytrap or total parasites like Cuscuta."
    sp = {"family": "cardface", "term": "Heterotrophic Variations in Kingdom Plantae", "chip": "", "gist": gist, "subject": "bio"}
    svg = kit.layout(sp).svg() if hasattr(kit.layout(sp), "svg") else str(kit.layout(sp))
    assert not kit.validate(sp) and not kit.collisions(kit.layout(sp))
    for w in gist.split():
        assert w.strip(".,") in svg, w
