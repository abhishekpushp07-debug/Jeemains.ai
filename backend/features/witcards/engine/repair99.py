"""Root (iteration 99, decision a): a capped rewrite ($0.15, repass) of the examples the textgate99 split-decimal / bracket gates hold.
Only the card's own numbers may appear; the result is re-gated; anything still broken drops its example (the card stays)."""
import json
import re
import sys
from datetime import datetime, timezone

from . import textgate99 as TG
from .approvals import check
from .core import Run, db

NAME, BUCKET, CAP = "repair99", "repass", 0.15
NUM = re.compile(r"\d+(?:\.\d+)?")
OLD = {}


def _nums(t):
    return set(NUM.findall(re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁻]", lambda m: str("⁰¹²³⁴⁵⁶⁷⁸⁹".find(m.group(0))) if m.group(0) != "⁻" else "-", t)))


def run(apply: bool) -> dict:
    W = db()["witcards"]
    flagged = {i: g for i, g in TG.scan().items() if ("split_decimal" in g or "paren" in g)}
    if "--dropped" in sys.argv:  # re-repair the examples the first (token-starved) run dropped, from their saved old text
        for c in W.find({"example": None, "text_history.event": {"$regex": "^iteration-99 repair (failed|cap reached)"}}, {"id": 1, "text_history": 1}):
            old = [h for h in c["text_history"] if re.match(r"iteration-99 repair (failed|cap reached)", h.get("event", ""))][-1]["old"]
            OLD[c["id"]] = old  # in memory only: a broken example never goes live again, even if the cap stops the run
            flagged[c["id"]] = {"paren": ["example"]}
    from .core import BUCKETS, CapReached
    left = round(BUCKETS["repass"] - sum((x.get("usd") or 0) for x in db()["wc_spend"].find(
        {"bucket": "repass", "kind": {"$nin": ["reservation", "owner-reservation"]}}, {"usd": 1})), 4)
    lanes = [("repair99b", "repass", min(CAP, max(left, 0)))]
    lanes.append(("repair99c", "physics", round(CAP - lanes[0][2], 4)))  # root: repass remainder first, the rest from physics
    for nm, b, cp in lanes:
        check(nm, b, 0.15)
    runs = [Run(nm, cp, bucket=b) for nm, b, cp in lanes if cp > 0.004]

    class _Two:  # one run until its cap, then the next - total never above $0.15
        def ai(self, *a, **k):
            while runs:
                try:
                    return runs[0].ai(*a, **k)
                except CapReached:
                    if len(runs) == 1:
                        raise
                    runs.pop(0)
            raise CapReached("no run left")

        def spent(self):
            return sum(r.spent() for r in runs_all)
    runs_all = list(runs)
    run_ = _Two()
    res = {"flagged": len(flagged), "fixed": [], "dropped": [], "other_field": []}
    for i, g in flagged.items():
        c = W.find_one({"id": i}, {"_id": 0})
        fields = sorted(set(g.get("split_decimal", []) + g.get("paren", [])) - {"figure"})
        for f in fields:
            old = OLD.get(i) if f == "example" and i in OLD else str(c.get(f) or "")
            if f != "example":
                res["other_field"].append((i, f))
            card = " ".join(str(c.get(x) or "") for x in ("title", "gist", "core", "shortcut"))
            try:
                raw = str(run_.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                                  "This exam-card text was corrupted by an automated edit: brackets lost, a decimal split ('3.33. 67'), "
                                  "a stray fragment. Repair ONLY the corruption so the worked arithmetic reads correctly. Use only "
                                  "numbers that already appear in the text or the card below; do not add facts; keep it the same "
                                  f"length.\nCARD: {card[:900]}\nTEXT ({f}): {old}\n" + 'Reply {"text": "..."}', est=0.003,
                                  params={"max_tokens": 6000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))  # thinking counts against max_tokens
            except Exception as e:  # the cap: stop
                res["stopped"] = type(e).__name__
                break
            try:
                new = json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip()))["text"]
            except Exception:  # a truncated / malformed reply is a failed repair, never a partial text
                new = ""
            extra = _nums(new) - _nums(old + " " + card)
            ok = new and not extra and not TG.check({**c, f: new}).get("split_decimal") and f not in TG.check({**c, f: new}).get("paren", [])
            if ok:
                res["fixed"].append((i, f))
                if apply:
                    W.update_one({"id": i}, {"$set": {f: new, "updated_at": datetime.now(timezone.utc).isoformat()},
                                             "$push": {"text_history": {"event": "iteration-99 capped repair", "old": old}}})
            elif f == "example":
                res["dropped"].append((i, sorted(extra)[:4]))
                if apply:
                    W.update_one({"id": i}, {"$set": {"example": None, "updated_at": datetime.now(timezone.utc).isoformat()},
                                             "$push": {"text_history": {"event": "iteration-99 repair failed: example dropped", "old": old}}})
        if res.get("stopped"):
            break
    res["spent"] = round(run_.spent(), 4)
    json.dump(res, open("/app/memory/product/phase62/repair99.json", "w"), indent=1, default=str)
    return res


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview(NAME)
    r = run("--apply" in sys.argv)
    print(json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in r.items()}))
    print("left in a non-example field:", r["other_field"][:10])
