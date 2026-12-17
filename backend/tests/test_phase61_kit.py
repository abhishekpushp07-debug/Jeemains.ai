"""Phase 61 Figure Kit rules (root's round-1 review): string tension, piecewise curves, no label collisions, glyph fonts,
dashed components, third-law pairs. Pure code, $0."""
import math

from features.witcards.engine import kit

TABLE = {"family": "mechanics", "surface": {"type": "table"}, "pulleys": [{"id": "P"}],
         "bodies": [{"id": "A", "label": "m₁", "t": 0.3}, {"id": "B", "label": "m₂", "on": "hang", "pulley": "P", "length": 0.35}],
         "strings": [{"from": "A", "over": "P"}],
         "forces": [{"on": "A", "dir": "string", "label": "T"}, {"on": "B", "dir": "string", "label": "T"}, {"on": "B", "dir": "down", "label": "m₂g"}]}


def _overlap(a, b):
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def test_string_tension_follows_the_string_to_the_pulley():
    g = kit.layout(TABLE)
    arrows = [p for p in g.parts if "marker-end" in p]
    # table block: the tension arrow points toward the pulley (right, slightly up), the hanging block's points straight up
    import re
    nums = [list(map(float, re.findall(r'[xy][12]="([-\d.]+)"', a))) for a in arrows]
    (x1, y1, x2, y2), (hx1, hy1, hx2, hy2) = nums[0], nums[1]
    assert x2 - x1 > 30 and abs(y2 - y1) < 0.5 * (x2 - x1)
    assert hy2 < hy1 and abs(hx2 - hx1) < 2


def test_piecewise_and_domain_limited_curves():
    spec = {"family": "graph", "x": {"min": 0, "max": 10}, "y": {"min": 0, "max": 8},
            "curves": [{"fn": "x*(x<7) + 5*(x>=7)"}, {"fn": "min(x, 4)", "from": 2, "to": 6}]}
    assert kit.validate(spec) == []
    assert kit.render(spec)[0][:4] == b"RIFF"
    assert kit.validate({"family": "graph", "curves": [{"fn": "__import__('os')"}]})


def test_labels_and_notes_never_overlap():
    for spec in (
        {"family": "collision", "before": [{"label": "m₁", "v": "u₁", "dir": "left"}, {"label": "m₂"}],
         "after": [{"label": "m₁", "v": "v₁", "dir": "left"}, {"label": "m₂", "v": "v₂"}]},
        {"family": "circle", "plane": "vertical", "bodies": [{"id": "P", "at_deg": 90}],
         "forces": [{"on": "P", "dir": "centre", "label": "T"}, {"on": "P", "dir": "down", "label": "mg"}]},
        dict(TABLE, notes=[{"x": 0.3, "y": 0.5, "text": "T is the same along the string"}]),
    ):
        g = kit.layout(spec)
        r = g.rects
        assert not [(a, b) for i, a in enumerate(r) for b in r[i + 1:] if _overlap(a, b)], spec["family"]


def test_subscripts_and_greek_use_a_font_that_has_them():
    g = kit.layout({"family": "mechanics", "bodies": [{"id": "A", "on": "free"}], "notes": [{"text": "T₁ + T₂ + mg = 0"}],
                    "forces": [{"on": "A", "dir": "up", "label": "θ"}]})
    svg = g.svg()
    assert 'font-family="DejaVu Sans"' in svg and "T₁ + T₂ + mg = 0" in svg


def test_components_are_dashed_never_extra_solid_forces():
    g = kit.layout({"family": "mechanics", "surface": {"type": "incline", "angle": 30}, "bodies": [{"id": "A", "t": 0.5}],
                    "forces": [{"on": "A", "dir": "down", "label": "mg"}, {"on": "A", "dir": "down_slope", "label": "mg sin θ"}]})
    arrows = [p for p in g.parts if "marker-end" in p]
    assert "stroke-dasharray" not in arrows[0] and "stroke-dasharray" in arrows[1]


def test_third_law_card_needs_the_pair_on_two_bodies():
    card = {"title": "Action and reaction act on different bodies", "core": "Newton's third law ...",
            "figure": {"family": "collision", "before": [{"label": "A"}, {"label": "B"}], "after": []}}
    assert any("third-law" in e for e in kit.card_figure_problems(card))
    card["figure"] = {"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "t": 0.35}, {"id": "B", "t": 0.6}],
                      "forces": [{"on": "B", "dir": "away:A", "label": "F₁₂"}, {"on": "A", "dir": "away:B", "label": "F₂₁"}]}
    assert kit.card_figure_problems(card) == []
    assert math.isfinite(len(kit.render(card["figure"])[0]))


def test_latex_ish_labels_become_glyphs_and_real_subscripts():
    assert kit.tidy("m_1") == [("m₁", 0)]
    assert kit.tidy("\\theta") == [("θ", 0)]
    assert kit.tidy("F_{AB}") == [("F", 0), ("AB", 1)]
    assert kit.tidy("\\Delta p") == [("Δ p", 0)]
    g = kit.layout({"family": "mechanics", "bodies": [{"id": "A", "on": "free"}, {"id": "B", "on": "free", "x": 0.8}],
                    "forces": [{"on": "B", "dir": "away:A", "label": "F_{AB}"}]})
    svg = g.svg()
    assert "F_{" not in svg and "<tspan" in svg and "AB</tspan>" in svg


def test_arrows_never_overwrite_the_body_label():
    g = kit.layout({"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "label": "m", "t": 0.5}],
                    "forces": [{"on": "A", "dir": "down", "label": "mg"}, {"on": "A", "dir": "up", "label": "N"}, {"on": "A", "dir": "right", "label": "F"}]})
    label_box = g.rects[0]  # the body's "m"
    for x1, y1, x2, y2 in g.segs[-3:]:
        n = 30
        assert not any(label_box[0] <= x1 + (x2 - x1) * i / n <= label_box[2] and label_box[1] <= y1 + (y2 - y1) * i / n <= label_box[3] for i in range(n + 1))


def test_opposing_pair_is_separated_and_never_meets():
    g = kit.layout({"family": "mechanics", "surface": {"type": "none"}, "bodies": [{"id": "A", "on": "free", "x": 0.3, "label": "A"},
                    {"id": "B", "on": "free", "x": 0.7, "label": "B"}],
                    "forces": [{"on": "A", "dir": "toward:B", "label": "F₂₁"}, {"on": "B", "dir": "toward:A", "label": "F₁₂"}]})
    (a1x, a1y, a2x, a2y), (b1x, b1y, b2x, b2y) = g.segs[-2:]
    assert a2x < b2x  # the two tips stop short of each other
    assert abs(a1y - b1y) >= 10  # and run on their own lines


def test_box_text_auto_fits():
    g = kit.layout({"family": "collision", "before": [{"label": "gun + bullet", "v": "0"}], "after": [{"label": "bullet", "v": "v", "dir": "left"}, {"label": "gun", "v": "V"}]})
    rect = [p for p in g.parts if p.startswith("<rect x=") and 'rx="6"' in p][0]
    import re
    w = float(re.search(r'width="([\d.]+)"', rect).group(1))
    assert w >= 9.6 * len("gun + bullet")


def test_zero_quantity_gets_no_arrow():
    g = kit.layout({"family": "collision", "before": [{"label": "gun + bullet", "v": "0"}], "after": []})
    assert not [p for p in g.parts if "marker-end" in p] and any("at rest" in p for p in g.parts)
    g = kit.layout({"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "t": 0.5}],
                    "forces": [{"on": "A", "dir": "right", "label": "v = 0", "kind": "velocity"}, {"on": "A", "dir": "down", "label": "mg"}]})
    assert len([p for p in g.parts if "marker-end" in p]) == 1


def test_recoil_card_shows_gun_and_bullet_moving_apart_from_rest():
    card = {"title": "Recoil of a gun", "gist": "Gun and bullet start at rest", "core": "...",
            "figure": {"family": "collision", "before": [{"label": "A", "v": "u₁"}, {"label": "B"}], "after": [{"label": "A+B", "v": "v"}]}}
    assert any("recoil" in e for e in kit.card_figure_problems(card))
    card["figure"] = {"family": "collision", "before": [{"label": "gun + bullet", "v": "0"}],
                      "after": [{"label": "gun", "v": "V", "dir": "left"}, {"label": "bullet", "v": "v", "dir": "right"}]}
    assert kit.card_figure_problems(card) == []


def test_fbd_draws_every_body_force_and_nothing_is_clipped():
    spec = dict(TABLE, forces=[{"on": "A", "dir": "string", "label": "T"}])
    assert any("body B has no force" in e for e in kit.card_figure_problems({"title": "Pulley", "figure": spec}))
    g = kit.layout(dict(TABLE, bodies=[TABLE["bodies"][0], dict(TABLE["bodies"][1], length=0.9)]))
    x0, y0, x1, y1 = g.box
    body_bottom = max(float(v) for v in __import__("re").findall(r'<rect x="[\d.]+" y="([\d.]+)"', g.svg())) + 44
    assert y1 >= body_bottom


def test_forced_piecewise_friction_graph():
    spec = {"family": "graph", "x": {"label": "applied force F (N)", "min": 0, "max": 10}, "y": {"label": "friction f (N)", "min": 0, "max": 6},
            "curves": [{"fn": "x*(x<=5) + 4*(x>5)", "label": "f"}], "points": [{"x": 5, "y": 5, "label": "f_s,max"}]}
    assert kit.validate(spec) == []
    g = kit.layout(spec)
    import re
    pts = [tuple(map(float, p.split(","))) for p in re.search(r'<polyline points="([^"]+)"', g.svg()).group(1).split()]
    ys = [y for _, y in pts]
    assert min(ys) < max(ys)  # rises
    i = min(range(len(ys)), key=lambda k: ys[k])  # the peak (smallest screen y) is f_s,max ...
    assert ys[-1] > ys[i] + 20  # ... then it drops to the lower kinetic level and stays flat
    assert abs(ys[-1] - ys[-10]) < 0.5
    assert kit.render(spec)[0][:4] == b"RIFF"


def test_normal_at_contact_never_crosses_the_label_and_recoil_pieces_fly_apart():
    g = kit.layout({"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "label": "m", "t": 0.5}],
                    "forces": [{"on": "A", "dir": "normal", "label": "N", "at": "contact"}]})
    lb = g.rects[0]
    x1, y1, x2, y2 = g.segs[-1]
    assert y1 <= lb[1]  # starts at the top edge, above the label
    g = kit.layout({"family": "collision", "before": [{"label": "gun + bullet", "v": "0"}],
                    "after": [{"label": "bullet", "v": "v", "dir": "right"}, {"label": "gun", "v": "V", "dir": "left"}]})
    import re
    arrows = [list(map(float, re.findall(r'[xy][12]="([-\d.]+)"', p))) for p in g.parts if "marker-end" in p]
    (l1, _, l2, _), (r1, _, r2, _) = sorted(arrows, key=lambda a: a[0])
    assert l2 < l1 and r2 > r1  # left piece moves left, right piece moves right


def test_pair_family_draws_the_third_law_correctly():
    import re
    for kind, attract in (("contact", False), ("gravity", True)):
        g = kit.layout({"family": "pair", "kind": kind, "a": "A", "b": "B"})
        arrows = [list(map(float, re.findall(r'[xy][12]="([-\d.]+)"', p))) for p in g.parts if "marker-end" in p]
        (a1, _, a2, _), (b1, _, b2, _) = arrows  # first: on A (left body), second: on B (right body)
        if attract:
            assert a2 > a1 and b2 < b1  # toward each other
        else:
            assert a2 < a1 and b2 > b1  # away from each other (each pushed by the other)
    card = {"title": "Action and reaction act on different bodies", "figure": {"family": "pair", "kind": "contact"}}
    assert kit.card_figure_problems(card) == []


def test_atwood_family():
    g = kit.layout({"family": "atwood", "heavier": "m2"})
    assert len([p for p in g.parts if "marker-end" in p]) == 6 and kit.render({"family": "atwood"})[0][:4] == b"RIFF"


def test_theta_label_sits_inside_the_incline_angle():
    for rises in ("right", "left"):
        g = kit.layout({"family": "mechanics", "surface": {"type": "incline", "angle": 25, "rises": rises, "label": "θ"},
                        "bodies": [{"id": "A", "t": 0.5}], "forces": [{"on": "A", "dir": "down", "label": "mg"}]})
        import re
        m = re.search(r'<text x="([\d.]+)" y="([\d.]+)"[^>]*>θ<', g.svg())
        x, y = float(m.group(1)), float(m.group(2))
        assert y < 262  # above the ground line, inside the angle
        assert (x < 240) == (rises == "right")  # at the bottom corner of the slope


def test_labels_avoid_every_arrow_label_and_hatching():
    g = kit.layout({"family": "mechanics", "surface": {"type": "floor"}, "bodies": [{"id": "A", "t": 0.5, "label": "m"}],
                    "forces": [{"on": "A", "dir": "down", "label": "mg"}, {"on": "A", "dir": "up", "label": "N"},
                               {"on": "A", "dir": "left", "label": "f", "at": "contact"}, {"on": "A", "dir": "right", "label": "F_air_push"}]})
    inside = lambda a, b: a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]  # a body's own name sits in it
    for r in g.rects:
        others = [o for o in g.rects if o is not r]
        assert not any(_overlap(r, o) and not inside(r, o) and not inside(o, r) for o in others)
    assert "F_" not in g.svg() and "air push</tspan>" in g.svg()


def _arrows(g):
    import re
    return [tuple(map(float, m)) for m in re.findall(r'<line x1="([\d.-]+)" y1="([\d.-]+)" x2="([\d.-]+)" y2="([\d.-]+)"[^>]*marker-end', g.svg())]


def test_new_templates_draw_the_physics_right():
    w = _arrows(kit.layout({"family": "walk"}))
    assert w[0][2] > w[0][0] and w[1][2] < w[1][0]  # friction on the foot forward, push on the ground backward
    c = _arrows(kit.layout({"family": "conical", "angle": 30}))
    assert c[0][3] < c[0][1] and c[0][2] < c[0][0]  # tension up the string toward the support
    assert c[1][3] > c[1][1] and c[2][2] < c[2][0]  # weight down, acceleration toward the centre
    st = _arrows(kit.layout({"family": "spring"}))[-1]
    co = _arrows(kit.layout({"family": "spring", "state": "compressed"}))[-1]
    assert st[2] < st[0] and co[2] > co[0]  # restoring force toward the natural length
    b = _arrows(kit.layout({"family": "fluid"}))
    assert b[0][3] < b[0][1] and b[1][3] > b[1][1]
    d = _arrows(kit.layout({"family": "fluid", "kind": "drag"}))
    assert d[0][3] > d[0][1] and d[1][3] < d[1][1]  # v down, drag up
    assert len(_arrows(kit.layout({"family": "lami"}))) == 3


def test_new_templates_have_no_collisions():
    for sp in ({"family": "walk"}, {"family": "conical"}, {"family": "spring"}, {"family": "spring", "state": "compressed"},
               {"family": "fluid"}, {"family": "fluid", "kind": "drag"}, {"family": "lami"}):
        g = kit.layout(sp)
        inside = lambda a, b: a[0] >= b[0] and a[1] >= b[1] and a[2] <= b[2] and a[3] <= b[3]  # a body's own name sits in it
        texts = g.rects
        for i, r in enumerate(texts):
            assert not any(_overlap(r, o) and not inside(r, o) and not inside(o, r) for o in texts[i + 1:]), (sp, r)


def test_concept_flow_is_structured():
    assert kit.validate({"family": "flow", "steps": ["a long sentence copied from the core that runs on and on …", "b"]})
    assert kit.validate({"family": "flow", "steps": ["one"]})
    assert not kit.validate({"family": "flow", "steps": ["ΣF = 0", "a = 0", "v constant"]})


def test_a_tall_narrow_drawing_is_never_cropped():
    import re
    g = kit.layout({"family": "mechanics", "surface": {"type": "none"}, "bodies": [{"id": "A", "shape": "ball", "label": "m", "on": "free", "x": 0.5, "y": 0.5}],
                    "forces": [{"on": "A", "dir": "up", "label": "T"}, {"on": "A", "dir": "down", "label": "mg"}]})
    vx, vy, vw, vh = map(float, re.search(r'viewBox="([\d.-]+) ([\d.-]+) ([\d.-]+) ([\d.-]+)"', g.svg()).groups())
    for x0, y0, x1, y1 in g.rects:
        assert vx <= x0 and x1 <= vx + vw and vy <= y0 and y1 <= vy + vh


def test_pair_forces_sit_on_their_own_bodies():
    a = _arrows(kit.layout({"family": "pair", "kind": "gravity", "a": "Stone", "b": "Earth"}))
    assert a[0][0] == 130 and a[0][2] > a[0][0]  # on A: tail at A's centre, toward B
    assert a[1][0] == 350 and a[1][2] < a[1][0]  # on B: tail at B's centre, toward A
    c = _arrows(kit.layout({"family": "pair", "kind": "contact"}))
    assert c[0][2] < c[0][0] and c[1][2] > c[1][0]  # contact: each away from the other body
    st = _arrows(kit.layout({"family": "pair", "kind": "contact", "stack": True}))
    assert st[0][3] < st[0][1] and st[1][3] > st[1][1]  # on the top body up, on the lower body down


def test_more_templates_render_cleanly():
    for sp in ({"family": "rope"}, {"family": "rolling"}, {"family": "axes3d"}, {"family": "coin_card"}, {"family": "rocket"}, {"family": "lean", "angle": 40}):
        kit.render(sp)
    r = _arrows(kit.layout({"family": "rolling"}))
    assert r[2][0] > 220  # N acts ahead of the lowest point (motion to the right)
    ln = _arrows(kit.layout({"family": "lean", "angle": 40}))
    assert ln[1][2] < ln[1][0]  # friction toward the centre (the side the rider leans to)
