# The server deals a card with a figure only if the app can draw that figure (iteration 208: heart / nephron / flower
# cards were counted but never dealt, and the app knew "human_heart", not "heart"). Both lists must stay the same.
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from rapid_deck import KINDS  # noqa: E402

APP = Path(__file__).resolve().parents[2] / "frontend" / "src" / "rapid" / "Diagram.tsx"


def test_server_deals_exactly_the_figures_the_app_draws():
    lists = re.findall(r"\[([^\]]*)\]\.includes\(diagram\.kind\)", APP.read_text())
    drawn = {k for part in lists for k in re.findall(r'"([a-z_]+)"', part)}
    drawn |= set(re.findall(r'diagram\.kind === "([a-z_]+)"', APP.read_text()))  # V8: "picture" (CardPicture.tsx)
    assert lists and drawn == KINDS, (sorted(drawn - KINDS), sorted(KINDS - drawn))
