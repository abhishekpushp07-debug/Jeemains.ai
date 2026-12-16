"""Phase 48 (CTO): the photo vision check — strict parsing, the keep rule, outage-safety, the cap, the dark exception."""
from features.colleges.research import commons as C
from features.colleges.research import vision as V


def test_parse_is_strict():
    ok = '{"label": "building", "campus": true, "bright": true, "room": "none"}'
    assert V.parse(ok) == {"label": "building", "campus": True, "bright": True, "room": "none"}
    assert V.parse("```json\n" + ok + "\n```")
    assert V.parse('{"label": "building", "campus": true, "bright": true}') is None  # a key missing
    assert V.parse('{"label": "castle", "campus": true, "bright": true, "room": "none"}') is None  # not a label
    assert V.parse('{"label": "building", "campus": "yes", "bright": true, "room": "none"}') is None
    assert V.parse('Sure! {"label": "building"}') is None


def test_keep_rule():
    b = {"label": "building", "campus": True, "bright": False, "room": "none"}
    assert V.keep(b) and V.keep({**b, "label": "campus area"})
    assert not V.keep({**b, "campus": False})
    for lab in ("people", "nature", "event", "sign", "other"):
        assert not V.keep({**b, "label": lab})
    i = {"label": "interior", "campus": True, "bright": True, "room": "library"}
    assert V.keep(i) and V.keep({**i, "room": "lecture hall"})
    assert not V.keep({**i, "bright": False}) and not V.keep({**i, "room": "none"})


def test_outage_and_cap_are_unchecked(monkeypatch, tmp_path):
    monkeypatch.setattr(V, "CACHE", tmp_path / "c.json")
    monkeypatch.setattr(V, "LEDGER", tmp_path / "l.jsonl")

    def down(coro):
        coro.close()
        raise TimeoutError("down")
    monkeypatch.setattr(V, "_run", down)
    monkeypatch.setattr(V, "_small", lambda raw: "x")
    assert V.check("File:a.jpg", b"x", "c1") is None
    monkeypatch.setitem(V._spent, "c2", V.CAP_USD)
    assert V.check("File:b.jpg", b"x", "c2") is None  # the cap: no call at all


def _cand(title):
    return {"title": f"File:{title}.jpg", "file_page": f"https://commons.wikimedia.org/wiki/File:{title}.jpg", "caption": title,
            "in_category": "Category:Test University", "found_in": "category", "width": 1600, "height": 1067,
            "author": "x", "preview": "https://x/p.jpg"}


def test_pick_with_vision(monkeypatch):
    col = {"name": "Test University", "short": "TU", "city": "Testpur", "id": "tu"}
    verdicts = {"File:Main building TU.jpg": {"label": "building", "campus": True, "bright": True, "room": "none", "keep": True},
                "File:Library block TU.jpg": {"label": "nature", "campus": True, "bright": True, "room": "none", "keep": False},
                "File:Hostel block TU.jpg": None}  # outage
    monkeypatch.setattr("features.colleges.research.vision.check", lambda key, raw, cid, fetch=None: verdicts[key])
    monkeypatch.setattr(C, "_luma", lambda url: 200.0)
    r = C.pick([_cand("Main building TU"), _cand("Library block TU"), _cand("Hostel block TU")], col, vision=True)
    assert [p["title"] for p in r["picked"]] == ["File:Main building TU.jpg"]
    assert r["skipped"].get("vision_nature") == 1 and r["skipped"].get("vision_unchecked") == 1, r["skipped"]


def test_dark_building_stays_only_with_a_building_label(monkeypatch):
    col = {"name": "Test University", "short": "TU", "city": "Testpur", "id": "tu"}
    monkeypatch.setattr(C, "_luma", lambda url: 60.0)  # dark
    v = {"label": "building", "campus": True, "bright": False, "room": "none", "keep": True}
    monkeypatch.setattr("features.colleges.research.vision.check", lambda key, raw, cid, fetch=None: v)
    assert len(C.pick([_cand("Main building TU")], col, vision=True)["picked"]) == 1
    assert C.pick([_cand("Main building TU")], col)["picked"] == []  # without the check the brightness rule stands
    v2 = {"label": "interior", "campus": True, "bright": True, "room": "library", "keep": True}
    monkeypatch.setattr("features.colleges.research.vision.check", lambda key, raw, cid, fetch=None: v2)
    assert C.pick([_cand("Main building TU")], col, vision=True)["picked"] == []  # a dim interior stays rejected
