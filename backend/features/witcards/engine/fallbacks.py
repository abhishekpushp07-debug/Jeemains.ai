"""Root (17 Dec): no takedown may leave a card empty. Every live figure that is not itself a code drawing gets a stored fallback at $0:
the card's own code drawing if it had one (figure_prev), else a text box drawn from the card (gold.concept_figure). Also the 90 hidden
AI-image cards: their AI figure is replaced (web lane first, scored >= 8; else a text box), so none is left with an AI image or none.
    cd /app/backend && python -m features.witcards.engine.fallbacks            # $0
    cd /app/backend && python -m features.witcards.engine.fallbacks --ai 0.40  # the hidden AI cards through the web lane (vision)"""
import argparse
import hashlib
import json
from collections import Counter
from datetime import datetime, timezone

from . import kit
from .core import FIG_PREFIX, CapReached, Run, db, put_blob
from .gold import concept_figure


def text_box(c: dict) -> dict | None:
    spec = concept_figure(c)
    try:
        if kit.collisions(kit.layout(spec)):
            spec = {**spec, "steps": spec["steps"][:3]}
        webp, w, h = kit.render(spec)
    except Exception:  # noqa: BLE001
        return None
    key = "kit/" + hashlib.sha256(webp).hexdigest()[:16] + ".webp"
    put_blob(FIG_PREFIX + key, webp, "image/webp")
    return {"key": key, "kind": "kit", "w": w, "h": h, "family": "flow", "credit": "Drawn by Wit Cards from the card", "spec": spec}


def store_spec(spec: dict, credit: str) -> dict | None:
    """Render any kit spec and store it; None when it does not render or collides."""
    try:
        if kit.validate(spec) or kit.collisions(kit.layout(spec)):
            return None
        webp, w, h = kit.render(spec)
    except Exception:  # noqa: BLE001
        return None
    key = "kit/" + hashlib.sha256(webp).hexdigest()[:16] + ".webp"
    put_blob(FIG_PREFIX + key, webp, "image/webp")
    return {"key": key, "kind": "kit", "w": w, "h": h, "family": spec.get("family"), "credit": credit, "spec": spec}


def build() -> Counter:
    W, n = db()["witcards"], Counter()
    for d in W.find({"figure.kind": {"$in": ["free", "owned"]}, "figure_prev": {"$exists": False}}, {"_id": 0, "id": 1, "title": 1, "core": 1, "gist": 1, "formula": 1, "example": 1}):
        fb = text_box(d)
        if fb:
            W.update_one({"id": d["id"]}, {"$set": {"figure_prev": fb}})
            n["text-box fallback"] += 1
    n["already had a fallback"] = W.count_documents({"figure.kind": {"$in": ["free", "owned"]}, "figure_prev": {"$exists": True}})
    n["web/Commons figures without any fallback now"] = W.count_documents({"figure.kind": {"$in": ["free", "owned"]}, "figure_prev": {"$exists": False}})
    return n


def ai_cards(cap: float) -> dict:
    from . import webimg as WI
    from . import figures as F
    W = db()["witcards"]
    run = Run("webimg-ai-cards", cap=cap, bucket="webimg")
    rows, res = [], Counter()
    for d in W.find({"figure.kind": "ai"}, {"_id": 0, "id": 1, "title": 1, "core": 1, "gist": 1, "formula": 1, "example": 1, "chapter_id": 1, "figure": 1, "hidden": 1}):
        shows = f"AI picture: {d['figure'].get('caption') or ', '.join(d['figure'].get('labels') or []) or d['title']}"
        subj = WI.subject_of(d["chapter_id"])
        new = None
        try:
            c = WI.find(run, subj, f"{d['title']}. {d.get('core', '')[:220]}", WI.queries(d["title"], "", d.get("core", "")[:200], "", subj), d["chapter_id"])
            raw = c and WI.raw_of(run, c)
            if raw:
                key, _ = F.store(d["chapter_id"].split("-", 3)[-1][:12], raw)
                new = WI._with_scores(WI.figure_of(c, key), c)
                res["web image"] += 1
        except CapReached:
            pass
        if not new:
            new = text_box(d)
            res["text box"] += 1 if new else 0
        if new:
            W.update_one({"id": d["id"]}, {"$set": {"figure": new, "figure_prev": text_box(d) if new.get("kind") != "kit" else None, "figure_ai_retired": d["figure"]},
                                           "$push": {"figure_history": {"at": datetime.now(timezone.utc).isoformat(), "event": "AI image retired"}}})
        rows.append({"id": d["id"], "hidden": bool(d.get("hidden")), "showed": shows[:120], "now": (new or {}).get("source") or (new or {}).get("family")})
    return {"result": dict(res), "rows": rows, "spent": round(Run.spent_bucket("webimg"), 3)}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--ai", type=float, default=0.0)
    a = ap.parse_args()
    print("FALLBACKS", dict(build()), flush=True)
    if a.ai:
        r = ai_cards(a.ai)
        json.dump(r, open("/app/memory/product/phase62/ai_cards_retired.json", "w"), indent=1, ensure_ascii=False)
        print("AI", r["result"], r["spent"], flush=True)
