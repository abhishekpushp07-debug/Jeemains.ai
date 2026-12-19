"""Root (iteration 99): whole-chapter ALL-PAIRS dedup (old vs old too - the depth dedup only compared new cards with old ones).
Free stage: TF-IDF over title + gist + core, plus shared entity / number / acronym matching -> candidate pairs.
Paid stage: one cheap yes/no per batch of candidate pairs ("same main fact?"), hard cap $0.03 per chapter, checked before the first call.
Each confirmed cluster keeps its strongest card (Asked-in link, real figure, fuller text, older); the rest become aliases (stars and links
survive through alias_to)."""
import json
import os
import re
import sys

from . import unique_gate as U
from .approvals import check
from .core import Run, db

OUT = "/app/memory/product/phase62/dedupall99.json"
CAP = 0.03
BUCKET_OVERRIDE = {"jee-chem-12-principles-related-to-practical-chemistry": "chemistry"}  # root: approved from the chemistry bucket
COS = 0.30      # TF-IDF candidate floor
ACR_COS = 0.12  # a shared acronym / key term in both titles needs only this much overlap
MAXC = 200      # candidate pairs per chapter (10 calls x 20 pairs) - the $0.03 cap stops earlier if needed
ACR = re.compile(r"\b[A-Z][A-Z0-9-]{1,7}\b")
FIG_RANK = {"owned": 3, "kit": 3, "diagram": 3, "free": 2, "ai": 1}


def _text(c):
    return " ".join(str(c.get(f) or "") for f in ("title", "gist", "core"))


def _acr(c):
    return {a for a in ACR.findall(f"{c['title']} {c.get('gist', '')}") if a not in {"NCERT", "NEET", "JEE", "DNA", "RNA", "I", "II", "A", "B"}}


def _strength(c):
    f = c.get("figure") or {}
    return (bool(c.get("asked_in")), FIG_RANK.get(f.get("kind"), 0) + (0 if f.get("family") == "cardface" else 1),
            len(str(c.get("core") or "")) // 150, -int(re.sub(r"\D", "", c["id"][-3:]) or 0))


def candidates(cards):
    vec = U._vecs({c["id"]: _text(c) for c in cards})
    out = []
    for i, a in enumerate(cards):
        fa, aa = U.facts(a), _acr(a)
        for b in cards[i + 1:]:
            s = U._cos(vec[a["id"]], vec[b["id"]])
            shared = fa & U.facts(b)
            acr = aa & _acr(b)
            if s >= COS or (acr and s >= ACR_COS) or (shared and s >= U.FACT_T * 0.8 and U.same_entity(a["title"], b["title"], b.get("gist", ""))):
                out.append((s + (0.2 if acr else 0), a, b))
    out.sort(key=lambda x: -x[0])
    return out[:MAXC]


def run(ch: str, apply: bool) -> dict:
    W = db()["witcards"]
    cards = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}},
                        {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "example": 1, "asked_in": 1, "figure": 1, "ncert": 1}))
    cand = candidates(cards)
    res = {"chapter": ch, "cards": len(cards), "candidates": len(cand), "confirmed": 0, "retired": [], "spent": 0.0}
    if not cand:
        return res
    bucket = "biology-depth" if ch.startswith("neet-bio") else BUCKET_OVERRIDE.get(ch, "repass")
    name = f"dedupall-{ch}"
    check(name, bucket, CAP)  # root: the approval is checked before the first paid call
    run_ = Run(name, CAP, bucket=bucket)
    same = []
    for j in range(0, len(cand), 20):
        part = cand[j:j + 20]
        if run_.spent() + 0.004 > CAP:
            res["stopped_at_cap"] = True
            break
        txt = "\n".join(f"{q}) A: {a['title']}: {a.get('gist', '')} | {str(a.get('core', ''))[:220]}\n   B: {b['title']}: {b.get('gist', '')} | "
                        f"{str(b.get('core', ''))[:220]}" for q, (_, a, b) in enumerate(part))
        try:
            raw = str(run_.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                              "Each pair is two revision cards from the same chapter. Answer y only if B teaches the SAME main fact as A "
                              "(a student learns nothing new from the second card); n if B's main fact is different, even if the topic is "
                              "shared.\n" + txt + '\nReply {"s": "0:y 1:n ..."}', est=0.004,
                              params={"max_tokens": 1500, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
        except Exception as e:  # the cap or a key failure: stop this chapter, keep what is decided
            res["stopped"] = type(e).__name__
            break
        got = dict(re.findall(r"(\d+):([yn])", raw))
        same += [(a, b) for q, (_, a, b) in enumerate(part) if got.get(str(q)) == "y"]
    res["confirmed"], res["spent"] = len(same), round(run_.spent(), 4)
    # no chaining (root's IUT/ZIFT lesson): a card is retired only when the model confirmed it DIRECTLY against its keeper
    byid = {c["id"]: c for c in cards}
    nb = {}
    for a, b in same:
        nb.setdefault(a["id"], set()).add(b["id"])
        nb.setdefault(b["id"], set()).add(a["id"])
    gone, kept = set(), set()
    for k in sorted(nb, key=lambda i: _strength(byid[i]), reverse=True):
        if k in gone:
            continue
        kept.add(k)
        for x in sorted(nb[k] - gone - kept):
            gone.add(x)
            c, keep = byid[x], byid[k]
            res["retired"].append({"id": x, "title": c["title"], "alias_of": k, "kept": keep["title"]})
            if apply:
                W.update_one({"id": x}, {"$set": {"hidden": True, "alias_of": k,
                                                   "hidden_reason": f"iteration-99 all-pairs dedup: same main fact as {k}"}})
                U.alias_to(k, x)
                _repoint(W, x, k)
    allr = json.load(open(OUT)) if os.path.exists(OUT) else {}
    allr[ch] = res
    json.dump(allr, open(OUT, "w"), indent=1, default=str)
    return res


def _repoint(W, old: str, new: str):
    """Cards already aliased to `old` follow it to `new`, so every alias still resolves to a LIVE card."""
    for d in W.find({"alias_of": old}, {"id": 1}):
        W.update_one({"id": d["id"]}, {"$set": {"alias_of": new}})
        U.alias_to(new, d["id"])


def undo(ch: str) -> int:
    """Restores this pass's retirements in a chapter (the keeper's alias list loses them again)."""
    W, n = db()["witcards"], 0
    for c in W.find({"chapter_id": ch, "hidden": True, "hidden_reason": {"$regex": "^iteration-99 all-pairs dedup"}}, {"id": 1, "alias_of": 1}):
        W.update_one({"id": c["alias_of"]}, {"$pull": {"aliases": c["id"]}})
        W.update_one({"id": c["id"]}, {"$set": {"hidden": False}, "$unset": {"alias_of": "", "hidden_reason": ""}})
        n += 1
    return n


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("dedupall99")
    apply = "--apply" in sys.argv
    chs = [a for a in sys.argv[1:] if not a.startswith("--")]
    if chs == ["ALL"]:
        chs = sorted(db()["witcards"].distinct("chapter_id", {"hidden": {"$ne": True}}))
    done = json.load(open(OUT)) if os.path.exists(OUT) and "--resume" in sys.argv else {}
    for ch in chs:
        if ch in done:
            continue
        r = run(ch, apply)
        print("DEDUPALL", json.dumps({k: (len(v) if k == "retired" else v) for k, v in r.items()}), flush=True)
        for p in r["retired"]:
            print("    ", p["id"][-10:], p["title"][:48], "->", p["alias_of"][-10:], p["kept"][:48], flush=True)
