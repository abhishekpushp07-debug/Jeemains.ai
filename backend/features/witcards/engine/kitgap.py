"""Root (iteration 104, decision 2): before drafting the next Chemistry / Physics chapter, cluster the chapter's cards that ended as
card faces / text boxes (and the capflight template failures) into shared ideas: an existing kit family that should draw them, or a
NEW $0 kit family worth writing (several cards share it). One strong-model call per chapter (visual-repass). Report only - the
families themselves are code, written and gate-checked by hand."""
import glob
import json
import re
import sys

from . import kit
from .core import Run, db

OUT = "/app/memory/product/phase62/kitgap104.json"
TEXTF = {"cardface", "flow", "compare", "tree", "venn", "cycle", "timeline", "textbox"}


def chapter(ch: str) -> dict:
    from .approvals import check
    W = db()["witcards"]
    cards = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}, "figure.family": {"$in": sorted(TEXTF)}}, {"_id": 0, "id": 1, "title": 1, "gist": 1}))
    why = {}
    for f in glob.glob(f"/app/**/{ch}*.capflight.json", recursive=True):
        try:
            why.update(json.load(open(f)).get("why") or {})
        except Exception:  # noqa: BLE001
            pass
    lst = "\n".join(f"{c['id'].rsplit('-', 1)[-1]}) {c['title']} - {str(c.get('gist', ''))[:110]}" for c in cards[:220])
    fails = "\n".join(f"- {k[:80]}: {v[:60]}" for k, v in list(why.items())[:40])
    check(f"visual-repass-kitgap-{ch}", "visual-repass", 0.08)
    run = Run(f"visual-repass-kitgap-{ch}", 0.08, bucket="visual-repass")
    r = run.ai("text", "gemini", "gemini-3.1-pro-preview", "You design code-drawn diagram templates for NCERT revision cards. Reply with JSON only.",
               f"Chapter {ch}. These revision cards currently show only a text panel (no real figure):\n{lst}\n\nTemplate failures (idea: why):\n{fails}\n\n"
               f"Existing code templates (family names): {', '.join(sorted(kit.FAMILIES))}\n\n"
               "Group the cards into clusters that ONE parameterised code-drawn diagram could draw exactly with each card's own values "
               "(a structure, reaction, trend chart, set-up, energy diagram, circuit, field, graph ...). For each cluster give either an "
               "existing family that should already draw it, or a NEW family: its name, exactly what it draws, and its spec parameters. "
               "Only clusters of >= 3 cards; skip ideas no diagram would clarify.\n"
               'Reply {"clusters":[{"idea":"...","cards":["003","017"],"existing":"family or null","new":{"name":"...","draws":"...","params":{"p":"meaning"}} or null}]}',
               est=0.04, params={"max_tokens": 16000, "extra_body": {"thinking_config": {"thinking_level": "low"}}})
    m = re.search(r"\{.*\}", r or "", re.S)
    cl = (json.loads(m.group(0)) if m else {}).get("clusters") or []
    return {"chapter": ch, "text_cards": len(cards), "clusters": cl, "spent": round(run.spent(), 4)}


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("kitgap")
    out = json.load(open(OUT)) if __import__("os").path.exists(OUT) else {}
    for ch in sys.argv[1:]:
        out[ch] = chapter(ch)
        json.dump(out, open(OUT, "w"), indent=1)
        o = out[ch]
        print("KITGAP", ch, o["text_cards"], "cards", len(o["clusters"]), "clusters", o["spent"])
        for c in o["clusters"]:
            print("  ", len(c.get("cards") or []), "|", c.get("idea", "")[:70], "|", c.get("existing"), "|", (c.get("new") or {}).get("name"), (c.get("new") or {}).get("draws", "")[:90])
