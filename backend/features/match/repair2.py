"""W4 Chemistry repair, the parts beyond add-only coverage (root 21 Dec decision 2):
  harvest   ($0)  re-runs finished chapters from the content cache only (any cache miss is skipped, never paid) to collect the facts
                  Pro judged correct but better placed under ANOTHER anchor (q2-only rejects with a "better" anchor).
  reanchor  (Pro) moves each such fact under the published set whose anchor it names, then Pro re-checks q0-q3 of the moved fact
                  beside its new anchor; a pass is imported (add-only), a fail changes nothing.
  quantity  ($0)  facts whose quantity type (density / radius / enthalpy / colour / configuration ...) differs from an anchor that
                  names one specific quantity ("Chromium ΔaH°" holding "Density: 7.19 g cm⁻³").
  recheck   (Pro) whole-set q0-q3 re-check of the given sets (quantity hits + named items), with optional $0-drafted tile rewrites;
                  failing facts drop, a set under 2 facts or with a failed anchor retires. Applied through the importer.
All Pro calls are charged to match-jee-chem through Run (the plan's cumulative budget + the subject cap)."""
import collections
import json
import os
import re

from features.match import factory2 as f2
from features.match import importer, lint, tilefit
from features.match.pilot import PRO, PRO_PARAMS, _json, card_text, norm
from features.match.store import SETS, now, refresh_chapter, sync_db
from features.witcards.engine.core import CapReached, Run

OUT = f2.OUT
BUCKET = "match-jee-chem"


# ---------------------------------------------------------------------------------------------------------------- harvest ($0)
def harvest(subj: str, chs: list) -> dict:
    db = sync_db()
    keep = dict(f2.OPTS)
    out, misses = [], {}
    for ch in chs:
        cp = f"{f2.CKPT}/{ch}.json"
        if not os.path.exists(cp):
            continue
        ck = json.load(open(cp))
        f2.OPTS.update(harvest=True, circle=ch not in f2.SUBJ[subj]["canary"])  # the canary ran before the circle rule
        st = f2.build(db, subj, ch, 0.0, ck["mode"])["stats"]
        assert st["spent"] == 0, f"harvest spent ${st['spent']} on {ch}"
        out += [dict(r, chapter=ch) for r in st.get("reanchor", [])]
        misses[ch] = st.get("harvest_missed_chunks", 0)
    f2.OPTS.clear()
    f2.OPTS.update(keep)
    rep = {"at": now(), "candidates": out, "missed_pro_chunks": misses}
    json.dump(rep, open(f"{OUT}/reanchor_{subj}.json", "w"), ensure_ascii=False, indent=1)
    return {"candidates": len(out), "by_chapter": dict(collections.Counter(r["chapter"] for r in out)), "missed_pro_chunks": misses}


# ---------------------------------------------------------------------------------------------------------------- reanchor (Pro)
def _words(t: str) -> set:
    return {w for w in re.findall(r"[a-z0-9₀-₉⁰-⁹⁺⁻]+", norm(t).lower()) if len(w) > 1}


def target(better: str, anchors: list) -> dict | None:
    """The published set the verifier named: same anchor key, else the anchor whose words the name covers best (>= 0.6 both ways)."""
    k = lint.akey(better)
    hit = [a for a in anchors if lint.akey(a["anchor"]["text"]) == k]
    if hit:
        return hit[0]
    bw, best, sc = _words(better), None, 0.0
    for a in anchors:
        aw = _words(a["anchor"]["text"])
        if not aw or not bw:
            continue
        s = min(len(aw & bw) / len(aw), len(aw & bw) / len(bw))
        if s > sc:
            best, sc = a, s
    return best if sc >= 0.6 else None


V_MOVE = f2.V2_VERIFY.format(subject="Chemistry", ex=f2.V2_EX["Chemistry"], unsure=" If unsure, answer false.") + """
Each set below shows its existing facts for context and ONE OR MORE "new" facts (moved here from another set). Judge ONLY the new facts.
Return JSON: {"verdicts": [{"set": "<id>", "facts": [{"i": <index of a new fact>, "correct": bool, "entailed": bool, "this_anchor": bool,
"teaches": bool, "why": "<= 12 words"}]}]}"""


def reanchor(subj: str, chs: list, budget: float, since: str) -> dict:
    db = sync_db()
    cands = json.load(open(f"{OUT}/reanchor_{subj}.json"))["candidates"]
    order = {c: i for i, c in enumerate(chs)}
    cands = sorted((c for c in cands if c["chapter"] in order), key=lambda c: order[c["chapter"]])
    run = Run("matchfac:reanchor", f2.booked(db, BUCKET, ["reanchor"], "") + budget, BUCKET)
    plan, unmatched, dup = collections.defaultdict(list), 0, 0
    for c in cands:
        anchors = list(db[SETS].find({"chapter_id": c["chapter"], "status": "published", "kind": {"$ne": "question"}}, {"_id": 0}))
        t = target(c["better"], anchors)
        if not t or t["anchor"]["text"] == c["from_anchor"]:
            unmatched += 1
            continue
        have = {lint.fkey(f["text"]) for f in t["fact_pool"]} | {lint.fkey(c2["fact"]) for c2 in plan[t["set_id"]]}
        if lint.fkey(c["fact"]) in have or not c.get("quote") or not c.get("source_card_id") or len(t["fact_pool"]) + len(plan[t["set_id"]]) >= 6:
            dup += 1
            continue
        plan[t["set_id"]].append(c)
    sets = {sid: db[SETS].find_one({"set_id": sid}, {"_id": 0}) for sid in plan}
    done, failed, spent_out = [], [], False
    ids = list(plan)
    for k in range(0, len(ids), 12):
        chunk = ids[k:k + 12]
        bodies = []
        for sid in chunk:
            x = sets[sid]
            cards = {cc["id"]: cc for cc in db["witcards"].find({"id": {"$in": sorted({c["source_card_id"] for c in plan[sid]} | set(x["source_card_ids"]))}}, {"_id": 0})}
            n0 = len(x["fact_pool"])
            bodies.append({"set": sid, "anchor": x["anchor"]["text"], "source_cards": [f2._src(cc, [c["quote"] for c in plan[sid]]) for cc in cards.values()],
                           "facts": [{"i": i, "text": f["text"], "existing": True} for i, f in enumerate(x["fact_pool"])]
                                    + [{"i": n0 + j, "text": c["fact"], "quote": c["quote"], "new": True} for j, c in enumerate(plan[sid])]})
        try:
            r = _json(run.ai("text", *PRO, "Reply with JSON only.", V_MOVE + "\n\nSETS:\n" + json.dumps(bodies, ensure_ascii=False), est=0.06, params=PRO_PARAMS)) or {}
        except CapReached:
            spent_out = True
            break
        for v in r.get("verdicts") or []:
            sid = v.get("set")
            if sid not in sets:
                continue
            x, n0 = sets[sid], len(sets[sid]["fact_pool"])
            for fv in v.get("facts") or []:
                j = (fv.get("i") or 0) - n0
                if not 0 <= j < len(plan[sid]):
                    continue
                c = plan[sid][j]
                q = {kk: bool(fv.get(kk)) for kk in f2.Q}
                if all(q.values()):
                    nf = {"fact_id": f"{sid}.r{len(x['fact_pool']) + 1}", "text": c["fact"], "level": int(c.get("level") or x["level"]), "level_reason": "moved from another anchor (repair)",
                          "type": "other", "source_quote": c["quote"], "source_card_id": c["source_card_id"],
                          "verify": {"ok": True, "by": f"reanchor:{PRO[1]}", "q": q, "tier": "pro", "why": (fv.get("why") or "")[:80]}}
                    x["fact_pool"].append(nf)
                    x["source_card_ids"] = sorted(set(x["source_card_ids"]) | {c["source_card_id"]})
                    x["source_quotes"] = x.get("source_quotes", []) + [c["quote"]]
                    done.append({"set_id": sid, "anchor": x["anchor"]["text"], "fact": c["fact"], "from_anchor": c["from_anchor"]})
                else:
                    failed.append({"set_id": sid, "anchor": x["anchor"]["text"], "fact": c["fact"], "q": q, "why": fv.get("why")})
    by_owner = collections.defaultdict(list)
    for sid in {d["set_id"] for d in done}:
        by_owner[sid.split("-", 1)[0]].append(sets[sid])
    imp = {o: {k: v for k, v in importer.import_batch(xs, o, db=db, reason="root 21 Dec Chemistry repair: q2 re-anchor (Pro q0-q3 beside the new anchor)").items()
               if k in ("imported", "rejected", "status")} for o, xs in by_owner.items()}
    return {"candidates": len(cands), "unmatched": unmatched, "duplicate_or_full": dup, "pro_checked": sum(len(v) for v in plan.values()), "moved": len(done),
            "pro_rejected": len(failed), "budget_stopped": spent_out, "spent": round(run.spent(), 4), "done": done, "failed": failed, "import": imp}


# ---------------------------------------------------------------------------------------------------------------- quantity scan ($0)
QTY = {"density": r"\bdensit|g\s?cm⁻³|kg\s?m⁻³|g/cm", "radius": r"\bradi(us|i)\b|\bpm\b|Å|\bsize\b", "enthalpy": r"Δ\w*H|enthalp|kJ\s?mol",
       "colour": r"\bcolou?r|\bviolet|\bgreen\b|\bblue\b|\byellow|\bred\b|\borange\b|\bcolourless|\bpink\b|\bpurple",
       "config": r"\[(?:Ar|Kr|Xe|Rn|He|Ne)\]|\b\d[spdf][⁰¹²³⁴⁵⁶⁷⁸⁹]|\bconfiguration", "ionisation": r"\bIE[₁₂₃₄]?\b|ionis|ioniz",
       "oxidation_state": r"\boxidation state|\+\d\b|\bO\.?N\.?\b", "melting": r"\bm\.?p\.?\b|melting|boiling|\bb\.?p\.?\b|\bK\b(?=\s|$)",
       "magnetic": r"\bmagnetic|\bBM\b|paramag|diamag|μ\s?="}


def _qty(t: str) -> set:
    return {k for k, rx in QTY.items() if re.search(rx, t.replace("\u00ad", ""), re.I)}


def quantity_scan(db=None) -> list:
    """Anchors that name exactly ONE quantity type; facts that name a DIFFERENT one and not the anchor's (root 21 Dec item a)."""
    db = db if db is not None else sync_db()
    hits = []
    for x in db[SETS].find({"status": "published", "subject": "Chemistry", "kind": {"$ne": "question"}}, {"_id": 0, "set_id": 1, "chapter_id": 1, "anchor": 1, "fact_pool": 1}):
        aq = _qty(x["anchor"]["text"])
        if len(aq) != 1:
            continue
        for f in x["fact_pool"]:
            fq = _qty(f["text"])
            if fq and not fq & aq:
                hits.append({"set_id": x["set_id"], "chapter_id": x["chapter_id"], "anchor": x["anchor"]["text"], "anchor_qty": sorted(aq),
                             "fact_id": f["fact_id"], "fact": f["text"], "fact_qty": sorted(fq)})
    return hits


# ---------------------------------------------------------------------------------------------------------------- recheck (Pro)
MATH_JEE = ("\nMathematics: judge as JEE Main/Advanced notation and syllabus - hyperbolic functions (sinh, cosh, sinh⁻¹) are outside it, so a "
            "fact that relies on them is not correct for this deck; a pure rearrangement of the anchor or a method tip / label is teaches=false.")


def recheck(items: list, budget: float, reason: str, subject: str = "Chemistry", bucket: str = BUCKET, run_name: str = "recheck") -> dict:
    """items: [{"set_id", optional "target" (fact_id | "anchor"), optional "to" ($0-drafted text)}]; one whole-set Pro q0-q3 per set.
    A set stays if its anchor holds (when checked) and it keeps its minimum (2 facts, 1 for a question set); else it retires."""
    db = sync_db()
    run = Run(f"matchfac:{run_name}", f2.booked(db, bucket, [run_name], "") + budget, bucket)
    sets = {}
    for it in items:
        x = sets.get(it["set_id"]) or db[SETS].find_one({"set_id": it["set_id"], "status": "published"}, {"_id": 0})
        if not x:
            continue
        sets[it["set_id"]] = x
        x.setdefault("_check", set()).add(it.get("target") or "*")
        if it.get("to"):
            for tile in ([x["anchor"]] if it.get("target") == "anchor" else [f for f in x["fact_pool"] if f["fact_id"] == it.get("target")]):
                tile["text"] = it["to"]
    rules = f2.V2_VERIFY.format(subject=subject, ex=f2.V2_EX[subject], unsure=" If unsure, answer false.") + f2.PRO_TAIL + (MATH_JEE if subject == "Mathematics" else "") + "\nFacts marked context_only are shown for context: do not return verdicts for them."
    out, ids, seen = [], list(sets), set()
    for k in range(0, len(ids), 10):
        bodies = []
        for sid in ids[k:k + 10]:
            x = sets[sid]
            cards = list(db["witcards"].find({"id": {"$in": x["source_card_ids"]}}, {"_id": 0}))
            whole = "*" in x["_check"] or "anchor" in x["_check"]
            bodies.append({"set": sid, "source_cards": [f2._src(c, [f["source_quote"] for f in x["fact_pool"]]) for c in cards], "anchor": x["anchor"]["text"],
                           "facts": [{"i": i, "text": f["text"], "quote": f["source_quote"], **({} if whole or f["fact_id"] in x["_check"] else {"context_only": True})}
                                     for i, f in enumerate(x["fact_pool"])]})
        try:
            r = _json(run.ai("text", *PRO, "Reply with JSON only.", rules + "\n\nSETS:\n" + json.dumps(bodies, ensure_ascii=False), est=0.06, params=PRO_PARAMS)) or {}
        except CapReached:
            break
        for v in r.get("verdicts") or []:
            x = sets.get(v.get("set"))
            if not x or v.get("set") in seen:
                continue
            seen.add(v.get("set"))
            whole = "*" in x["_check"] or "anchor" in x["_check"]
            q = {fv.get("i"): {kk: bool(fv.get(kk)) for kk in f2.Q} for fv in v.get("facts") or []}
            for i, f in enumerate(x["fact_pool"]):  # an unchecked context fact keeps its stored verdict
                if not whole and f["fact_id"] not in x["_check"]:
                    q[i] = (f.get("verify") or {}).get("q") or {kk: True for kk in f2.Q}
            why = {fv.get("i"): fv.get("why") for fv in v.get("facts") or []}
            chk = lambda f: whole or f["fact_id"] in x["_check"]  # noqa: E731
            keep = [dict(f, verify={**(f.get("verify") or {}), "ok": True, "by": f"recheck:{PRO[1]}", "q": q[i]}) if chk(f) else f
                    for i, f in enumerate(x["fact_pool"]) if q.get(i) and all(q[i].values())]
            dropped = [{"fact": f["text"], "q": q.get(i), "why": why.get(i)} for i, f in enumerate(x["fact_pool"]) if not (q.get(i) and all(q[i].values()))]
            ok = (bool(v.get("anchor_recognisable")) or not whole) and len(keep) >= (1 if x.get("kind") == "question" else 2)
            x.pop("_check", None)
            if ok:
                x["fact_pool"] = keep
                x["source_quotes"] = [f["source_quote"] for f in keep]
                x["source_card_ids"] = sorted({f["source_card_id"] for f in keep if f.get("source_card_id")}) or x["source_card_ids"]
                importer.import_batch([x], x["set_id"].split("-", 1)[0], db=db, reason=reason)
            else:
                db[SETS].update_one({"set_id": x["set_id"]}, {"$set": {"status": "retired", "retire_reason": f"recheck {now()[:10]}: {reason} ({dropped})"}})
            refresh_chapter(db, x["chapter_id"])
            out.append({"set_id": x["set_id"], "anchor": x["anchor"]["text"], "published": ok, "dropped": dropped})
    unanswered = [sid for sid, x in sets.items() if "_check" in x]  # no verdict (budget stop or a dropped set): unchanged
    return {"sets": len(sets), "results": out, "unanswered": unanswered, "published": sum(r["published"] for r in out), "retired": sum(not r["published"] for r in out),
            "facts_dropped": sum(len(r["dropped"]) for r in out), "spent": round(run.spent(), 4), "ai_calls": run.ai_calls}
