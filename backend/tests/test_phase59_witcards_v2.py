"""Phase 59: witcard.v2 (REQ-1250): v1 plus an optional figure and example; v1 keeps working. Checker only (no writes)."""
import json
from pathlib import Path

import httpx

from features.content.service import chapter_index
from features.witcards.importer import card_format, check_card, check_figure

API = "http://localhost:8001/api"
SAMPLE = json.loads(Path("/app/content_kit/samples/sample_phase4.json").read_text())["cards"]
IDX = chapter_index()
FREE = {"key": "phy11/lom/terminal-velocity.webp", "kind": "free", "credit": "NASA", "licence": "Public domain", "source_url": "https://images.nasa.gov/x"}


def test_v1_cards_unchanged_and_still_v1():
    for c in SAMPLE:
        assert check_card(c, IDX) == [], c["id"]
        assert card_format(c) == "witcard.v1"


def test_v2_figure_and_example_accepted():
    for fig in (FREE, {"key": "phy11/lom/01", "kind": "ai", "credit": "AI-generated (Nano Banana)"}, {"key": "wc-phy11-lom-01", "kind": "diagram"}):
        c = {**SAMPLE[0], "figure": fig, "example": "A 2 kg block pushed with 10 N on ice speeds up at 5 m/s²."}
        assert check_card(c, IDX) == [], fig
        assert card_format(c) == "witcard.v2"
    assert card_format({**SAMPLE[0], "example": "x"}) == "witcard.v2"


def test_v2_bad_figures_and_examples_refused():
    assert check_figure({**FREE, "url": "https://x"}) == ["figure has unknown fields"]
    assert "figure kind must be free, ai, diagram or kit" in check_figure({**FREE, "kind": "stock"})
    assert "a free figure needs its credit, licence and source_url" in check_figure({"key": "a", "kind": "free"})
    assert "an AI figure needs its credit" in check_figure({"key": "a", "kind": "ai"})
    assert "figure source_url must be https" in check_figure({**FREE, "source_url": "http://x"})
    assert "figure key missing or not allowed" in check_figure({**FREE, "key": "../etc"})
    assert "example too long" in check_card({**SAMPLE[0], "example": "x" * 221}, IDX)
    assert "no PYQ counts or statistics" in check_card({**SAMPLE[0], "example": "Asked 5 times in JEE"}, IDX)


def test_chapter_payload_shape_unchanged_for_v1():
    r = httpx.get(f"{API}/witcards/chapter/jee-math-12-integrals")  # Phase 60: Laws of Motion became the v2 pilot
    cards = r.json()["cards"]
    # root (19 Dec): Integrals XII was rebuilt as a v3 chapter; the 10 legacy v1 cards are retired as aliases of the new ones
    assert len(cards) >= 60 and all("format" not in c and c.get("figure") for c in cards)
    al = {a for c in cards for a in (c.get("aliases") or [])}
    assert {f"wc-math12-int-{k:02d}" for k in range(1, 11)} <= al
