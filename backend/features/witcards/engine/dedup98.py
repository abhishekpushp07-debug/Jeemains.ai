"""Root (iteration 98): $0 fact-level dedup INSIDE an over-covered NCERT section (Waves 14.7, Work-Energy 5.11, Motion in a Plane 3.6).
A pair is a restatement at TF-IDF >= unique_gate.THRESH, or >= FACT_T when both cards share a key fact (entity / number) AND name the
same entity. The newer card is retired as an alias of the older one (stars and links survive); distinct cards stay."""
import sys
from datetime import datetime, timezone

from . import unique_gate as U
from .core import db


def run(ch: str, sec: str, apply: bool) -> dict:
    W = db()["witcards"]
    cards = sorted(W.find({"chapter_id": ch, "hidden": {"$ne": True}, "ncert": {"$regex": f", {sec.replace('.', '[.]')} "}},
                          {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "example": 1, "created_at": 1}),
                   key=lambda c: (str(c.get("created_at") or ""), c["id"]))
    vec = U._vecs({c["id"]: " ".join(str(c.get(f) or "") for f in ("title", "gist", "core", "example")) for c in cards})
    gone, pairs = set(), []
    for i, a in enumerate(cards):
        if a["id"] in gone:
            continue
        for b in cards[i + 1:]:
            if b["id"] in gone:
                continue
            s = U._cos(vec[a["id"]], vec[b["id"]])
            shared = U.facts(a) & U.facts(b)
            if s >= U.THRESH or (s >= U.FACT_T and shared and U.same_entity(a["title"], b["title"], b.get("gist", ""))):
                gone.add(b["id"])
                pairs.append({"retired": b["id"], "title": b["title"], "alias_of": a["id"], "kept_title": a["title"], "cos": round(s, 2),
                              "shared": sorted(shared)[:4]})
                if apply:
                    W.update_one({"id": b["id"]}, {"$set": {"hidden": True, "alias_of": a["id"],
                                                            "hidden_reason": f"iteration-98 in-section dedup: restates {a['id']} (cos {s:.2f})"}})
                    U.alias_to(a["id"], b["id"])
    return {"chapter": ch, "section": sec, "cards": len(cards), "retired": pairs, "at": datetime.now(timezone.utc).isoformat()}


if __name__ == "__main__":
    import json
    for arg in sys.argv[1:]:
        if arg.startswith("--"):
            continue
        ch, sec = arg.split("@")
        r = run(ch, sec, "--apply" in sys.argv)
        print(json.dumps({"chapter": ch, "section": sec, "cards": r["cards"], "retire": len(r["retired"])}))
        for p in r["retired"]:
            print("   ", p["retired"][-7:], p["title"][:44], "->", p["alias_of"][-7:], p["kept_title"][:44], p["cos"], p["shared"])
