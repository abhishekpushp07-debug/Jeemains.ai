"""Root (iteration 99, third decision): the MIDDLE dedup rule - a card is a duplicate if its MAIN fact (title + gist) is the same as
the keeper's, even if it adds a minor detail. Over the 318 cards the lenient re-check restored:
  free pass   - TF-IDF (title + gist, chapter IDF) >= 0.60 AND the same key entity AND a shared number -> re-retired at $0
  strict pass - the middle band re-judged by Gemini 3.1 Pro with the strict main-fact prompt, $0.20 cap (chemistry), RH first,
                canary on the first call (core.Run)."""
import json
import re
import sys
from collections import Counter

from . import dedupall99 as D
from . import unique_gate as U
from .approvals import check
from .core import Run, db

NAME, BUCKET, CAP, PER = "mainfact99", "chemistry", 0.20, 40
OUT = "/app/memory/product/phase62/mainfact99.json"
FREE_T, BAND_T = 0.60, float(__import__("os").environ.get("MAINFACT_BAND", "0.20"))
NUMS = re.compile(r"\d+(?:\.\d+)?")


def _main(c):
    return f"{c.get('title', '')}. {c.get('gist', '')}"


def _retire(W, r, k, why):
    W.update_one({"id": r["id"]}, {"$set": {"hidden": True, "alias_of": k["id"], "hidden_reason": f"iteration-99 main-fact rule ({why}): same main fact as {k['id']}"},
                                   "$unset": {"dedup_recheck": ""}})
    U.alias_to(k["id"], r["id"])
    D._repoint(W, r["id"], k["id"])


def run(apply: bool) -> dict:
    W = db()["witcards"]
    restored = []
    for f in ("dedupcheck99.json", "dedupcheck99b.json"):
        restored += json.load(open(f"/app/memory/product/phase62/{f}"))["restored"]
    pairs, vec_by_ch = [], {}
    for x in restored:
        r = W.find_one({"id": x["id"], "hidden": {"$ne": True}, "dedup_protect": {"$exists": False}},
                       {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "chapter_id": 1})
        k = W.find_one({"id": x["was_alias_of"], "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1})
        if not r or not k:  # already re-retired (root-named) or the keeper itself is gone
            continue
        ch = r["chapter_id"]
        if ch not in vec_by_ch:  # chapter-wide IDF so common chapter words weigh little
            live = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1}))
            vec_by_ch[ch] = U._vecs({c["id"]: _main(c) for c in live})
        v = vec_by_ch[ch]
        s = U._cos(v[r["id"]], v[k["id"]]) if r["id"] in v and k["id"] in v else 0.0
        pairs.append((s, r, k))
    res = {"restored_live": len(pairs), "free": [], "strict_same": [], "strict_distinct": 0, "below_band": 0, "unanswered": 0}
    band = []
    for s, r, k in pairs:
        ent = U.same_entity(r["title"], k["title"], k.get("gist", ""))
        num = set(NUMS.findall(_main(r))) & set(NUMS.findall(_main(k)))
        if s >= FREE_T and ent and num:
            res["free"].append((r["id"], k["id"], round(s, 2)))
            if apply:
                _retire(W, r, k, f"free, TF-IDF {s:.2f} + entity + number")
        elif s >= BAND_T:
            band.append((s, r, k))
        else:
            res["below_band"] += 1
    band.sort(key=lambda p: (p[1]["chapter_id"] != "neet-bio-12-reproductive-health", -p[0]))  # root: RH first
    check(NAME, BUCKET, CAP)
    run_ = Run(NAME, CAP, bucket=BUCKET)
    for j in range(0, len(band), PER):
        part = band[j:j + PER]
        txt = "\n".join(f"{q}) KEEPER: {_main(k)}\n   CARD: {_main(r)}" for q, (_, r, k) in enumerate(part))
        try:
            raw = str(run_.ai("text", "gemini", "gemini-3.1-pro-preview", "Reply with JSON only.",
                              "Each pair is two exam revision cards from the same chapter. Judge ONLY the MAIN fact - the card's title and "
                              "gist. Answer s (same) if CARD's main fact is the same as KEEPER's, even if CARD adds a minor detail, example or "
                              "rewording. Answer d (distinct) only if CARD's main fact is a different fact, case, process, formula or "
                              "technique.\n" + txt + '\nReply {"v": "0:s 1:d ..."}', est=0.02,
                              params={"max_tokens": 4000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
        except Exception as e:  # noqa: BLE001 - the cap: stop, keep what is decided (SystemExit from the canary is not caught)
            res["stopped"] = type(e).__name__
            res["unanswered"] += sum(len(band[i:i + PER]) for i in range(j, len(band), PER))
            break
        got = dict(re.findall(r"(\d+):([sd])", raw))
        for q, (s, r, k) in enumerate(part):
            v = got.get(str(q))
            if v == "s":
                res["strict_same"].append((r["id"], k["id"], round(s, 2)))
                if apply:
                    _retire(W, r, k, "strict main-fact re-judge, Gemini 3.1 Pro")
            elif v == "d":
                res["strict_distinct"] += 1
            else:
                res["unanswered"] += 1
    res["band"] = len(band)
    res["spent"] = round(run_.spent(), 4)
    res["per_chapter"] = dict(Counter(W.find_one({"id": i}, {"chapter_id": 1})["chapter_id"] for i, _, _ in res["free"] + res["strict_same"]))
    json.dump(res, open(OUT, "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview(NAME)
    r = run("--apply" in sys.argv)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in r.items() if k != "per_chapter"}))
    print(json.dumps(r["per_chapter"]))
    print("RH:", [p for p in r["free"] + r["strict_same"] if "rh-v3-0" in p[0]][:12])
