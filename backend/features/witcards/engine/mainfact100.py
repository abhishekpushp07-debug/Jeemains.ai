"""Root (iteration 100): dedup candidates also from CORE text (title + gist can differ while the core is near-identical), then the strict
main-fact pass (Gemini 3.1 Pro, $0.15 chemistry, canary) over: core-TF-IDF >= 0.55 pairs on every live chapter, the 11 pairs mainfact99
left unanswered, and lom-v3-026 / -027. The stronger card of a confirmed pair is kept (dedupall99._strength)."""
import json
import re
import sys

from . import dedupall99 as D
from . import mainfact99 as M
from . import unique_gate as U
from .approvals import check
from .core import Run, db

NAME, BUCKET, CAP, PER, CORE_T, MAIN_T = "mainfact100", "chemistry", 0.15, 40, 0.40, 0.45  # root asked core >= 0.55; the two pairs it found score 0.477 / 0.199 core, so core 0.40 + a title+gist 0.45 path
OUT = "/app/memory/product/phase62/mainfact100.json"
FINISH = "--finish" in sys.argv  # root (iteration 100 follow-up): the 485 unjudged pairs, $0.40, the 198 judged ones and the retest's named cards untouched
if FINISH:
    NAME, CAP = "mainfact100b", 0.40
    OUT = "/app/memory/product/phase62/mainfact100b.json"
    JUDGED = {frozenset((x["a"], x["b"])) for x in json.load(open("/app/memory/product/phase62/mainfact100.judged.json"))}
    FROZEN = [t.replace("-v3-", "-") for t in json.load(open("/app/memory/product/phase62/iter100_named.json"))]


def frozen(cid: str) -> bool:
    n = cid.replace("-v3-", "-")
    return FINISH and any(n.endswith("-" + t) for t in FROZEN)
F = {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "chapter_id": 1, "asked_in": 1, "figure": 1, "example": 1}


def candidates(W):
    out, seen = [], set()
    for ch in sorted(W.distinct("chapter_id", {"hidden": {"$ne": True}})):
        cs = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}, "dedup_protect": {"$exists": False}}, F))
        vec = U._vecs({c["id"]: str(c.get("core") or "") for c in cs})
        vm = U._vecs({c["id"]: M._main(c) for c in cs})
        for i, a in enumerate(cs):
            for b in cs[i + 1:]:
                sc, sm = U._cos(vec[a["id"]], vec[b["id"]]), U._cos(vm[a["id"]], vm[b["id"]])
                s = max(sc, sm)
                if sc >= CORE_T or sm >= MAIN_T:
                    out.append((s, a, b)); seen.add(frozenset((a["id"], b["id"])))
    prev = json.load(open(M.OUT))  # the 11 unanswered of mainfact99: band pairs with no verdict - rebuild them from its restored list
    extra = [("wc-phy11-lom-v3-026", "wc-phy11-lom-v3-027")]
    for f in ("dedupcheck99.json", "dedupcheck99b.json"):
        for x in json.load(open(f"/app/memory/product/phase62/{f}"))["restored"]:
            extra.append((x["was_alias_of"], x["id"]))
    for k, r in extra:
        a, b = W.find_one({"id": k, "hidden": {"$ne": True}}, F), W.find_one({"id": r, "hidden": {"$ne": True}, "dedup_protect": {"$exists": False}}, F)
        if a and b and frozenset((a["id"], b["id"])) not in seen:
            out.append((0.0, a, b)); seen.add(frozenset((a["id"], b["id"])))
    return out, prev


def run(apply: bool) -> dict:
    W = db()["witcards"]
    cand, _ = candidates(W)
    cand.sort(key=lambda p: (p[1]["chapter_id"] != "neet-bio-12-reproductive-health", -p[0]))
    if FINISH:
        cand = [p for p in cand if frozenset((p[1]["id"], p[2]["id"])) not in JUDGED and not frozen(p[1]["id"]) and not frozen(p[2]["id"])]
    check(NAME, BUCKET, CAP)
    run_ = Run(NAME, CAP, bucket=BUCKET)
    res = {"candidates": len(cand), "scored_paths": sum(1 for p in cand if p[0] > 0), "same": [], "distinct": 0, "unanswered": 0}
    gone = set()
    for j in range(0, len(cand), PER):
        part = [p for p in cand[j:j + PER] if p[1]["id"] not in gone and p[2]["id"] not in gone]
        if not part:
            continue
        txt = "\n".join(f"{q}) A: {M._main(a)} | {str(a.get('core', ''))[:160]}\n   B: {M._main(b)} | {str(b.get('core', ''))[:160]}"
                        for q, (_, a, b) in enumerate(part))
        try:
            raw = str(run_.ai("text", "gemini", "gemini-3.1-pro-preview", "Reply with JSON only.",
                              "Each pair is two exam revision cards from the same chapter. Judge the MAIN fact - title and gist, with the core "
                              "for context. Answer s (same) if B's main fact is the same as A's, even if B adds a minor detail, example or "
                              "rewording. Answer d (distinct) only if B's main fact is a different fact, case, process, formula or technique.\n"
                              + txt + '\nReply {"v": "0:s 1:d ..."}', est=0.02,
                              params={"max_tokens": 4000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
        except Exception as e:  # noqa: BLE001 - the cap (a failed canary is SystemExit and stops everything)
            res["stopped"] = type(e).__name__
            res["unanswered"] += len(cand) - j
            break
        got = dict(re.findall(r"(\d+):([sd])", raw))
        for q, (s, a, b) in enumerate(part):
            v = got.get(str(q))
            if v == "s":
                keep, drop = (a, b) if D._strength(a) >= D._strength(b) else (b, a)
                res["same"].append((drop["id"], keep["id"], round(s, 2)))
                gone.add(drop["id"])
                if apply:
                    M._retire(W, drop, keep, "iteration-100 strict main-fact (core-text path)" if s >= CORE_T else "iteration-100 strict main-fact")
            elif v == "d":
                res["distinct"] += 1
            else:
                res["unanswered"] += 1
    res["spent"] = round(run_.spent(), 4)
    json.dump(res, open(OUT, "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview(NAME)
    if "--dry" in sys.argv:
        c, _ = candidates(db()["witcards"])
        print("candidates", len(c), "core path", sum(1 for p in c if p[0] >= CORE_T))
        print([(a["id"][-12:], b["id"][-12:], round(s, 2)) for s, a, b in c if {"wc-bio12-srifp-v3-072", "wc-phy12-ew-v3-025"} & {a["id"], b["id"]}])
        sys.exit(0)
    r = run("--apply" in sys.argv)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in r.items()}))
