"""Root iteration 89: subscripts - Unicode only when every subscript letter of the card exists in Unicode, else plain letters."""
from features.witcards.engine.texfix import clean_card, fix_fake_subscripts, leaks


def _c(t):
    return clean_card({"core": t})["core"]


def test_components_are_plain_and_consistent():
    assert _c("$A_x$, $A_y$ and $A_z$") == "Ax, Ay and Az"
    assert _c("A_x = A cos θ") == "Aₓ = A cos θ"  # x alone exists in Unicode


def test_root_examples():
    assert _c("$v_{cm}$") == "vcm" and _c("$F_{AB}$") == "FAB"
    assert _c("$x_0$") == "x₀" and _c("$\\mu_s$") == "μₛ"
    assert _c("$\\mu_s N$ with $v_{cm}$") == "μs N with vcm"  # one plain subscript -> the whole card plain


def test_bare_and_word_subscripts():
    assert _c("F_net = m a_cm") == "Fnet = m acm"
    assert _c("(v_final - v_initial)") == "(v(final) - v(initial))"
    for t in ("F_net", "v_{cm}", "$A_y$", "k_eq"):
        assert not leaks(clean_card({"core": t}))


def test_drafter_stand_ins_are_caught_and_repaired():
    card = {"core": "Resolve A along the X-axis and Y-axis: A = Aₑ + Aᵥ, and |A| = √(Aₑ² + Aᵥ²)."}
    assert leaks(card)
    fix_fake_subscripts(card)
    assert "Ax + Ay" in card["core"] and not leaks(card)
    g = {"shortcut": "Δx = v₀ₓt + ½aₓt² and Δy = v₀ᵧt along the x-axis"}
    assert leaks(g) and not leaks(fix_fake_subscripts(g)) and "v₀yt" in g["shortcut"]
    assert not leaks({"core": "escape speed vₑ = 11.2 km/s"})  # a genuine subscript e stays legal
