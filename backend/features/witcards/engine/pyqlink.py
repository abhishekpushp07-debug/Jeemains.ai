"""Root (iteration 96): link Biology cards to the live NEET / AIPMT past-paper questions that test the same fact.

$0 first: TF-IDF (card title + gist + core vs question prompt + correct option + explanation) within the chapter, plus at least two
shared rare terms. Only those candidates go to one cheap yes/no model call per chapter. A yes stores
card.asked_in = [{"qid", "label"}] (the question's own source_label, e.g. 'NEET 2024'); nothing is invented.
Run: python3 -m features.witcards.engine.pyqlink [--apply] [--cap 0.30]"""
import ast
import json
import math
import re
import sys
from collections import Counter

from .core import Run, db
from .unique_gate import STOP

COS, TOP = 0.28, 3
PAST = {"source_label": {"$regex": r"NEET|AIPMT", "$options": "i"}}


def _q_text(q: dict) -> str:
    opts = q.get("options")
    if isinstance(opts, str):
        try:
            opts = ast.literal_eval(opts)
        except Exception:  # noqa: BLE001
            opts = []
    ans = ""
    try:
        ans = str((opts or [])[int(str(q.get("answer")).strip())])
    except Exception:  # noqa: BLE001
        pass
    return f"{q.get('prompt', '')} {ans} {q.get('explain', '')}"


GENERIC = set("role function structure process types type steps step stages stage method methods rule rules law laws example key "
              "basics basic introduction concept concepts nature definition".split())


def subject_ok(card: dict, q: dict) -> bool:
    """Iteration 97 (root): a link stands only when the question is ABOUT the card's subject - every significant word of the card's
    title entity (singular form) appears in the question's stem or its correct answer (mboi-054 -> 'peptidyl transferase' fails)."""
    from .unique_gate import entity
    ws = [w for w in entity(card.get("title")).split() if len(w) >= 4 and w not in GENERIC]
    if not ws:
        return False
    txt = " ".join(w.rstrip("s") for w in re.findall(r"[a-z0-9]+", _q_text(q).lower()))
    return all(f" {w} " in f" {txt} " or w in txt for w in ws)


def _toks(t: str) -> list:
    return [w for w in re.findall(r"[a-z]+", t.lower()) if w not in STOP and len(w) > 3]


def link(ch: str, run: Run | None, apply: bool) -> dict:
    W, C = db()["witcards"], db()["content_cards"]
    cards = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}, "not_in_neet": {"$ne": True}},  # root: no "Asked in" on off-syllabus cards
                        {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1}))
    qs = list(C.find({"wc.chapter_id": ch, "hidden": {"$ne": True}, **PAST}, {"_id": 0, "id": 1, "prompt": 1, "options": 1, "answer": 1, "explain": 1, "source_label": 1}))
    if not cards or not qs:
        return {"chapter": ch, "cards": len(cards), "questions": len(qs), "candidates": 0, "linked": 0}
    docs = {("c", c["id"]): Counter(_toks(f"{c['title']} {c.get('gist', '')} {c.get('core', '')}")) for c in cards}
    docs.update({("q", q["id"]): Counter(_toks(_q_text(q))) for q in qs})
    df, n = Counter(w for v in docs.values() for w in v), len(docs)
    idf = {w: math.log((n + 1) / (f + 1)) + 1 for w, f in df.items()}
    vec = {}
    for k, v in docs.items():
        x = {w: (1 + math.log(f)) * idf[w] for w, f in v.items()}
        nm = math.sqrt(sum(a * a for a in x.values())) or 1.0
        vec[k] = {w: a / nm for w, a in x.items()}
    rare = {w for w, f in df.items() if f <= max(3, n // 25)}
    cand = []
    for c in cards:
        cv = vec[("c", c["id"])]
        sc = []
        for q in qs:
            qv = vec[("q", q["id"])]
            s = sum(a * qv.get(w, 0.0) for w, a in cv.items())
            if s >= COS and len(set(cv) & set(qv) & rare) >= 2:
                sc.append((s, q))
        cand += [(c, q, s) for s, q in sorted(sc, key=lambda x: -x[0])[:TOP]]
    linked = {}
    if cand and run:
        for i0 in range(0, len(cand), 25):
            part = cand[i0:i0 + 25]
            txt = "\n".join(f"{i}) CARD: {c['title']}: {c.get('gist', '')}\n   QUESTION: {_q_text(q)[:420]}" for i, (c, q, s) in enumerate(part))
            r = str(run.ai("text", "gemini", "gemini-3-flash-preview", "Reply with JSON only.",
                               "For each pair, answer y only if answering the past-paper QUESTION needs exactly the fact the revision CARD "
                               "teaches; n if it is merely the same topic.\n" + txt + '\nReply {"s": "0:y 1:n ..."} for every index.',
                               est=0.003 + 0.0003 * len(part), params={"max_tokens": 6000, "extra_body": {"thinking_config": {"thinking_level": "low"}}}))  # iteration 103: thinking ate the output budget (canary: 5833/6000)
            got = dict(re.findall(r"(\d+):([yn])", r))  # read the pairs straight from the reply (a cut-off JSON still counts)
            for i, (c, q, s) in enumerate(part):
                if got.get(str(i)) == "y" and subject_ok(c, q):
                    linked.setdefault(c["id"], []).append({"qid": q["id"], "label": q["source_label"]})
    if apply:
        for cid, v in linked.items():
            W.update_one({"id": cid}, {"$set": {"asked_in": v}})
    return {"chapter": ch, "cards": len(cards), "questions": len(qs), "candidates": len(cand), "linked": len(linked),
            "sample": list(linked.items())[:3]}


if __name__ == "__main__":
    from .supervised import require
    require("pyqlink")  # root (iteration 96): lanes run only under the watchdog
    cap = float(sys.argv[sys.argv.index("--cap") + 1]) if "--cap" in sys.argv else 0.30
    from .approvals import check
    check("pyqlink", "repass", cap)
    run = Run("pyqlink", cap, bucket="repass")
    out = []
    for ch in sorted(db()["witcards"].distinct("chapter_id", {"chapter_id": {"$regex": "^neet-bio-"}, "hidden": {"$ne": True}})):
        r = link(ch, run, "--apply" in sys.argv)
        out.append(r)
        print("PYQ", json.dumps({k: v for k, v in r.items() if k != "sample"}), "spent", round(run.spent(), 4), flush=True)
    json.dump(out, open("/app/memory/product/phase62/pyqlink.json", "w"), indent=1, default=str)
    print("DONE linked", sum(r["linked"] for r in out), "of", sum(r["cards"] for r in out), "spent", round(run.spent(), 4), flush=True)
