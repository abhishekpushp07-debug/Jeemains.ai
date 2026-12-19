"""Root (iteration 99, decision b): a STRONGER second yes/no over every all-pairs dedup retirement (Gemini 3.1 Pro - cheaper than
Claude Sonnet 5.5), hard cap $0.25 from the chemistry breadth bucket. A pair it judges distinct is restored, and aliases re-pointed."""
import json
import re
import sys
from collections import Counter

from . import unique_gate as U
from .approvals import check
from .core import Run, db

NAME, BUCKET, CAP, PER = "dedupcheck99", "chemistry", 0.25, 40
OUT = "/app/memory/product/phase62/dedupcheck99.json"


def _short(c):
    return f"{c['title']}: {c.get('gist', '')} | {str(c.get('core', ''))[:120]}"


PROMPT = ("Each pair is two exam revision cards from the same chapter; B was retired as a duplicate of A. Answer d "
          "(distinct) if B teaches ANY main fact, case, condition, formula or application that A does not (e.g. "
          "variable-mass thrust vs the general F = dp/dt; one technique's threshold vs another technique), s (same) "
          "only if a student loses nothing by keeping A alone.\n")
PARAMS = {"max_tokens": 3000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}


def _ask(run_, part):
    txt = "\n".join(f"{q}) A: {_short(k)}\n   B: {_short(r)}" for q, (r, k) in enumerate(part))
    raw = str(run_.ai("text", "gemini", "gemini-3.1-pro-preview", "Reply with JSON only.", PROMPT + txt + '\nReply {"v": "0:s 1:d ..."}',
                      est=0.02, params=PARAMS))
    return dict(re.findall(r"(\d+):([sd])", raw))


def run(apply: bool) -> dict:
    W = db()["witcards"]
    first = json.load(open(OUT))
    restored_before = {x["id"]: x for x in first.get("restored", [])}
    rs = list(W.find({"hidden": True, "hidden_reason": {"$regex": "^iteration-99 all-pairs"}},
                     {"id": 1, "title": 1, "gist": 1, "core": 1, "alias_of": 1, "chapter_id": 1, "hidden_reason": 1}))
    rs += list(W.find({"id": {"$in": list(restored_before)}}, {"id": 1, "title": 1, "gist": 1, "core": 1, "chapter_id": 1}))
    rs.sort(key=lambda r: r["_id"])  # the first pass's (natural) order -> its batches -> its cached answers, at $0
    pairs = []
    for r in rs:
        kid = restored_before[r["id"]]["was_alias_of"] if r["id"] in restored_before else \
            (re.search(r"same main fact as (\S+)", r["hidden_reason"]).group(1) if re.search(r"same main fact as (\S+)", r["hidden_reason"]) else r["alias_of"])
        r.setdefault("alias_of", kid)
        k = W.find_one({"id": kid}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1})
        if k:
            pairs.append((r, k))
    verdict, cached = {}, Run(NAME, CAP, bucket=BUCKET)
    for j in range(0, len(pairs), PER):  # replay: only cache hits (the first run's cap is spent, so a miss stops here)
        try:
            got = _ask(cached, pairs[j:j + PER])
        except Exception:  # noqa: BLE001 - CapReached: this batch was never answered
            break
        for q, (r, k) in enumerate(pairs[j:j + PER]):
            if got.get(str(q)):
                verdict[r["id"]] = got[str(q)]
    todo = [p for p in pairs if p[0]["id"] not in verdict and p[0]["id"] not in restored_before]
    todo.sort(key=lambda p: (p[0]["chapter_id"] != "neet-bio-12-reproductive-health", p[0]["chapter_id"]))  # root: RH first
    check(NAME + "b", BUCKET, CAP)
    run_ = Run(NAME + "b", CAP, bucket=BUCKET)
    res = {"pairs": len(pairs), "replayed": len(verdict), "todo": len(todo), "restored": [], "kept": 0, "unanswered": 0}
    for j in range(0, len(todo), PER):
        try:
            got = _ask(run_, todo[j:j + PER])
        except Exception as e:  # noqa: BLE001 - the cap or a key failure: stop, keep what is decided
            res["stopped"] = type(e).__name__
            break
        for q, (r, k) in enumerate(todo[j:j + PER]):
            if got.get(str(q)):
                verdict[r["id"]] = got[str(q)]
    for r, k in todo:
        v = verdict.get(r["id"])
        if v is None:
            res["unanswered"] += 1
        elif v == "s":
            res["kept"] += 1
        else:
            res["restored"].append({"id": r["id"], "chapter": r["chapter_id"], "title": r["title"], "was_alias_of": r["alias_of"]})
            if apply:
                live = r["alias_of"]
                W.update_one({"id": live}, {"$pull": {"aliases": r["id"]}})
                W.update_one({"id": r["id"]}, {"$set": {"hidden": False, "dedup_recheck": "iteration-99: judged distinct by Gemini 3.1 Pro"},
                                               "$unset": {"alias_of": "", "hidden_reason": ""}})
    res["spent"] = round(run_.spent(), 4)
    res["per_chapter"] = dict(Counter(x["chapter"] for x in res["restored"]))
    json.dump(res, open(OUT.replace(".json", "b.json"), "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview(NAME + "b")
    r = run("--apply" in sys.argv)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in r.items() if k != "per_chapter"}))
    print(json.dumps(r["per_chapter"]))
    print([x["title"] for x in r["restored"] if "momentum" in x["title"].lower() or "thrust" in x["title"].lower()])
