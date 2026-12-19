"""Root (iteration 98): cards drafted while a chapter's NCERT sections were mis-split (the contents box taken as headings) carry the
wrong section label and subtopic. Each live card is matched ($0, TF-IDF) against the CORRECTED section texts; it moves only when
another section clearly fits better (score >= MARGIN x its current section's). Old values are kept in relabel_history."""
import math
import re
import sys
from collections import Counter
from datetime import datetime, timezone

from .core import Run, db
from .factplan import _toks

MARGIN = 1.25


def _vecs(docs: dict) -> dict:
    df, n = Counter(w for v in docs.values() for w in set(v)), len(docs)
    out = {}
    for k, v in docs.items():
        x = {w: (1 + math.log(c)) * math.log((n + 1) / (df[w] + 0.5)) for w, c in v.items()}
        nm = math.sqrt(sum(a * a for a in x.values())) or 1.0
        out[k] = {w: a / nm for w, a in x.items()}
    return out


def relabel(ch: str, apply: bool) -> dict:
    from ..importer import chapter_index
    from . import text2 as T
    meta = chapter_index()[ch]
    book = "NCERT Biology " + ("XI" if "-11-" in ch else "XII")
    subs = {str(s["section"]): s for s in meta["subtopics"] if s.get("section")}
    secs = {k: v for k, v in T.ncert_sections(Run("relabel98", 0), ch).items() if k in subs}
    W = db()["witcards"]
    cards = list(W.find({"chapter_id": ch, "hidden": {"$ne": True}}, {"_id": 0, "id": 1, "title": 1, "gist": 1, "core": 1, "ncert": 1, "subtopic_id": 1}))
    docs = {("s", k): Counter(_toks(v)) for k, v in secs.items()}
    docs.update({("c", c["id"]): Counter(_toks(f"{c['title']} {c['title']} {c.get('gist', '')} {c.get('core', '')}")) for c in cards})
    vec = _vecs(docs)
    moved, renamed, before, after = [], [], Counter(), Counter()
    for c in cards:
        cur = (re.search(r", (\d+\.\d+) ", c.get("ncert") or "") or [None, None])[1]
        sc = {k: sum(a * vec[("s", k)].get(w, 0.0) for w, a in vec[("c", c["id"])].items()) for k in secs}
        best = max(sc, key=sc.get)
        before[cur] += 1
        if best != cur and sc[best] >= MARGIN * sc.get(cur, 0.0):
            s = subs[best]
            moved.append((c["id"], cur, best, c["title"][:60]))
            after[best] += 1
            if apply:
                W.update_one({"id": c["id"]}, {"$set": {"ncert": f"{book}, {best} {s['name']}", "subtopic_id": s["id"]},
                                               "$push": {"relabel_history": {"at": datetime.now(timezone.utc).isoformat(), "ncert": c.get("ncert"),
                                                                             "subtopic_id": c.get("subtopic_id"), "why": "iteration-98 section split fix"}}})
        else:
            after[cur] += 1
            canon = f"{book}, {cur} {subs[cur]['name']}" if cur in subs else None
            if canon and c.get("ncert") != canon:  # same section, stale heading name (syllabus renamed to the book's own)
                renamed.append(c["id"])
                if apply:
                    W.update_one({"id": c["id"]}, {"$set": {"ncert": canon, "subtopic_id": subs[cur]["id"]}})
    return {"chapter": ch, "cards": len(cards), "moved": len(moved), "renamed": len(renamed), "before": dict(before), "after": dict(after), "sample": moved[:6]}


if __name__ == "__main__":
    for ch in sys.argv[1:]:
        if ch.startswith("--"):
            continue
        print(relabel(ch, "--apply" in sys.argv), flush=True)
