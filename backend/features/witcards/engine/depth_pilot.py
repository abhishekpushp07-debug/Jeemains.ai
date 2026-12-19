"""Owner (19 Dec): Biology depth pilot - Human Reproduction 82 → ~181 cards, $2.00 hard cap from the Biology bucket.
New cards per NCERT section in proportion to the section's length (no section padded); rollout.topup runs the full pipeline
(NCERT-grounded drafting, verification, duplicates vs the live chapter, figures kit → web ≥ 8 → honest text box, import)."""
import json
import sys

from . import rollout as R

CH = "neet-bio-12-human-reproduction"
PER_CARD = 0.0145
CHARS_PER_CARD = 130  # density target: ~1 card per 130 NCERT characters (82 live cards were ~1 per 288)


def plan() -> dict:
    p = R.run_chapter(CH, 1, PER_CARD, only_prep=True)
    from collections import Counter
    from .core import db
    from . import gold as G
    tags = G.ncert_tags(None, G.BOOK)
    live = Counter(d["ncert"] for d in db()["witcards"].find({"chapter_id": CH, "hidden": {"$ne": True}}, {"ncert": 1}))
    extra = {}
    for key, sec in G.SEC.items():
        txt = p["secs"].get(sec) or ""
        n = max(0, round(len(txt) / CHARS_PER_CARD) - live.get(tags.get(sec), 0))
        if n:
            extra[key] = {"n": n, "section": sec, "name": tags.get(sec, sec).split(", ", 1)[-1], "sub": G.SUBTOPIC_OF.get(key)}
    return extra


if __name__ == "__main__":
    from .supervised import require
    require("depth_pilot")  # root (iteration 96): lanes run only under the watchdog
    extra = plan()
    print("PLAN", json.dumps({k: v["n"] for k, v in extra.items()}), sum(v["n"] for v in extra.values()), flush=True)
    if "--go" in sys.argv:
        r = R.topup(CH, extra, PER_CARD)
        json.dump(r, open("/app/memory/product/phase62/depth_pilot_hr.json", "w"), indent=1, default=str)
        print("PILOT", json.dumps({k: v for k, v in r.items() if not isinstance(v, (list, dict))}, default=str), flush=True)
