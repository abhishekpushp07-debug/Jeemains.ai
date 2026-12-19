"""Root (iteration 95): every flow / cycle step after the header box is a whole clause (finite verb, or = / → / a relation).
Failing steps are rewritten by a small model from the card's OWN core / example text only (reserve, hard cap $0.15), re-gated;
anything still failing becomes a title + gist box (else the title alone)."""
import json
import re
import sys
from collections import Counter, defaultdict

from . import content_audit as A
from . import fallbacks
from .core import CapReached, Run, db
from .gold import _balanced, fragment, scripts

CAP = float(next((a.split("=")[1] for a in sys.argv if a.startswith("--cap=")), "0.15"))
SYS = ("You repair the text boxes of a revision-card diagram for JEE/NEET students. Reply with JSON only. Each repaired box is ONE whole "
       "short clause (a subject and a finite verb, 4-9 words, at most 60 characters), true to the card, using ONLY facts and wording "
       "from the card text given. No LaTeX, no markdown, no 'Check', no ellipsis, never end on a preposition or article.")


def _words(t: str) -> set:
    return {w for w in re.findall(r"[a-z]{4,}", (t or "").lower())}


def ok_step(new: str, card: dict) -> bool:
    new = scripts(re.sub(r"\s+", " ", str(new or "")).strip().rstrip("."))
    if not (8 <= len(new) <= 60) or fragment(new) or not _balanced(new) or A.LATEXRES.search(new) or "…" in new:
        return False
    src = _words(" ".join(str(card.get(k) or "") for k in ("title", "gist", "core", "example", "formula")))
    w = _words(new)
    return not w or len(w & src) / len(w) >= 0.7  # only the card's own words / facts


def todo() -> list:
    W, out = db()["witcards"], []
    for d in W.find({"hidden": {"$ne": True}, "figure.spec.family": {"$in": ["flow", "cycle"]}}, {"_id": 0}):
        st = d["figure"]["spec"].get("steps") or []
        bad = [k for k in range(1, len(st)) if isinstance(st[k], str) and fragment(st[k])]
        if bad:
            out.append((d, bad))
    return out


def main() -> dict:
    W, n = db()["witcards"], Counter()
    items = todo()
    n["figures found"], n["steps found"] = len(items), sum(len(b) for _, b in items)
    run = Run("iter95-stepfix", cap=CAP, bucket="reserve")
    flat = [(d, k) for d, bad in items for k in bad]
    fixes: dict = defaultdict(dict)
    for i in range(0, len(flat), 20):
        batch = flat[i:i + 20]
        lines = [{"n": j, "title": d["title"], "header": d["figure"]["spec"]["steps"][0], "box": d["figure"]["spec"]["steps"][k],
                  "card": (str(d.get("core") or "")[:450] + " | " + str(d.get("example") or "")[:250])} for j, (d, k) in enumerate(batch)]
        prompt = ("Repair each 'box' into a whole short clause that keeps its meaning, using only the card text.\n"
                  + json.dumps(lines, ensure_ascii=False) + '\nReturn {"items": [{"n": 0, "box": "..."}, ...]}')
        try:
            r = run.ai("text", "gemini", "gemini-3-flash-preview", SYS, prompt, est=0.006)
        except CapReached:
            n["stopped at cap"] += 1
            break
        try:
            got = {int(x["n"]): x["box"] for x in json.loads(r[r.find("{"):r.rfind("}") + 1])["items"]}
        except Exception:
            got = {}
        for j, (d, k) in enumerate(batch):
            new = got.get(j)
            if new and ok_step(new, d):
                fixes[d["id"]][k] = scripts(re.sub(r"\s+", " ", new).strip().rstrip("."))
                n["steps rewritten"] += 1
            else:
                n["steps rejected"] += 1
    for d, bad in items:
        sp = dict(d["figure"]["spec"])
        f = fixes.get(d["id"], {})
        new = None
        if len(f) == len(bad):
            sp["steps"] = [f.get(k, s) for k, s in enumerate(sp["steps"])]
            fig = fallbacks.store_spec(sp, d["figure"].get("credit") or "Drawn by Wit Cards from the card")
            if fig and not A.figure_problems(dict(d, figure=fig)):
                new, tag = fig, "steps rewritten (whole clauses)"
        if not new:
            for cand in ({"family": "cardface", "title": scripts(d["title"]), "line": scripts(A._fit_gist(d))},
                         {"family": "cardface", "title": scripts(d["title"])}):
                if not cand.get("line", "x"):
                    continue
                fig = fallbacks.store_spec(cand, "Drawn by Wit Cards from the card")
                if fig and not A.figure_problems(dict(d, figure=fig)):
                    new, tag = fig, "title + gist box" if cand.get("line") else "title box"
                    break
        if new:
            W.update_one({"id": d["id"]}, {"$set": {"figure": new}, "$push": {"figure_history": {"event": "iteration-95: " + tag}}})
            n["figures: " + tag] += 1
        else:
            n["figures: no honest replacement (kept)"] += 1
    n["cost_usd"] = round(run.spent(), 4)
    return dict(n)


if __name__ == "__main__":
    r = main()
    json.dump(r, open("/app/memory/product/phase62/iter95_stepfix.json", "w"), indent=1)
    print("STEPFIX", r)
    sys.exit(0)
