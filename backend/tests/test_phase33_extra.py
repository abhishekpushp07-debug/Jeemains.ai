"""Phase 33b: the Witcircle extra import's code-only gates and adapters (no network, no database)."""
from features.sync import extra


def card(**kw):
    c = {"id": "x", "subject": "Biology", "chapter": "Evolution", "topic": "t", "prompt": "Fossils are generally found in:",
         "options": ["Sedimentary rocks", "Igneous rocks", "Metamorphic rocks", "Any type of rock"], "answer": 0,
         "explain": "Fossils form in layers of sediment.", "formula": ""}
    c.update(kw)
    return c


def test_clean_card_passes():
    assert extra.gate(card(), False, []) == []


def test_option_rules():
    assert "3 options, not 4" in extra.gate(card(options=["a1", "b2", "c3"]), False, [])
    assert "two options are the same" in extra.gate(card(options=["Na", "na", "K", "Cs"]), False, [])
    assert "an empty option" in extra.gate(card(options=["Na", " ", "K", "Cs"]), False, [])
    assert "answer is not one of the options" in extra.gate(card(answer=4), False, [])
    assert extra.gate(card(options=["Na", "K", "Cs", "Rb"]), False, []) == []  # "Na" is sodium, not N/A
    assert extra.gate(card(options=["1", "2", "3", "4"]), False, []) == []  # numeric answers are real options
    assert "placeholder option" in extra.gate(card(options=["Option A", "K", "Cs", "Rb"]), False, [])


def test_text_rules():
    assert "no explanation" in extra.gate(card(explain=""), False, [])
    assert any(w.startswith("placeholder / meta text") for w in extra.gate(card(prompt="Lorem ipsum dolor?"), False, []))
    assert extra.gate(card(prompt='"I cannot help ___ at his jokes." Choose the correct form.'), False, []) == []
    c = card(explain="Distance is 0.34 × 10–9 m per base pair here.")
    assert extra.gate(c, False, []) == [] and "×10⁻⁹" in c["explain"]
    c = card(prompt=r"Value of $\frac{1}{2}$ is")
    extra.gate(c, False, [])
    assert "$" not in c["prompt"] and "\\" not in c["prompt"]


def test_answer_vs_explanation():
    assert any("explanation names option C" in w for w in extra.gate(card(explain="Hence the correct answer is (c)."), False, []))
    assert extra.gate(card(explain="Hence the correct answer is (a)."), False, []) == []
    assert any("explanation says the answer is" in w for w in extra.gate(card(explain="The answer is igneous rocks, formed from magma."), False, []))


def test_picture_need():
    assert any(w.startswith("needs a picture") for w in extra.gate(card(prompt="Which part is marked A in this figure?"), False, []))
    assert extra.gate(card(prompt="Which part is marked A in this figure?"), True, []) == []
    assert extra.gate(card(prompt="Given below are two statements: one is labelled as Assertion A and the other as Reason R."), False, []) == []
    assert extra.gate(card(prompt="The graph of y = 1/x for x > 0 is"), False, []) == []


def test_licences():
    assert extra.licence_of("Kurzon · CC BY 3.0 · Wikimedia Commons") == ("Kurzon", "CC BY 3.0")
    assert extra.licence_of("A · B · Public domain · Wikimedia Commons") == ("A · B", "Public domain")
    assert extra.licence_of("NCERT Biology XI, Figure 5.1 · © NCERT") is None
    assert extra.licence_of("Someone · GFDL · Wikimedia Commons") is None
    assert extra.licence_of("Someone · CC BY-NC 4.0 · Wikimedia Commons") is None


def test_adapt_a_picture_and_label():
    pics = {"wm-1": {"id": "wm-1", "path": "witcircle/cards/wm-1.webp", "sha": "s", "w": 900, "h": 600, "credit": "Ann · CC0 · Wikimedia Commons"},
            "ncert-1": {"id": "ncert-1", "path": "p", "sha": "t", "w": 400, "h": 300, "credit": "NCERT · © NCERT"}}
    src = {"id": "x", "subject": "Biology", "chapter": "Evolution", "prompt": "Which part is marked A in this figure?", "options": ["a1", "b1", "c1", "d1"],
           "answer": 0, "explain": "long enough", "year": "NEET 2019", "batch": "b", "source": {"id": "wikimedia-commons"},
           "diagram": {"kind": "picture", "picture": {"id": "wm-1", "marks": [{"letter": "A", "x": 450, "y": 300}]}}}
    c, pic, notes = extra.adapt_a(src, pics, {})
    assert c["source_label"] == "NEET 2019" and c["syllabus"] == "NEET" and pic["licence"] == "CC0" and pic["marks"] == [{"letter": "A", "fx": 0.5, "fy": 0.5}]
    src["diagram"]["picture"]["id"] = "ncert-1"
    c, pic, notes = extra.adapt_a(src, pics, {})
    assert pic is None and notes and any(w.startswith("needs a picture") for w in extra.gate(c, False, notes))


def test_dup_key_ignores_option_order_and_case():
    a, b = card(), card(options=list(reversed(card()["options"])), prompt="FOSSILS are generally found in")
    assert extra.dup_key(a) == extra.dup_key(b)


def test_webp_small(tmp_path):
    import io
    import random
    from PIL import Image
    im = Image.new("RGB", (1600, 1200))
    im.putdata([(random.randrange(256), random.randrange(256), random.randrange(256)) for _ in range(1600 * 1200)])
    buf = io.BytesIO()
    im.save(buf, "PNG")
    data, w, h = extra._webp_small(buf.getvalue())
    assert data[:4] == b"RIFF" and data[8:12] == b"WEBP" and max(w, h) <= 900
