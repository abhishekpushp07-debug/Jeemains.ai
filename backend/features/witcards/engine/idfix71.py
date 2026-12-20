"""Root (Phase 71 follow-up): repair the card-id collisions. $0, no AI.

Cause: rollout.abbr() makes a chapter's id prefix from its initials, so neet-bio-12-ecosystem / neet-bio-12-evolution both became
wc-bio12-e-v3-NNN and jee-math-11-sets / jee-math-11-statistics both wc-math11-s-v3-NNN. importer.import_cards upserts by id, so
the later chapter's import silently took over the earlier one's ids (Evolution 23:12 over Ecosystem 07:56; Statistics 10:49 over
Sets 10:33) - and, since $set never removes keys, the owner cards kept the victim's leftover fields (e.g. Ecosystem formulas on
Evolution cards) and hides that were judged on the victim's content.

Repair (from the saved chapter outputs in memory/product/phase62, nothing re-generated):
 1. owner cleanup: a field the victim card had but the owner card doesn't, still holding the victim's value -> removed;
    a hide whose dedup record was about the victim's title -> undone.
 2. victim restore: every victim card whose id is now another chapter's -> re-imported under the collision-free prefix
    (eco / set) through the normal importer (same checks); the victim's own dedup hides re-applied (alias ids mapped).
Usage: python -m features.witcards.engine.idfix71 [--apply]"""
import json
import sys
from datetime import datetime, timezone

from .core import db

P62 = "/app/memory/product/phase62"
PAIRS = [  # victim (overwritten), owner (now holds the ids), old prefix, new victim prefix
    ("neet-bio-12-ecosystem", "neet-bio-12-evolution", "wc-bio12-e-", "wc-bio12-eco-"),
    ("jee-math-11-sets", "jee-math-11-statistics", "wc-math11-s-", "wc-math11-set-"),
]
DERIVED = {"formula": ("formula_svg", "glyphs")}  # removing a field also removes what the importer derived from it
HISTORY = {"text_history", "figure_history", "relabel_history", "figure_prev", "example_prev", "numfix_prev", "refig_tried", "updated_at"}


def _records() -> list[dict]:
    """Every dedup / retire record of iteration 99 (id + title + alias), wherever it sits in the files."""
    out = []

    def walk(x):
        if isinstance(x, dict):
            if "id" in x and ("title" in x or "alias_of" in x):
                out.append(x)
            for v in x.values():
                walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    for f in ("dedupall99.json", "dedupcheck99b.json"):
        try:
            walk(json.load(open(f"{P62}/{f}")))
        except FileNotFoundError:
            pass
    return out


def _cards(ch: str) -> dict:
    return {c["id"]: c for c in json.load(open(f"{P62}/{ch}.json"))["cards"]}


def plan(victim: str, owner: str, old: str, new: str) -> dict:
    W = db()["witcards"]
    vc, oc = _cards(victim), _cards(owner)
    recs = _records()
    rec_titles = {}
    for r in recs:
        rec_titles.setdefault(r["id"], set()).add((r.get("title") or "").strip())
    owner_fix, unhide, restore = [], [], []
    for d in W.find({"id": {"$in": list(vc)}, "chapter_id": owner}, {"_id": 0}):
        v, o = vc[d["id"]], oc.get(d["id"], {})
        unset = [k for k in v if k not in o and k in d and d[k] == v[k] and k not in HISTORY]
        mine = (o.get("title") or d.get("title", "")).strip()
        if not d.get("hidden") and d["id"] in rec_titles and mine not in rec_titles[d["id"]]:  # visible, but carrying the victim's alias
            unset += [k for k in ("alias_of", "hidden_reason") if k in d]
        if unset:
            owner_fix.append({"id": d["id"], "unset": unset})
        if d.get("hidden") and d["id"] in rec_titles and (o.get("title") or d.get("title", "")).strip() not in rec_titles[d["id"]]:
            unhide.append({"id": d["id"], "title": d["title"], "hidden_reason": d.get("hidden_reason", "")[:120]})
    taken = {d["id"] for d in W.find({"id": {"$in": list(vc)}, "chapter_id": {"$ne": victim}}, {"id": 1})}
    remap = {i: new + i[len(old):] for i in taken}
    for i in sorted(taken):
        c = json.loads(json.dumps(vc[i]))
        c["id"] = remap[i]
        c["aliases"] = [remap.get(a, a) for a in c.get("aliases") or [] if a not in taken]
        hide = next((r for r in recs if r["id"] == i and (r.get("title") or "").strip() == vc[i]["title"].strip()), None)
        restore.append({"card": c, "hide": hide and {"alias_of": remap.get(hide.get("alias_of"), hide.get("alias_of")),
                                                      "reason": f"iteration-99 dedup (restored with Ecosystem/Sets ids): same main fact as {remap.get(hide.get('alias_of'), hide.get('alias_of'))}"}})
    return {"victim": victim, "owner": owner, "owner_fix": owner_fix, "unhide": unhide, "restore": restore}


def apply(p: dict) -> dict:
    from ..importer import card_format, import_cards
    W, now = db()["witcards"], datetime.now(timezone.utc).isoformat()
    for f in p["owner_fix"]:
        keys = set(f["unset"]) | {x for k in f["unset"] for x in DERIVED.get(k, ())}
        W.update_one({"id": f["id"]}, {"$unset": {k: "" for k in keys}, "$push": {"text_history": {
            "at": now, "event": f"idfix71: removed {sorted(keys)} left by the {p['victim']} card that once had this id"}}})
        d = W.find_one({"id": f["id"]}, {"_id": 0})
        W.update_one({"id": f["id"]}, {"$set": {"format": card_format(d)}})
    for u in p["unhide"]:
        W.update_one({"id": u["id"]}, {"$unset": {"hidden": "", "hidden_reason": "", "alias_of": ""}, "$push": {"text_history": {
            "at": now, "event": f"idfix71: un-hidden - the hide was judged on the {p['victim']} card that once had this id ({u['hidden_reason'][:80]})"}}})
    res = import_cards(db(), [r["card"] for r in p["restore"]])
    hidden = 0
    for r in p["restore"]:
        if r["hide"] and r["hide"]["alias_of"]:
            hidden += W.update_one({"id": r["card"]["id"]}, {"$set": {"hidden": True, "alias_of": r["hide"]["alias_of"], "hidden_reason": r["hide"]["reason"]}}).modified_count
    with open("/app/backend/data/count_drop_reasons.jsonl", "a") as f:  # the live-count gate: this change is explained
        f.write(json.dumps({"at": now, "chapter": p["owner"], "reason": f"idfix71: {len(p['unhide'])} un-hidden, {len(p['owner_fix'])} cleaned"}) + "\n")
    return {"imported": res["imported"], "failures": res["failures"][:5], "n_fail": len(res["failures"]), "re_hidden": hidden}


if __name__ == "__main__":
    go = "--apply" in sys.argv
    for pair in PAIRS:
        p = plan(*pair)
        print(f"IDFIX {p['victim']} <- {p['owner']}: owner fields to clean {len(p['owner_fix'])}, owner un-hide {len(p['unhide'])}, "
              f"victim restore {len(p['restore'])} (of which hidden by own dedup {sum(1 for r in p['restore'] if r['hide'])})")
        print("  clean e.g.", p["owner_fix"][:3])
        print("  unhide", [(u["id"][-3:], u["title"][:30]) for u in p["unhide"]])
        if go:
            print("  APPLIED", apply(p))
