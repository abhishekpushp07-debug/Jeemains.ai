"""Phase 60: one chapter run of the figure + content engine.
    cd /app/backend && python -m features.witcards.engine.run jee-phy-11-laws-of-motion [--cap 3] [--dry]
Draft (Haiku) -> check (GPT) -> fix once or drop -> one figure per figure idea (cache -> Commons -> OpenStax -> NROER ->
NASA -> Google finder -> AI) -> publish only complete cards (checked text + stored figure). The 10 original cards keep
their ids and text (students' stars are keyed by id) and get figures too. Writes a JSON + Markdown report."""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from features.content.service import chapter_index
from features.witcards.importer import check_card, import_cards

from . import figures as F
from . import text as T
from .core import CapReached, Run, db

OUT = Path("/app/memory/product/phase60/runs")
KEEP = ("id", "exams", "chapter_id", "subtopic_id", "title", "core", "formula", "shortcut", "insight", "trap", "ncert", "diagram", "example")
ORIGINAL = re.compile(r"^wc-phy11-lom-\d\d$")
# figures turned down in the builder's review after the run (off-syllabus or wrong idea); their cards take the next closest
BLOCK = {"Energy-momentum_diagram_for_pion_decay"}
# iteration_82: section tags corrected by the builder (pseudo force: solving problems in mechanics; equilibrium: 4.8)
NCERT_FIX = {"wc-phy11-lom-s02-06": "NCERT Physics XI, 4.11", "wc-phy11-lom-s02-11": "NCERT Physics XI, 4.8"}
# plain-text physics written by the drafting model -> proper symbols (no AI; applied to the new cards only)
SYMBOLS = [(r"\bmu_k\b", "μₖ"), (r"\bmu_s\b", "μₛ"), (r"\bmu\b", "μ"), (r"\btheta\b", "θ"), (r"\bDelta\s?", "Δ"), (r"\^2\b", "²"), (r"\^3\b", "³"),
           (r"\bomega\b", "ω"), (r"\balpha\b", "α"), (r"(?<=\d) ?x ?(?=\d)", " × "), (r"\bsqrt\(", "√(")]


def tidy(t: str) -> str:
    for rx, rep in SYMBOLS:
        t = re.sub(rx, rep, t)
    return t


def reuse(run: Run, g: dict, made: dict) -> dict | None:
    """(1) The chapter's harvest cache: a figure already chosen for a close idea in this chapter (one vision pick)."""
    words = set(re.findall(r"[a-z]{4,}", (g["idea"] + " " + g.get("query", "")).lower()))
    scored = sorted(((len(words & set(re.findall(r"[a-z]{4,}", (o["idea"] + " " + o.get("query", "")).lower()))), k) for k, o in made.items()), reverse=True)
    cands = [dict(made[k]["figure"], small=FIG_URL + made[k]["figure"]["key"], page=made[k]["figure"].get("source_url") or "", _gid=k)
             for s, k in scored[:4] if s >= 2]
    c = F.pick(run, g["idea"], cands) if cands else None
    return {k: v for k, v in c.items() if k not in ("small", "page", "_gid")} | {"reused_from": c["_gid"]} if c else None


FIG_URL = "http://localhost:8001/api/witcards/fig/"


def figure_for(run: Run, gid: str, g: dict, pool: list[dict], made: dict) -> dict | None:
    key = run._key("figure-decision", run.chapter, gid, g["idea"], g.get("query"))
    hit = run.cached("decision", key)
    if hit:
        return hit
    run.tag = gid
    tried = []
    fig = reuse(run, g, made)
    tried.append(f"cache: {'reused ' + fig['reused_from'] if fig else 'none'}")
    if fig:
        fig["tried"] = tried
        run.store("decision", key, fig, {"group": gid})
        return fig
    steps = [("Wikimedia Commons", lambda: F.commons_multi(run, g["query"], g["idea"])), ("OpenStax", lambda: F.openstax(pool, g["idea"], g["query"])),
             ("NROER", lambda: F.nroer(run, g["query"])), ("NASA", lambda: F.nasa(run, g["query"])), ("Google finder", lambda: F.google(run, g["query"]))]
    for name, find in steps:
        cands = find()
        tried.append(f"{name}: {len(cands)}")
        c = F.pick(run, g["idea"], cands) if cands else None
        if c:
            raw = run.fetch(c["big"], binary=True) or (c.get("fallback") and run.fetch(c["fallback"], binary=True)) or run.fetch(c["small"], binary=True)
            if raw:
                k, size = F.store(run.chapter.split("-", 3)[-1][:12], raw)
                fig = {"key": k, "kind": "free", "source": c["source"], "credit": c["author"], "licence": c["licence"], "source_url": c["page"], "bytes": size, "tried": tried}
                run.store("decision", key, fig, {"group": gid})
                return fig
    tried.append("AI")
    prompt = F.ai_prompt(g["idea"])
    for attempt in range(2):
        try:
            raw = run.image(prompt if not attempt else prompt + " Remember: the picture must contain no characters of any kind.")
        except CapReached:
            if made:  # never leave a card without a figure: the closest figure the chapter already has
                k = max(made, key=lambda m: len(set(re.findall(r"[a-z]{4,}", g["idea"].lower())) & set(re.findall(r"[a-z]{4,}", made[m]["idea"].lower()))))
                fig = dict(made[k]["figure"], reused_from=k, tried=tried + ["cap: reused closest"])
                run.store("decision", key, fig, {"group": gid})
                return fig
            raise
        if raw and not F.has_text(run, raw):
            k, size = F.store(run.chapter.split("-", 3)[-1][:12], raw)
            fig = {"key": k, "kind": "ai", "source": "AI (Nano Banana)", "credit": "AI-generated figure, labels drawn by the app", "licence": "",
                   "source_url": "", "labels": [str(x)[:12] for x in (g.get("labels") or [])][:4], "bytes": size, "tried": tried}
            run.store("decision", key, fig, {"group": gid})
            return fig
    return None


def main(chapter: str, cap: float, dry: bool = False) -> dict:
    run = Run(chapter, cap)
    run.capped = False
    idx = chapter_index()
    sdb = db()
    have = {d["id"]: d for d in sdb["witcards"].find({"chapter_id": chapter}, {"_id": 0})}
    old = [{k: d[k] for k in KEEP if d.get(k) is not None} for i, d in sorted(have.items()) if ORIGINAL.match(i)]
    status, cards, groups, dropped = "complete", [], {}, []
    try:
        for sub in idx[chapter]["subtopics"]:
            key = sub["id"].rsplit("-", 1)[1]
            run.tag = key
            mine = [c for c in old if c["subtopic_id"] == sub["id"]]
            d = T.draft(run, chapter, sub, mine) or {}
            for gid, g in (d.get("groups") or {}).items():
                groups[f"{key}-{gid}"] = g
            for c in mine:
                gid = (d.get("existing") or {}).get(c["id"])
                cards.append({**c, "_group": f"{key}-{gid}" if gid else None, "_old": True})
            new = []
            for n, c in enumerate(d.get("cards") or [], 1):
                card = {"id": f"wc-phy11-lom-{key}-{n:02d}", "exams": ["JEE", "NEET"], "chapter_id": chapter, "subtopic_id": sub["id"],
                        "ncert": T.NCERT[key], **{k: c.get(k) for k in ("title", "core", "shortcut", "insight", "example", "trap", "formula") if c.get(k)},
                        "_group": f"{key}-{c.get('group')}"}
                new.append(card)
            flags = T.check(run, new)
            for i, problem in flags.items():
                if not 0 <= i < len(new):
                    continue
                fixed = T.fix(run, {k: v for k, v in new[i].items() if not k.startswith("_") and k not in ("exams", "chapter_id", "subtopic_id", "ncert", "id")}, problem)
                again = T.check(run, [fixed]) if fixed else {0: "no fix"}
                if fixed and not again:
                    new[i] = {**new[i], **{k: fixed.get(k) for k in ("title", "core", "shortcut", "insight", "example", "trap", "formula") if fixed.get(k)}, "_fixed": problem}
                else:
                    dropped.append({"id": new[i]["id"], "title": new[i].get("title"), "why": f"checker: {problem}"[:200]})
                    new[i] = None
            for c in new:
                if c is None:
                    continue
                errs = check_card({k: v for k, v in c.items() if not k.startswith("_")}, idx)
                (dropped.append({"id": c["id"], "title": c.get("title"), "why": "; ".join(errs)}) if errs else cards.append(c))
        pool = F.openstax_pool(run)
        made: dict = {}
        for gid in sorted({c["_group"] for c in cards if c.get("_group")}):
            g = groups.get(gid)
            if not g:
                continue
            try:
                groups[gid]["figure"] = None if run.capped else figure_for(run, gid, g, pool, made)
            except CapReached as e:
                run.capped, status = True, f"{e}; no AI after that, the remaining ideas reuse the chapter's closest figure"
            if run.capped and not groups[gid].get("figure") and made:  # no new spend: the closest figure the chapter has
                k = max(made, key=lambda m: len(set(re.findall(r"[a-z]{4,}", g["idea"].lower())) & set(re.findall(r"[a-z]{4,}", made[m]["idea"].lower()))))
                groups[gid]["figure"] = dict(made[k]["figure"], reused_from=k)
                if groups[gid]["figure"] and not groups[gid]["figure"].get("reused_from"):
                    made[gid] = groups[gid]
    except CapReached as e:
        status = str(e)
    # a card whose idea got no figure (or whose draft named no idea) takes the chapter's closest figure (no new spend)
    for v in groups.values():
        if v.get("figure") and any(b in (v["figure"].get("source_url") or "") for b in BLOCK):
            v["figure"] = None
    made_all = {k: v for k, v in groups.items() if v.get("figure") and not v["figure"].get("reused_from")}
    for c in cards:
        if made_all and not (groups.get(c.get("_group") or "") or {}).get("figure"):
            words = set(re.findall(r"[a-z]{4,}", (c["title"] + " " + c["core"]).lower()))
            k = max(made_all, key=lambda m: len(words & set(re.findall(r"[a-z]{4,}", (made_all[m]["idea"] + " " + made_all[m].get("query", "")).lower()))))
            gid = c.get("_group") or f"auto-{c['id']}"
            groups.setdefault(gid, {"idea": c["title"]})["figure"] = dict(made_all[k]["figure"], reused_from=k)
            c["_group"] = gid
    # only complete cards are published: checked text + a stored figure
    done = []
    for c in cards:
        fig = (groups.get(c.get("_group") or "") or {}).get("figure")
        if fig:
            done.append({**{k: (tidy(v) if isinstance(v, str) and k in ("title", "core", "shortcut", "insight", "example", "trap") and not c.get("_old") else v)
                            for k, v in c.items() if not k.startswith("_")},
                         "figure": {k: fig[k] for k in ("key", "kind", "credit", "licence", "source_url", "source", "labels") if fig.get(k)}})
    # iteration_82 fixes: per-card figure overrides (engine/fix60.py, stored in the harvest cache) and section tags
    ov = (sdb["wc_harvest"].find_one({"_id": f"override:{chapter}"}) or {}).get("value") or {}
    for d in done:
        if d["id"] in ov:
            d["figure"] = {k: v for k, v in ov[d["id"]].items() if k in ("key", "kind", "credit", "licence", "source_url", "source", "labels") and v}
        if d["id"] in NCERT_FIX:
            d["ncert"] = NCERT_FIX[d["id"]]
    res = import_cards(sdb, done) if not dry and done else {"imported": 0, "failures": []}
    failed = {f["id"] for f in res.get("failures") or []}  # a card the importer refused is not live: not counted as published
    done = [d for d in done if d["id"] not in failed]
    rows = []
    for c in cards:
        fig = (groups.get(c.get("_group") or "") or {}).get("figure") or {}
        rows.append({"id": c["id"], "title": c["title"], "old": bool(c.get("_old")), "group": c.get("_group"), "source": fig.get("source", "—"),
                     "licence": fig.get("licence", ""), "bytes": fig.get("bytes"), "published": any(d["id"] == c["id"] for d in done) and not dry and c["id"] not in failed,
                     "fixed": c.get("_fixed")})
    spend = list(sdb["wc_spend"].find({"chapter": chapter}, {"_id": 0}))
    by_kind = {}
    for s in spend:
        by_kind[s["kind"]] = round(by_kind.get(s["kind"], 0) + s["usd"], 4)
    fig_usd = by_kind.get("vision", 0) + by_kind.get("image", 0)
    pub = [r for r in rows if r["published"]]
    report = {"chapter": chapter, "status": status, "at": datetime.now(timezone.utc).isoformat(), "cap": cap,
              "published": len(pub), "drafted": len(cards) + len(dropped), "dropped": dropped, "import_failures": res.get("failures"),
              "spend": by_kind, "total_usd": round(sum(by_kind.values()), 4), "figure_usd": round(fig_usd, 4),
              "projected_15000_usd": round(fig_usd / max(1, len(pub)) * 15000, 2),
              # counted on the figures actually published (after the per-card overrides), not on the draft groups
              "free_share": round(100 * sum(1 for d in done if d["figure"].get("kind") == "free") / max(1, len(done)), 1),
              "figures": len({d["figure"]["key"] for d in done}), "this_run": {"source_fetches": run.fetches, "cached_fetches": run.cached_fetches,
                                                                       "ai_calls": run.ai_calls, "cached_ai": run.cached_ai},
              "refused": run.refused, "licence_rejected": run.rejected[:60], "rows": rows,
              "groups": {k: {kk: vv for kk, vv in v.items() if kk != "figure"} | {"figure": v.get("figure")} for k, v in groups.items()}}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{chapter}-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("chapter")
    ap.add_argument("--cap", type=float, default=3.0)
    ap.add_argument("--dry", action="store_true")
    a = ap.parse_args()
    r = main(a.chapter, a.cap, a.dry)
    print(json.dumps({k: r[k] for k in ("status", "published", "drafted", "total_usd", "figure_usd", "projected_15000_usd", "free_share", "figures", "this_run", "refused", "spend")}, indent=1))
    print("dropped", len(r["dropped"]), "import failures", len(r["import_failures"] or []))
    sys.exit(0)
