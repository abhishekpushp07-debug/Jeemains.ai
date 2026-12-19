"""Root (iteration 100): NEET-plus grounding - each card's MAIN fact must be stated in its topic's pre-2023 / Lab Manual source text.
Gemini 3 Flash, $0.03 per topic (neet-plus bucket, canary). A failure retires as an alias of the nearest live card of the same topic."""
import json
import re
import sys

from . import neetplus as N
from . import unique_gate as U
from . import mainfact99 as M
from .approvals import check
from .core import Run, db

OUT = "/app/memory/product/phase62/npground100.json"


def topic_text(t) -> str:
    text = N.old_text(*t[1:4])
    if len(t) > 7 and t[7] and t[7].get("also"):
        text += "\n" + N.old_text(*t[7]["also"])
    return text


def run(apply: bool) -> dict:
    W = db()["witcards"]
    out = {}
    for t in N.TOPICS:
        sub = f"{t[0]}-{t[4]}"
        cards = list(W.find({"subtopic_id": sub, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1}))
        if not cards:
            continue
        src = topic_text(t)
        name = f"npground100-{t[4]}-{t[0][-30:]}"
        check(name, "neet-plus", 0.03)
        run_ = Run(name, 0.03, bucket="neet-plus")
        fails, answered = [], 0
        for j in range(0, len(cards), 25):
            part = cards[j:j + 25]
            lst = "\n".join(f"{q}) {c['title']}: {c.get('gist', '')}" for q, c in enumerate(part))
            try:
                raw = str(run_.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                                  "SOURCE (the only allowed source):\n" + src[:24000] + "\n\nFor each card, answer y if the card's MAIN fact (its "
                                  "title and gist) is stated in the SOURCE, n if the SOURCE does not state it (outside knowledge, an added "
                                  "number or claim).\n" + lst + '\nReply {"v": "0:y 1:n ..."}', est=0.004,
                                  params={"max_tokens": 3000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))
            except Exception as e:  # noqa: BLE001 - the cap
                out.setdefault(sub, {})["stopped"] = type(e).__name__
                break
            got = dict(re.findall(r"(\d+):([yn])", raw))
            answered += sum(1 for q in range(len(part)) if got.get(str(q)))
            fails += [part[q] for q in range(len(part)) if got.get(str(q)) == "n"]
        live = [c for c in cards if c["id"] not in {f["id"] for f in fails}]
        vec = U._vecs({c["id"]: M._main(c) for c in cards})
        ret = []
        for f in fails:
            near = max(live, key=lambda c: U._cos(vec[f["id"]], vec[c["id"]]), default=None)
            ret.append((f["id"], f["title"][:60], near["id"] if near else None))
            if apply:
                if near:
                    M._retire(W, f, near, "iteration-100 NEET-plus grounding: main fact not in the pre-2023 source")
                else:
                    W.update_one({"id": f["id"]}, {"$set": {"hidden": True, "hidden_reason": "iteration-100 NEET-plus grounding: not in the source"}})
        out[sub] = {**out.get(sub, {}), "cards": len(cards), "answered": answered, "retired": ret, "spent": round(run_.spent(), 4)}
        print("NPGROUND", sub[-40:], json.dumps({k: (len(v) if isinstance(v, list) else v) for k, v in out[sub].items()}), flush=True)
        for r in ret:
            print("    ", r, flush=True)
    json.dump(out, open(OUT, "w"), indent=1, default=str)
    return out


if __name__ == "__main__":
    from .supervised import require_preview
    require_preview("npground100")
    raise SystemExit("REFUSED: root (iteration 102) - the Flash grounding check gave false positives; it needs a stronger model and a "
                     "10-card manual calibration before it runs again")
    run("--apply" in sys.argv)
