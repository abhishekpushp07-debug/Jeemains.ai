"""Root (20 Dec, Phase 76 gallery): a rules-only, $0 sweep over the live card-face CHIP specs.
Flags (chips101.chip_defect): a leading / trailing function word, ASCII exponent notation (^ / **), an unbalanced bracket, a dangling
operator at either end, a bare unit. Fix order: strip the function word only if what remains is a valid chip (chips101.kind, which
includes chip_bad); caret -> Unicode superscripts when every character has a form; everything else -> the gist face that
content_audit.keyfact_specs() already builds ({chip: "", gist: the card's own gist}). Locked figures (figlock / named) are skipped
and listed. Every changed face is re-rendered server-side in the same family (store_spec), the old figure kept in figure_history.
  python -m features.witcards.engine.chipfix76 [--apply]"""
import json
import sys
from datetime import datetime, timezone

from . import kit  # noqa: F401  -- kit before figgate (import order)
from . import chips101 as X
from . import figlock
from .content_audit import keyfact_specs
from .core import db
from .fallbacks import store_spec

OUT = "/app/memory/product/phase76/chipfix76_result.json"


def _strip_fw(c: str) -> str:
    w = c.split()
    while w and X._fw(w[0]):
        w = w[1:]
    while w and X._fw(w[-1]):
        w = w[:-1]
    return " ".join(w)


def plan(d: dict) -> tuple[str, dict | None, str]:
    """(action, new spec or None, why) for one live chip face."""
    sp = d["figure"]["spec"]
    c = str(sp.get("chip") or "").strip()
    why = X.chip_defect(c)
    if not why:
        return "ok", None, ""
    if why.startswith("function word"):
        n = _strip_fw(c)
        k = X.kind(n) if n else None
        if k:
            return "fixed", {**sp, "chip": n, "chip_kind": k}, why
    elif why == "ASCII exponent notation":
        n = X.caret_to_sup(c)
        k = X.kind(n) if n else None
        if k:
            return "converted", {**sp, "chip": n, "chip_kind": k}, why
        why += " (no superscript form)" if n is None else " (converted chip still not valid)"
    g = [s for s in keyfact_specs(d) if not s.get("chip")]
    return ("demoted", g[0], why) if g else ("no_gist", None, why)


def run(apply: bool) -> dict:
    W = db()["witcards"]
    now = datetime.now(timezone.utc).isoformat()
    res = {"scanned": 0, "flagged": 0, "fixed": 0, "converted": 0, "demoted": 0, "no_gist": [], "locked_skipped": [], "examples": [],
           "by_defect": {}}
    q = {"figure.family": "cardface", "figure.spec.chip": {"$nin": ["", None]}, "hidden": {"$ne": True}}
    for d in list(W.find(q, {"_id": 0})):
        res["scanned"] += 1
        act, new, why = plan(d)
        if act == "ok":
            continue
        res["flagged"] += 1
        res["by_defect"][why.split(" (")[0]] = res["by_defect"].get(why.split(" (")[0], 0) + 1
        old = d["figure"]["spec"].get("chip")
        if figlock.locked(d):
            res["locked_skipped"].append({"id": d["id"], "chip": old, "defect": why})
            continue
        if act == "no_gist":
            res["no_gist"].append({"id": d["id"], "chip": old, "defect": why})
            continue
        res[act] += 1
        ex = {"id": d["id"], "chapter": d["chapter_id"], "action": act, "defect": why, "before": old,
              "after": new.get("chip") or ("gist: " + str(new.get("gist"))[:90])}
        if len([e for e in res["examples"] if e["action"] == act]) < 5:
            res["examples"].append(ex)
        if apply:
            fig = store_spec(new, "Drawn by Wit Cards from the card")
            if not fig:
                res.setdefault("render_failed", []).append(d["id"])
                continue
            W.update_one({"id": d["id"]}, {"$set": {"figure": fig}, "$push": {"figure_history": {
                "at": now, "event": f"root 20 Dec chip sweep: {act} ({why})", "old_family": "cardface", "old": d.get("figure")}}})
    res["applied"] = apply
    if apply:
        json.dump(res, open(OUT, "w"), indent=1, ensure_ascii=False)
    return res


if __name__ == "__main__":
    r = run("--apply" in sys.argv)
    print("CHIPFIX76", json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in r.items() if k != "examples"}))
    for e in r["examples"]:
        print(" ", json.dumps(e, ensure_ascii=False))
