"""Phase 60 re-pass (CTO approved, pilot cap $3.50): seed a free pool from curated Wikimedia Commons categories (searched
through api.wikimedia.org with `incategory:`; licence from the robots-allowed /wiki/File: page) plus rule-built topic
searches, then re-try every idea whose figure is AI against that pool with the same vision bar. An AI figure is replaced
only when a free one passes; nothing else changes.
    cd /app/backend && python -m features.witcards.engine.repass jee-phy-11-laws-of-motion --cap 3.5"""
import argparse
import json
import math
import re
from urllib.parse import quote

from . import figures as F
from .core import CapReached, Run, db
from .run import FIG_URL, main as publish

STOP = {"diagram", "diagrams", "with", "force", "forces", "showing", "shows", "physics", "file", "that", "this", "from", "into", "each",
        "arrow", "arrows", "labelled", "labeled", "simple", "image", "drawing", "vector", "vectors", "acting", "their", "same", "while"}
CATEGORIES = ["Free body diagrams", "Inclined planes", "Atwood machines", "Pulleys", "Friction", "Centripetal force", "Circular motion",
              "Collisions", "Momentum", "Newton's laws of motion", "Springs (mechanical)", "Tension (physics)"]


def search_files(run, q: str, n: int = 20) -> list[dict]:
    raw = run.fetch(f"https://api.wikimedia.org/core/v1/commons/search/page?q={quote(q)}&limit={n}")
    return [p for p in (json.loads(raw).get("pages", []) if raw else []) if p.get("key", "").startswith("File:")]


def pool(run) -> list[dict]:
    seen, out = set(), []
    queries = [f'incategory:"{c}"' for c in CATEGORIES] + [t + " diagram" for _, t in F.TOPICS]
    for q in queries:
        for p in search_files(run, q):
            if p["key"] in seen:
                continue
            seen.add(p["key"])
            c = F.commons_one(run, p)
            if c:
                c["seed"] = q
                out.append(c)
    return out


def main(chapter: str, cap: float):
    run = Run(chapter, cap)
    pl = pool(run)
    decisions = list(db()["wc_harvest"].find({"kind": "decision", "chapter": chapter}))
    groups = {}
    for f in sorted(__import__("glob").glob(f"/app/memory/product/phase60/runs/{chapter}-*.json")):
        groups.update(json.load(open(f))["groups"])
    tried = replaced = 0
    log = []
    # rank the pool by rare shared words (IDF), not by "diagram" / "force" that every title has
    toks = lambda t: {w for w in re.findall(r"[a-z]{4,}", t.lower().replace("_", " ")) if w not in STOP}
    docs = [toks(c["title"] + " " + c["seed"]) for c in pl]
    df = {}
    for d0 in docs:
        for w in d0:
            df[w] = df.get(w, 0) + 1
    idf = {w: math.log(len(pl) / n) for w, n in df.items()}
    # stage 2 candidates: the chapter's own free figures (harvest cache, step 1), described by the idea they were chosen for
    free_own = [{**d["value"], "small": FIG_URL + d["value"]["key"], "page": d["value"].get("source_url", ""), "title": groups.get(d.get("group"), {}).get("idea", ""),
                 "seed": d.get("group", "")} for d in decisions if d["value"].get("kind") == "free" and not d["value"].get("reused_from")]
    own_docs = [toks(c["title"]) for c in free_own]
    try:
        for d in decisions:
            fig, gid = d["value"], d.get("group")
            if fig.get("kind") != "ai" or gid not in groups:
                continue
            g = groups[gid]
            words = toks(g["idea"] + " " + g.get("query", ""))
            scored = sorted(((sum(idf.get(w, 0) for w in words & docs[i]), i) for i in range(len(pl))), reverse=True)
            cands = [pl[i] for s, i in scored[:4] if s >= 2.5]
            if not cands:
                log.append({"group": gid, "result": "no pool candidate"})
                continue
            tried += 1
            run.tag = gid
            c = F.pick(run, g["idea"], cands)  # the same vision bar as the first pass
            if not c and free_own:  # stage 2: a free figure this chapter already has, same vision bar
                sc = sorted(((sum(idf.get(w, 1.0) for w in words & own_docs[i]), i) for i in range(len(free_own))), reverse=True)
                own = [free_own[i] for s2, i in sc[:4] if s2 >= 2.0]
                o = F.pick(run, g["idea"], own) if own else None
                if o:
                    new = {k: o[k] for k in ("key", "kind", "source", "credit", "licence", "source_url", "bytes") if o.get(k)}
                    new.update({"reused_from": o["seed"], "replaced_ai": fig.get("key"), "tried": fig.get("tried", []) + ["re-pass: chapter free figure"]})
                    db()["wc_harvest"].update_one({"_id": d["_id"]}, {"$set": {"value": new}})
                    replaced += 1
                    log.append({"group": gid, "result": "free (chapter figure)", "file": o["title"][:60], "licence": o.get("licence")})
                    continue
            if not c:
                log.append({"group": gid, "result": "vision kept AI", "candidates": [x["title"][:50] for x in cands]})
                continue
            raw = run.fetch(c["big"], binary=True) or run.fetch(c["fallback"], binary=True) or run.fetch(c["small"], binary=True)
            if not raw:
                continue
            k, size = F.store(chapter.split("-", 3)[-1][:12], raw)
            new = {"key": k, "kind": "free", "source": c["source"], "credit": c["author"], "licence": c["licence"], "source_url": c["page"],
                   "bytes": size, "tried": fig.get("tried", []) + [f"re-pass: {c['seed']}"], "replaced_ai": fig.get("key")}
            db()["wc_harvest"].update_one({"_id": d["_id"]}, {"$set": {"value": new}})
            replaced += 1
            log.append({"group": gid, "result": "free", "file": c["title"][:60], "licence": c["licence"]})
    except CapReached as e:
        log.append({"stop": str(e)})
    print(json.dumps({"pool": len(pl), "tried": tried, "replaced": replaced, "fetches": run.fetches, "ai_calls": run.ai_calls, "spent": round(run.spent(), 4)}))
    json.dump({"pool": len(pl), "log": log, "refused": run.refused}, open(f"/app/memory/product/phase60/runs/repass-{chapter}.json", "w"), indent=1)
    r = publish(chapter, cap)
    print(json.dumps({k: r[k] for k in ("status", "published", "total_usd", "figure_usd", "projected_15000_usd", "free_share", "figures", "this_run")}))


if __name__ == "__main__":
    from .supervised import require
    require("repass")  # root (iteration 96): lanes run only under the watchdog
    ap = argparse.ArgumentParser()
    ap.add_argument("chapter")
    ap.add_argument("--cap", type=float, default=3.5)
    a = ap.parse_args()
    main(a.chapter, a.cap)
