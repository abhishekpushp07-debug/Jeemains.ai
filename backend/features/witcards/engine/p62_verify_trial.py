"""Phase 62 (root, b): verify thinking "low" vs "medium" on Motion in a Straight Line's 40 disputed cards, same inputs.
Ground truth = the arbitration verdicts (the 20 disputes the old arbitration never answered are arbitrated again with the
new short-JSON arbitration (a)). Low is adopted only if it flags every real error and has no more false disputes than medium.
    cd /app/backend && python -m features.witcards.engine.p62_verify_trial"""
import json

from . import gold as G
from . import rollout as R
from . import verify as V
from .core import Run
from .text2 import ncert_tags

CH = "jee-phy-11-motion-in-a-straight-line"
OUT = "/app/memory/product/phase62/verify_trial.json"


def disputed(vs):
    return [i for i, v in enumerate(vs) if not ((v.get("agree") is True and not v.get("issues")) or (v.get("agree") is False and not V.serious(v.get("issues"))))]


def main():
    p = R.run_chapter(CH, 1, 0.01, only_prep=True)
    saved = json.load(open(f"{G.OUT}.drafts.ckpt.json"))
    cards, log = saved["cards"], saved["log"]
    G.apply_overrides(cards, log)
    old = ncert_tags(p["secs"], G.BOOK)  # the inputs exactly as the medium verify saw them
    for c in cards:
        c["ncert"] = old[G.SEC[c["_sub"]]]
    run = Run(CH + "-verifytrial", cap=0.0001, bucket="physics")  # medium must come from the cache: any paid call stops here
    run.tag = "p62-verifytrial"
    V.EFFORT = None  # medium (THINKING_FILE): every batch is the cached production call
    med = []
    for k in range(0, len(cards), 6):
        med += V.verify(run, cards[k:k + 6])
    run.cap = run.spent() + 0.12
    D = disputed(med)
    known = {it["title"]: it.get("card_wrong") for it in json.load(open(G.OUT))["verify"]["items"] if "card_wrong" in it}
    todo = list(D)  # every dispute re-arbitrated with (a): numeric / physics / fact errors only, no hidden thinking
    truth = {}
    for k in range(0, len(todo), V.ARB_BATCH):  # (a) arbitration on the disputes the old one never answered
        part = todo[k:k + V.ARB_BATCH]
        got = V.arbitrate(run, [(cards[i], med[i]) for i in part])
        got = [V.arbitrate(run, [(cards[i], med[i])])[0] if a.get("card_wrong") is None else a for i, a in zip(part, got)]
        for i, a in zip(part, got):
            truth[i] = a.get("card_wrong")
    arb_usd = run.spent()
    V.EFFORT = "low"
    sub = [cards[i] for i in D]
    low = []
    for k in range(0, len(sub), 6):
        low += V.verify(run, sub[k:k + 6])
    low_flag = {D[j] for j in disputed(low)}
    real = {i for i in D if truth[i] is True}
    res = {"old_arbitration": {"card_wrong": sum(1 for i in D if known.get(cards[i]["title"]) is True),
                               "verifier_wrong": sum(1 for i in D if known.get(cards[i]["title"]) is False),
                               "no_reply": sum(1 for i in D if known.get(cards[i]["title"]) is None)},
           "disputes_medium": len(D), "real_errors": len(real), "verifier_wrong": sum(1 for i in D if truth[i] is False),
           "still_unresolved": sum(1 for i in D if truth[i] is None),
           "medium": {"caught": len(real), "false_disputes": len(D) - len(real)},
           "low": {"flagged": len(low_flag), "caught": len(real & low_flag), "missed": [cards[i]["title"] for i in real - low_flag],
                   "false_disputes": len(low_flag - real)},
           "usd": {"arbitration_a": round(arb_usd, 4), "low_verify": round(run.spent() - arb_usd, 4)}}
    res["adopt_low"] = res["low"]["caught"] == len(real) and res["low"]["false_disputes"] <= res["medium"]["false_disputes"]
    res["detail"] = [{"title": cards[i]["title"][:60], "truth": truth[i], "old": known.get(cards[i]["title"]), "low": i in low_flag,
                      "medium_issues": med[i].get("issues"), "low_issues": low[D.index(i)].get("issues")} for i in D]
    json.dump(res, open(OUT, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: v for k, v in res.items() if k != "detail"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
