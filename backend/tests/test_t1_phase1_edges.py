# T1 (Phase 1 pockets 1-5): edge cases of matched.shape_shift (headline, scores, max 4 matches, places) and the
# preview-only screenshots page through the public preview URL. Read-only: nothing is written to any database.
import math
import os
import re
import sys

import pytest
import requests

sys.path.insert(0, "/app/backend")
import matched  # noqa: E402

BASE = [l.split("=", 1)[1].strip().strip('"').rstrip("/") for l in open("/app/frontend/.env") if l.startswith("EXPO_PUBLIC_BACKEND_URL=")][0]
UA = {"User-Agent": "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36"}
SID = "2027-01-25-s1"


def ours(text="Our q", **more):
    return {"text": text, "options": [], "images": [], **more}


def shift(items, **more):
    return matched.shape_shift({"_id": SID, "items": items, **more})


def item(our_list, n=1):
    return {"n": n, "subject": "Physics", "chapter": "K", "jee": {"text": "JEE q"}, "ours": our_list}


# ---- Pocket 1: headline ----
class TestHeadline:
    def test_headline_kept_exactly(self):
        assert shift([item([ours()])], headline="  Matched 18 of 75 questions  ")["headline"] == "Matched 18 of 75 questions"

    @pytest.mark.parametrize("bad", [None, 5, True, ["x"], {"t": 1}, "   "])
    def test_non_string_or_blank_headline_empty(self, bad):
        assert shift([item([ours()])], headline=bad)["headline"] == ""

    def test_long_headline_cut_to_160(self):
        assert len(shift([item([ours()])], headline="x" * 500)["headline"]) == 160


# ---- Pocket 2: scores and at most 4 matches in website order ----
class TestScores:
    @pytest.mark.parametrize("raw,want", [(92, 92), (92.4, 92), (0, 0), (100, 100), (99.6, 100), (100.01, None), (-1, None),
                                          ("92", None), (True, None), (None, None), (float("nan"), None), (math.inf, None)])
    def test_score(self, raw, want):
        assert matched._score(raw) == want

    def test_six_sent_four_kept_in_order(self):
        s = shift([item([ours(f"o{i}", tag=f"T{i}", score=90 - i) for i in range(6)])])
        got = s["items"][0]["ours"]
        assert [o["text"] for o in got] == ["o0", "o1", "o2", "o3"]
        assert [o["score"] for o in got] == [90, 89, 88, 87]

    def test_invalid_match_among_first_four_drops_a_valid_fifth(self):
        """6 sent, the 2nd has no text/images: it is dropped first, then the first 4 good ones are shown (spec: 'up to 4 matches')."""
        lst = [ours("o0"), {"text": "", "images": []}, ours("o2"), ours("o3"), ours("o4"), ours("o5")]
        got = [o["text"] for o in shift([item(lst)])["items"][0]["ours"]]
        assert got == ["o0", "o2", "o3", "o4"], got

    def test_one_match(self):
        s = shift([item([ours("only", tag="Twin", score=64)])])
        assert s["matched"] == 1 and len(s["items"][0]["ours"]) == 1 and s["items"][0]["ours"][0]["score"] == 64

    def test_zero_matches_item_dropped(self):
        s = shift([item([])])
        assert s is not None and s["matched"] == 0 and s["items"] == []


# ---- Pocket 3: places ----
class TestPlaces:
    def test_places_rules(self):
        rows = [{"section": "AITS", "label": "AITS Mock 1 · Q 5"}, {"section": "AITS", "label": "AITS Mock 1 · Q 5"},
                {"section": "aits", "label": "lower"}, {"section": "Nope", "label": "x"}, {"section": "PYQ", "label": "  "},
                "str", None, 5, {"section": "PYQ"}, {"section": "PYQ", "label": "JEE Main 2025 · 22 Jan S1 · Q 3"},
                {"section": "PYQ", "label": "  JEE Main 2025 · 22 Jan S1 · Q 3  "}]
        got = matched._places(rows)
        assert got == [{"section": "AITS", "label": "AITS Mock 1 · Q 5"}, {"section": "PYQ", "label": "JEE Main 2025 · 22 Jan S1 · Q 3"}]

    def test_places_max_20_and_label_80(self):
        got = matched._places([{"section": "Mocks", "label": f"{i}" + "y" * 200} for i in range(30)])
        assert len(got) == 20 and all(len(p["label"]) == 80 for p in got)

    @pytest.mark.parametrize("bad", [None, {}, "AITS", 5, []])
    def test_non_list_locations_empty(self, bad):
        assert matched._places(bad) == []


# ---- Pocket 5: preview-only screenshots page (public preview URL, browser User-Agent) ----
class TestPreviewShots:
    def test_page_lists_every_file(self):
        r = requests.get(f"{BASE}/api/preview/shots", headers=UA, timeout=30)
        assert r.status_code == 200 and "text/html" in r.headers.get("content-type", "")
        assert "no-store" in r.headers.get("cache-control", "")
        files = sorted(p for p in os.listdir("/app/plan/screens_for_website_5dec") if p.endswith((".jpeg", ".png")))
        links = re.findall(r'<a download="([^"]+)" href="/api/preview/shots/([^"]+)">Save karein</a>', r.text)
        assert sorted(a for a, _ in links) == files and all(a == b for a, b in links)

    def test_every_listed_file_served(self):
        r = requests.get(f"{BASE}/api/preview/shots", headers=UA, timeout=30)
        for name in re.findall(r'href="/api/preview/shots/([^"]+)"', r.text):
            f = requests.get(f"{BASE}/api/preview/shots/{name}", headers=UA, timeout=30)
            assert f.status_code == 200 and f.headers["content-type"].startswith("image/") and len(f.content) > 1000, name

    @pytest.mark.parametrize("name", ["nope.png", "..%2F..%2Fbackend%2F.env", "%2E%2E%2Fserver.py", "..%5Cserver.py", "plan.md",
                                      "dream_meter_home.JPEG", "dream_meter_home.jpeg%00.png"])
    def test_unknown_or_traversal_404(self, name):
        r = requests.get(f"{BASE}/api/preview/shots/{name}", headers=UA, timeout=30)
        # a NUL byte is refused by the preview edge itself (400) before reaching the app
        assert r.status_code in ((400, 404) if "%00" in name else (404,)), (name, r.status_code)
