"""Phase 99 (Match W10): JEE content QA over the published sets.

99a, $0 gates (REQ-9901..9903), no model calls:
    python -m features.match.w10 gates [--exam JEE]      every published set of the exam -> match_w10_flags + phase99/gates_99a.json
Gates per set (a flag never changes a set; 99b/99c decide):
  lint            the importer's $0 lint (anchor + tile flags, question blank), tile fit, verified-only, live source ids
  near_dup        two sets of one chapter whose anchors are the same or nearly the same (token Jaccard >= 0.8), or one fact
                  tile that appears (same key) in another set of the chapter: on one board they read as one thing
  cross_anchor    NEW: a fact tile whose words fit ANOTHER anchor of the same chapter at least as well as its own (shared key
                  words, or that anchor's name inside the tile) - the "two right answers" ambiguity. Look-alike partners
                  (same lookalike_key) are deliberate traps and are skipped.
  worked_example  the anchor (or its reason) reads like a worked calculation / solved example (lint worked_calc or the
                  factory's worked-example screen)
  question_sourced the set was built from a Rapid Fire question (kind question / source_question_ids): checked as a group
  report          open player reports (match_reports) or a pause (match_paused_sets)
"""
import json
import re
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone

from features.match import lint, tilefit
from features.match.factory2 import SKIP_RX

FLAGS = "match_w10_flags"
OUT = "/app/memory/product/phase99/gates_99a.json"
STOP = frozenset("the a an of and or to in on at for by with from is are be as its it this that which when than then into per "
                 "each both all any not no only same more most less into over under between their there these those such "
                 "used use uses using called given gives value values form forms".split())
WORKED = dict(SKIP_RX)["worked_example"]


def _db():
    import os
    from pymongo import MongoClient
    from dotenv import load_dotenv
    load_dotenv("/app/backend/.env")
    return MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]


def toks(t: str) -> set:
    """key words of a tile / anchor: lower-case words (>= 3 letters, no stop words), numbers and symbol tokens (Greek, sub/superscripts)"""
    t = (t or "").lower()
    out = set()
    for w in re.findall(r"[\w⁰-⁹₀-₉α-ωΑ-Ω°′″+\-]+", t):
        w = w.strip("-+")
        if not w or w in STOP:
            continue
        if len(w) >= 3 or re.search(r"[\dα-ωΑ-Ω⁰-⁹₀-₉]", w):
            out.add(w[:-1] if len(w) > 4 and w.endswith("s") and not w.endswith("ss") else w)
    return out


def jacc(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a and b else 0.0


def lint_flags(x: dict, db) -> list:
    out = []
    facts = x["fact_pool"]
    fl = lint.anchor_flags(x["anchor"]["text"]) + [g for f in facts for g in lint.fact_flags(f["text"]) if not (g == "label_tile" and x["kind"] == "question")]
    if x["kind"] == "question" and not lint.QBLANK(x["anchor"]["text"]):
        fl.append("question_blank")
    if fl:
        out.append({"gate": "lint", "why": sorted(set(fl))})
    if not tilefit.fits(x["anchor"]["text"]) or any(not tilefit.fits(f["text"]) for f in facts):
        out.append({"gate": "lint", "why": ["tile_fit"]})
    if any(not (f.get("verify") or {}).get("ok") for f in facts):
        out.append({"gate": "lint", "why": ["unverified_fact"]})
    return out


def gates(exam: str = "JEE", db=None) -> dict:
    db = db if db is not None else _db()
    sets = list(db["match_v1_sets"].find({"status": "published", "exams": exam}, {"_id": 0}))
    live_cards = {c["id"] for c in db["witcards"].find({"id": {"$in": sorted({i for x in sets for i in x.get("source_card_ids") or []})}, "hidden": {"$ne": True}}, {"_id": 0, "id": 1})}
    qids = sorted({i for x in sets for i in x.get("source_question_ids") or []})
    live_qs = {q["id"] for q in db["content_cards"].find({"id": {"$in": qids}, "wc.served": True, "verified": 1}, {"_id": 0, "id": 1})} if qids else set()
    reports = Counter(r["set_id"] for r in db["match_reports"].find({"status": {"$nin": ["resolved", "dismissed"]}}, {"_id": 0, "set_id": 1}))
    paused = {p["set_id"] for p in db["match_paused_sets"].find({}, {"_id": 0, "set_id": 1})}
    flags = defaultdict(list)
    by_ch = defaultdict(list)
    for x in sets:
        by_ch[x["chapter_id"]].append(x)
        sid = x["set_id"]
        flags[sid] += lint_flags(x, db)
        dead = [c for c in x.get("source_card_ids") or [] if c not in live_cards] + [q for q in x.get("source_question_ids") or [] if q not in live_qs]
        if dead:
            flags[sid].append({"gate": "lint", "why": ["dead_source"], "ids": dead[:3]})
        a = x["anchor"]
        if "worked_calc" in lint.anchor_flags(a["text"]) or WORKED.search(a["text"]):  # the anchor itself (its "why" often says "for solving problems")
            flags[sid].append({"gate": "worked_example", "why": [a["text"][:80]]})
        if x["kind"] == "question" or x.get("source_question_ids"):
            flags[sid].append({"gate": "question_sourced", "why": ["built from a Rapid Fire question"]})
        if reports.get(sid) or sid in paused:
            flags[sid].append({"gate": "report", "why": [f"{reports.get(sid, 0)} open report(s)" + (", paused" if sid in paused else "")]})
    for ch, xs in by_ch.items():
        prof = {x["set_id"]: toks(x["anchor"]["text"]) | toks(x["anchor"].get("why") or "") for x in xs}
        df = Counter(w for p in prof.values() for w in p)
        common = {w for w, n in df.items() if n > max(3, 0.12 * len(xs))}  # the chapter's everyday words ("set", "rule") say nothing
        prof = {k: v - common for k, v in prof.items()}
        name = {x["set_id"]: toks(x["anchor"]["text"]) for x in xs}
        akeys = defaultdict(list)
        fkeys = defaultdict(set)
        for x in xs:
            akeys[lint.akey(x["anchor"]["text"])].append(x["set_id"])
            for f in x["fact_pool"]:
                fkeys[lint.akey(f["text"])].add(x["set_id"])
        for i, x in enumerate(xs):
            sid = x["set_id"]
            for y in xs[i + 1:]:
                if y["set_id"] in akeys[lint.akey(x["anchor"]["text"])] or jacc(name[sid], name[y["set_id"]]) >= 0.8:
                    for s, o in ((sid, y["set_id"]), (y["set_id"], sid)):
                        flags[s].append({"gate": "near_dup", "why": ["anchor"], "other": o})
            for f in x["fact_pool"]:
                others = sorted(fkeys[lint.akey(f["text"])] - {sid})
                if others:
                    flags[sid].append({"gate": "near_dup", "why": ["fact"], "fact_id": f["fact_id"], "other": others[0]})
                t = toks(f["text"]) - common
                if len(t) < 2:
                    continue
                own = len(t & prof[sid])
                for y in xs:
                    oid = y["set_id"]
                    if oid == sid or (x.get("lookalike_key") and x.get("lookalike_key") == y.get("lookalike_key")):
                        continue
                    shared = len(t & prof[oid])
                    named = len(name[oid]) >= 2 and name[oid] <= t and not name[sid] <= t  # the other anchor's whole name sits in this tile
                    if named or (shared >= 3 and shared > own) or (shared >= 2 and own == 0 and shared / len(t) >= 0.5):
                        flags[sid].append({"gate": "cross_anchor", "fact_id": f["fact_id"], "other": oid, "why": [f"{f['text'][:60]} ~ {y['anchor']['text'][:40]}"],
                                           "shared": shared, "own": own, "how": "named" if named else "shared"})
                        break
    now = datetime.now(timezone.utc)
    meta = {x["set_id"]: x for x in sets}
    db[FLAGS].delete_many({"exam": exam})
    rows = [{"set_id": s, "exam": exam, "chapter_id": meta[s]["chapter_id"], "subject": meta[s]["subject"], "level": meta[s]["level"], "kind": meta[s]["kind"],
             "flags": fl, "gates": sorted({f["gate"] for f in fl}), "at": now} for s, fl in flags.items() if fl]
    if rows:
        db[FLAGS].insert_many(rows)
    db[FLAGS].create_index([("exam", 1), ("gates", 1)])
    by_gate = Counter(g for r in rows for g in r["gates"])
    by_subj = defaultdict(Counter)
    for x in sets:
        by_subj[x["subject"]]["sets"] += 1
    for r in rows:
        by_subj[r["subject"]]["flagged"] += 1
        for g in r["gates"]:
            by_subj[r["subject"]][g] += 1
    hard = [r for r in rows if set(r["gates"]) - {"question_sourced"}]
    summary = {"exam": exam, "at": now.isoformat(), "sets": len(sets), "flagged_any": len(rows), "flagged_excluding_question_sourced": len(hard),
               "by_gate": dict(by_gate), "by_subject": {k: dict(v) for k, v in sorted(by_subj.items())},
               "lint_reasons": dict(Counter(w for r in rows for f in r["flags"] if f["gate"] == "lint" for w in f["why"])),
               "cross_anchor_named": sum(1 for r in rows if any(f.get("how") == "named" for f in r["flags"])),
               "open_reports": sum(reports.values()), "paused": len(paused),
               "examples": {g: [{"set_id": r["set_id"], **{k: v for k, v in f.items() if k != "gate"}} for r in rows for f in r["flags"] if f["gate"] == g][:6] for g in by_gate}}
    json.dump(summary, open(OUT, "w"), indent=1, ensure_ascii=False, default=str)
    return summary


# ---------------------------------------------------------------------------------------------------------------- 99b audit
AUDIT = "match_w10_audit"
AUDIT_BUCKET = "match-jee-w10-audit"
AUDIT_PROMPT = """You are a strict JEE {subject} examiner auditing a tile-matching game. In each SET, fact tiles are matched to ONE anchor
tile on a board where several anchors of the same chapter appear together (DECK ANCHORS lists every anchor of this chapter).
For EVERY fact tile answer, literally and strictly:
 q0 "correct": is the tile a CORRECT standard NCERT/JEE {subject} claim when read beside its anchor? (no if wrong, misleading,
    missing a needed condition, wrong sign/order/unit, or true only of the card's wording)
 q2 "belongs": does it belong under THIS anchor and not better under another DECK ANCHOR? (if not, name that anchor in "better")
 q4 "unambiguous": could a prepared student NOT fairly merge it with a DIFFERENT anchor that can be dealt in the SAME round?
    DECK ANCHORS lists exactly those (anchors in a known conflict group with this set are never dealt with it and are left out).
    (no = a second anchor in the list would also be a right answer; name it in "also")
Use the SOURCE CARD only as evidence of what the set means; judge the tile against standard {subject}.
Also judge the ANCHOR: "anchor_ok" = a correct, recognisable formula / law / concept / named structure (not a worked calculation).
Return JSON only: {{"sets": [{{"set": "<id>", "anchor_ok": bool, "anchor_why": "<= 12 words or empty", "facts": [{{"i": <index>, "q0": bool,
"q2": bool, "better": "<anchor or null>", "q4": bool, "also": "<anchor or null>", "why": "<= 14 words"}}]}}]}}"""


COMPACT_TAIL = """
Return JSON only, listing ONLY the tiles that fail q0, q2 or q4 (a tile you do not list passes all three):
{{"sets": [{{"set": "<id>", "anchor_ok": bool, "anchor_why": "<= 12 words or empty", "fails": [{{"i": <index>, "q0": bool, "q2": bool,
"better": "<anchor or null>", "q4": bool, "also": "<anchor or null>", "why": "<= 14 words"}}], "checked_tiles": <how many fact tiles of this set you checked>}}]}}
Every set must appear, with "fails": [] when clean, and "checked_tiles" must equal the set's number of facts."""


def _source(db, x: dict) -> str:
    from features.match.pilot import card_text
    cs = list(db["witcards"].find({"id": {"$in": x.get("source_card_ids") or []}}, {"_id": 0}))
    if cs:
        return " | ".join(" ".join(f"{k}: {v}" for k, v in card_text(c).items() if v)[:900] for c in cs[:2])
    qs = list(db["content_cards"].find({"id": {"$in": x.get("source_question_ids") or []}}, {"_id": 0, "prompt": 1, "options": 1, "answer": 1, "explain": 1}))
    return " | ".join(f"Q: {q.get('prompt')} options {q.get('options')} answer #{q.get('answer')} ({str(q.get('explain') or '')[:300]})" for q in qs[:2])


def pick(n_flag: int = 75, n_rand: int = 75, seed: int = 99, exam: str = "JEE", db=None) -> list:
    """the pilot sample: half flagged by the $0 gates (stratified: strong cross-anchor, other cross-anchor, near-dup, worked/lint,
    question-sourced), half random L1-30 sets the gates did not flag. Deterministic."""
    import random
    db = db if db is not None else _db()
    rows = {r["set_id"]: r for r in db[FLAGS].find({"exam": exam}, {"_id": 0})}
    rnd = random.Random(seed)
    strata = {"cross_named": [s for s, r in rows.items() if any(f.get("how") == "named" for f in r["flags"])],
              "cross_shared": [s for s, r in rows.items() if "cross_anchor" in r["gates"] and not any(f.get("how") == "named" for f in r["flags"])],
              "near_dup": [s for s, r in rows.items() if "near_dup" in r["gates"] and "cross_anchor" not in r["gates"]],
              "worked_lint": [s for s, r in rows.items() if {"worked_example", "lint"} & set(r["gates"])],
              "question": [s for s, r in rows.items() if r["gates"] == ["question_sourced"]]}
    quota = {"cross_named": 20, "cross_shared": 25, "near_dup": 20, "worked_lint": 3, "question": 7}
    out, seen = [], set()
    for k, q in quota.items():
        pool = sorted(set(strata[k]) - seen)
        take = rnd.sample(pool, min(q, len(pool)))
        out += [(s, "flagged:" + k) for s in take]
        seen |= set(take)
    while len([o for o in out if o[1].startswith("flagged")]) < n_flag:
        pool = sorted(set(rows) - seen)
        s = rnd.choice(pool)
        out.append((s, "flagged:other"))
        seen.add(s)
    clean = sorted(x["set_id"] for x in db["match_v1_sets"].find({"status": "published", "exams": exam, "level": {"$lte": 30}}, {"_id": 0, "set_id": 1}) if x["set_id"] not in rows)
    out += [(s, "random:L1-30") for s in rnd.sample(clean, n_rand)]
    return out


def audit(picks: list, cap: float, tag: str = "pilot", db=None, batch: int = 10, limit: int | None = None, params=None, compact: bool = False, run_name: str | None = None,
          bucket: str | None = None, model: tuple | None = None, sink=None, done_ids: set | None = None) -> dict:
    """q0 / q2 / q4 per tile with the strong model (gemini Pro, default thinking), bucket match-jee-w10-audit. Results ->
    match_w10_audit (one row per set, idempotent per set + tag: an audited set is never paid for twice)."""
    from features.match.pilot import PRO, _json
    PRO_PARAMS = params
    from features.witcards.engine import approvals
    from features.witcards.engine.core import Run
    db = db if db is not None else _db()
    B = bucket or AUDIT_BUCKET  # Phase 113 (W12): a launch-* bucket is capped by Run.guard (bucket + $100 parent); verdicts go to `sink`, not the DB
    if B == AUDIT_BUCKET:
        approvals.check(f"{AUDIT_BUCKET}-{tag}", AUDIT_BUCKET, cap)
    PRO = model or PRO
    why = dict(picks)
    done = done_ids if done_ids is not None else {r["set_id"] for r in db[AUDIT].find({"tag": tag}, {"_id": 0, "set_id": 1})}
    todo = [x for x in db["match_v1_sets"].find({"set_id": {"$in": [s for s, _ in picks if s not in done]}}, {"_id": 0})]
    if limit is not None:
        todo = sorted(todo, key=lambda x: x["set_id"])[:limit]
    from features.witcards.engine.core import BUCKETS
    before = Run.spent_bucket(B)
    cap = min(cap, round(BUCKETS[B] - before, 4))  # root 22 Dec: every paid step re-checks the bucket's remaining amount
    run = Run(f"{B}:{run_name or tag}", cap, B)
    calls = 0
    decks: dict = {}

    def deck_for(x):  # the anchors that can share a round with this set: same chapter, level within +-15 (<= 30, nearest first)
        if x["chapter_id"] not in decks:
            decks[x["chapter_id"]] = [(y["level"], y["anchor"]["text"]) for y in db["match_v1_sets"].find({"chapter_id": x["chapter_id"], "status": "published"}, {"_id": 0, "level": 1, "anchor.text": 1})]
        if "cf" not in decks:  # step 3: a conflict partner is never dealt with this set, so it is not a q4 rival
            decks["cf"] = defaultdict(set)
            for p in db["match_conflicts"].find({"active": True}, {"_id": 0, "a": 1, "b": 1}):
                decks["cf"][p["a"]].add(p["b"]); decks["cf"][p["b"]].add(p["a"])
        if ("ids", x["chapter_id"]) not in decks:
            decks[("ids", x["chapter_id"])] = {y["set_id"]: y["anchor"]["text"] for y in db["match_v1_sets"].find({"chapter_id": x["chapter_id"], "status": "published"}, {"_id": 0, "set_id": 1, "anchor.text": 1})}
        partners = {decks[("ids", x["chapter_id"])].get(o) for o in decks["cf"].get(x["set_id"], ())}
        near = sorted((abs(lv - x["level"]), t) for lv, t in decks[x["chapter_id"]] if abs(lv - x["level"]) <= 15 and t != x["anchor"]["text"] and t not in partners)
        return [t for _, t in near[:30]]
    # 99c fix: keep the caller's priority order (sorting by subject here made the scale pass audit Chemistry first across tiers)
    pos = {s_: i for i, (s_, _) in enumerate(picks)}
    todo.sort(key=lambda x: pos.get(x["set_id"], 0))
    for i in range(0, len(todo), batch):
        part = todo[i:i + batch]
        subj = part[0]["subject"] if len({x["subject"] for x in part}) == 1 else "Physics, Chemistry and Mathematics"
        body = [{"set": x["set_id"], "chapter": x["chapter_id"], "anchor": x["anchor"]["text"], "kind": x["kind"], "level": x["level"], "deck_anchors": deck_for(x),
                 "facts": [{"i": k, "tile": f["text"], "peek": f.get("peek") or ""} for k, f in enumerate(x["fact_pool"])],
                 "source_card": _source(db, x)[:500]} for x in part]
        ask = AUDIT_PROMPT.format(subject=subj)
        if compact:  # only failing tiles come back: output (85 % of the price) shrinks to the problems
            ask = ask[:ask.index("Return JSON only:")] + COMPACT_TAIL.format()
        r = _json(run.ai("text", *PRO, "Reply with JSON only.", ask + "\n\nSETS (each with its own DECK ANCHORS):\n" + json.dumps(body, ensure_ascii=False),
                         est=round(0.0075 * len(part), 4), params=PRO_PARAMS))  # measured: ~$0.0066 per set per call; the guard stops BEFORE a call that would cross the cap
        calls += 1
        got = {v.get("set"): v for v in (r or {}).get("sets") or []}
        for x in part:
            ch = x["chapter_id"]
            v = got.get(x["set_id"])
            if v is None or (compact and v.get("checked_tiles") != len(x["fact_pool"])):
                continue  # no verdict, or (failing-only) the model did not check every tile: not stored, so a later run asks again
            fv = {f.get("i"): f for f in (v.get("fails") if compact else v.get("facts")) or []}
            tiles = []
            for k, f in enumerate(x["fact_pool"]):
                a_ = fv.get(k) or ({"q0": True, "q2": True, "q4": True} if compact else {})
                tiles.append({"fact_id": f["fact_id"], "text": f["text"], "q0": a_.get("q0"), "q2": a_.get("q2"), "better": a_.get("better"),
                              "q4": a_.get("q4"), "also": a_.get("also"), "why": a_.get("why") or ""})
            fails = [t for t in tiles if t["q0"] is False or t["q2"] is False or t["q4"] is False]
            row = {"set_id": x["set_id"], "tag": tag, "chapter_id": ch, "subject": x["subject"], "level": x["level"], "picked": why.get(x["set_id"]),
                   "anchor": x["anchor"]["text"], "anchor_ok": v.get("anchor_ok"), "anchor_why": v.get("anchor_why") or "", "tiles": tiles,
                   "verdict": "fail" if fails or v.get("anchor_ok") is False else "pass", "failed_tiles": len(fails),
                   "model": PRO[1], "batch": len(part), "at": datetime.now(timezone.utc)}
            if sink is not None:
                sink(row)
            else:
                db[AUDIT].update_one({"set_id": x["set_id"], "tag": tag}, {"$set": row}, upsert=True)
    spent = Run.spent_bucket(B) - before
    return {"calls": calls, "sets": len(todo), "spent": round(spent, 4)}


def audit_report(tag: str = "pilot", db=None) -> dict:
    db = db if db is not None else _db()
    rows = list(db[AUDIT].find({"tag": tag}, {"_id": 0}))
    flags = {r["set_id"]: r for r in db[FLAGS].find({"set_id": {"$in": [r["set_id"] for r in rows]}}, {"_id": 0})}
    def rate(xs):
        return {"sets": len(xs), "fail": sum(r["verdict"] == "fail" for r in xs), "fail_rate": round(sum(r["verdict"] == "fail" for r in xs) / len(xs), 3) if xs else None}
    by_pick = defaultdict(list)
    for r in rows:
        by_pick[r["picked"]].append(r)
    q = Counter()
    for r in rows:
        for t in r["tiles"]:
            q["tiles"] += 1
            for k in ("q0", "q2", "q4"):
                q[f"{k}_fail"] += t[k] is False
                q[f"{k}_missing"] += t[k] is None
        q["anchor_fail"] += r.get("anchor_ok") is False
    # agreement: the gates' ambiguity flags (cross_anchor / near_dup) vs the audit's q2/q4 failures, on this sample
    amb = lambda r: any(t["q2"] is False or t["q4"] is False for t in r["tiles"])  # noqa: E731
    gate = lambda r: bool({"cross_anchor", "near_dup"} & set((flags.get(r["set_id"]) or {}).get("gates") or []))  # noqa: E731
    tp = sum(gate(r) and amb(r) for r in rows); fp = sum(gate(r) and not amb(r) for r in rows); fn = sum(amb(r) and not gate(r) for r in rows)
    ex = [{"set_id": r["set_id"], "picked": r["picked"], "anchor": r["anchor"], "anchor_ok": r.get("anchor_ok"), "anchor_why": r.get("anchor_why"),
           "fails": [{k: t[k] for k in ("text", "q0", "q2", "better", "q4", "also", "why")} for t in r["tiles"] if t["q0"] is False or t["q2"] is False or t["q4"] is False]}
          for r in rows if r["verdict"] == "fail"]
    return {"tag": tag, "all": rate(rows), "by_pick": {k: rate(v) for k, v in sorted(by_pick.items())}, "flagged": rate([r for r in rows if r["picked"].startswith("flagged")]),
            "random": rate([r for r in rows if r["picked"].startswith("random")]), "tiles": dict(q),
            "gate_vs_audit_ambiguity": {"both": tp, "gate_only": fp, "audit_only": fn, "precision": round(tp / (tp + fp), 3) if tp + fp else None,
                                        "recall": round(tp / (tp + fn), 3) if tp + fn else None},
            "examples": ex}


# ------------------------------------------------------------------------------------- 99c step 1 + 2: dedupe and conflicts
GENERIC = frozenset("of the a an at in on for to and x = elements element reaction law rule theorem formula definition concept principle "
                    "property properties method effect series".split())
SNAP_DIR = "/app/memory/product/phase99/snapshots"
CHANGES = "/app/memory/product/phase99/changes_99.jsonl"


def akeys(t: str) -> frozenset:
    """an anchor's key words, folded: lower case, hyphens and punctuation split, generic words ('of', 'law', 'elements', a lone x) dropped"""
    import unicodedata
    t = unicodedata.normalize("NFKC", t or "").lower().replace("\u00ad", "")
    # bond / operator signs inside a token stay (C=C is not C≡C); a lone '=' '×' '·' between words is just notation
    return frozenset(w for w in re.findall(r"[\w⁰-⁹₀-₉α-ω°′″=≡≠→⇌−+×·/^]+", t) if w not in GENERIC and w not in {"=", "×", "·", "+", "−", "/", "^"})


def worded(t: str) -> bool:
    """a named anchor ('f-Block Elements'), not a formula ('∫ dx/(x² + a²)'): mostly letters, with a real word"""
    t = (t or "").replace("\u00ad", "")
    chars = [c for c in t if not c.isspace()]
    return bool(chars) and sum(c.isalpha() for c in chars) / len(chars) >= 0.8 and bool(re.search(r"[A-Za-z]{3,}", t))


def compact(t: str) -> str:
    import unicodedata
    t = unicodedata.normalize("NFKC", t or "").lower().replace("\u00ad", "").replace("·", "×")
    return re.sub(r"\s+", "", t)


def synonyms(xs: list) -> tuple:
    """(dups, subs) in one chapter: dups = same key words (one is a reworded copy of the other); subs = one anchor's key words
    all inside the other's (e.g. 'Degree' / 'Degree of a DE'), at least one real word (>= 3 letters) shared"""
    keys = {x["set_id"]: akeys(x["anchor"]["text"]) for x in xs}
    word = {x["set_id"]: worded(x["anchor"]["text"]) for x in xs}  # formulas compare only as whole strings
    flat = {x["set_id"]: compact(x["anchor"]["text"]) for x in xs}
    dups, subs = [], []
    ids = sorted(keys)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            ka, kb = keys[a], keys[b]
            if flat[a] == flat[b]:
                dups.append((a, b))
                continue
            if not ka or not kb or not (word[a] and word[b]):
                continue
            if ka == kb:
                dups.append((a, b))
            elif (ka < kb or kb < ka) and any(len(w) >= 3 for w in (ka & kb)):
                subs.append((a, b))
    return dups, subs


def _snapshot(db, tag: str, set_ids: list, chapter_ids: list) -> str:
    import gzip
    import os
    from bson import json_util
    os.makedirs(SNAP_DIR, exist_ok=True)
    path = f"{SNAP_DIR}/{tag}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')}.json.gz"
    body = {"sets": list(db["match_v1_sets"].find({"set_id": {"$in": set_ids}}, {"_id": 0})), "chapters": list(db["match_v1_chapters"].find({"chapter_id": {"$in": chapter_ids}}, {"_id": 0}))}
    with gzip.open(path, "wt") as g:
        g.write(json_util.dumps(body))
    return path


def _log(rows: list) -> None:
    with open(CHANGES, "a") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")


def dedupe(exam: str = "JEE", db=None, dry: bool = False) -> dict:
    """step 1 ($0): in each chapter, a cluster of anchors with the same key words keeps ONE set (most facts, then the lower
    level, then the set id) and retires the rest (importer path: status retired + refresh_chapter + import log). No tile is
    moved (only audited-pass tiles could be, and the kept set already covers the anchor). Snapshot first; every retire listed."""
    from features.match.store import IMPORTS, refresh_chapter
    db = db if db is not None else _db()
    sets = list(db["match_v1_sets"].find({"status": "published", "exams": exam}, {"_id": 0}))
    by_ch = defaultdict(list)
    for x in sets:
        by_ch[x["chapter_id"]].append(x)
    meta = {x["set_id"]: x for x in sets}
    plan = []
    for ch, xs in sorted(by_ch.items()):
        dups, _ = synonyms(xs)
        parent = {}
        def root(a):
            while parent.get(a, a) != a:
                a = parent[a]
            return a
        for a, b in dups:
            parent[root(a)] = root(b)
        groups = defaultdict(list)
        for a, b in dups:
            for z in (a, b):
                groups[root(z)].append(z)
        for g in groups.values():
            g = sorted(set(g), key=lambda s: (-len(meta[s]["fact_pool"]), meta[s]["level"], s))
            plan.append({"chapter_id": ch, "keep": g[0], "retire": g[1:], "anchors": [meta[s]["anchor"]["text"] for s in g]})
    out = {"clusters": len(plan), "retire": sum(len(p["retire"]) for p in plan), "examples": plan[:12]}
    if dry or not plan:
        return out
    gone = [s for p in plan for s in p["retire"]]
    chs = sorted({p["chapter_id"] for p in plan})
    out["snapshot"] = _snapshot(db, "dedupe", gone + [p["keep"] for p in plan], chs)
    at = datetime.now(timezone.utc)
    for p in plan:
        db["match_v1_sets"].update_many({"set_id": {"$in": p["retire"]}, "status": "published"},
                                         {"$set": {"status": "retired", "retired_by": f"w10-dedupe:{at.isoformat()}", "retire_reason": f"w10 99c dedupe: same anchor as {p['keep']}"}})
    for ch in chs:
        c = refresh_chapter(db, ch)
        db[IMPORTS].insert_one({"batch_id": f"w10-dedupe-{ch}", "at": at, "owner": "w10", "kind": "retire", "reason": "w10 99c: duplicate anchors (same key words)",
                                "retired": [s for p in plan if p["chapter_id"] == ch for s in p["retire"]],
                                "chapters": [{k: c[k] for k in ("chapter_id", "set_count", "content_ceiling", "content_hash")}], "status": "ok"})
    _log([{"at": at.isoformat(), "step": "99c-dedupe", "action": "retire", "set_id": s, "chapter_id": p["chapter_id"], "kept": p["keep"],
           "anchor": meta[s]["anchor"]["text"], "kept_anchor": meta[p["keep"]]["anchor"]["text"], "why": "same anchor key words"} for p in plan for s in p["retire"]])
    return out


def build_conflicts(exam: str = "JEE", db=None, extra: list | None = None) -> dict:
    """step 2 ($0): conflict pairs from the widened synonym gate (subset anchors), strong cross-anchor hits, near-dup anchor
    pairs still published, and every audited q4 / q2 pair ('also' / 'better' names a deck anchor). Upsert into match_conflicts."""
    from features.match.conflicts import CONFLICTS, pair_id
    db = db if db is not None else _db()
    sets = list(db["match_v1_sets"].find({"status": "published", "exams": exam}, {"_id": 0, "set_id": 1, "chapter_id": 1, "level": 1, "anchor": 1, "lookalike_key": 1}))
    live = {x["set_id"]: x for x in sets}
    by_ch = defaultdict(list)
    for x in sets:
        by_ch[x["chapter_id"]].append(x)
    pairs: dict = {}

    def add(a, b, reason, source):
        if a == b or a not in live or b not in live or live[a]["chapter_id"] != live[b]["chapter_id"]:
            return
        k = tuple(sorted((a, b)))
        p = pairs.setdefault(k, {"reasons": set(), "sources": set()})
        p["reasons"].add(reason)
        p["sources"].add(source)
    for ch, xs in by_ch.items():
        dups, subs = synonyms(xs)
        for a, b in dups + subs:
            add(a, b, "synonym anchors", "gate:synonym")
    for r in db[FLAGS].find({"exam": exam}, {"_id": 0, "set_id": 1, "flags": 1}):
        for f in r["flags"]:
            if f["gate"] == "cross_anchor" and f.get("how") == "named":
                add(r["set_id"], f["other"], "a tile names the other anchor", "gate:cross_anchor")
            elif f["gate"] == "near_dup" and f.get("why") == ["anchor"]:
                add(r["set_id"], f["other"], "near-duplicate anchors", "gate:near_dup")
    names = defaultdict(dict)  # chapter -> anchor text (folded) -> set ids
    for x in sets:
        names[x["chapter_id"]].setdefault(" ".join(sorted(akeys(x["anchor"]["text"]))), []).append(x["set_id"])
    for r in [*db[AUDIT].find({}, {"_id": 0, "set_id": 1, "chapter_id": 1, "tiles": 1}), *(extra or [])]:  # P113: + the W12 verdicts (kept in /tmp)
        for t in r["tiles"]:
            for k, other in (("q4", t.get("also")), ("q2", t.get("better"))):
                if t.get(k) is False and other:
                    for o in names[r["chapter_id"]].get(" ".join(sorted(akeys(other))), []):
                        add(r["set_id"], o, f"audit {k}: '{t['text'][:50]}' also answers it", f"audit:{k}")
    now = datetime.now(timezone.utc)
    from pymongo import UpdateOne
    ops = [UpdateOne({"pair_id": pair_id(a, b)}, {"$set": {"pair_id": pair_id(a, b), "chapter_id": live[a]["chapter_id"], "a": a, "b": b,
                                                            "reasons": sorted(p["reasons"]), "sources": sorted(p["sources"]), "active": True},
                                                   "$setOnInsert": {"at": now}}, upsert=True) for (a, b), p in sorted(pairs.items())]
    if ops:
        db[CONFLICTS].bulk_write(ops, ordered=False)
    keep = [pair_id(a, b) for a, b in pairs]
    gone = db[CONFLICTS].update_many({"pair_id": {"$nin": keep}, "chapter_id": {"$in": list(by_ch)}, "active": True,
                                      "sources": {"$ne": "p134b:sibling"}},  # root 30 Dec: reviewed NEET sibling pairs are kept
                                     {"$set": {"active": False}}).modified_count
    db[CONFLICTS].create_index("pair_id", unique=True)
    db[CONFLICTS].create_index([("a", 1), ("b", 1), ("active", 1)])
    by_src = Counter(s for p in pairs.values() for s in p["sources"])
    per_set = Counter(z for k in pairs for z in k)
    return {"pairs": len(pairs), "by_source": dict(by_src), "deactivated": gone, "sets_in_a_pair": len(per_set), "max_pairs_per_set": max(per_set.values()) if per_set else 0}


# ------------------------------------------------------------------------------------------------------- 99c step 4: fixes
REWRITE_PROMPT = """You repair fact tiles of a JEE {subject} tile-matching game. Each item is ONE tile that failed review under its ANCHOR.
Write a replacement tile that is (a) a correct standard NCERT/JEE claim, (b) clearly about THIS anchor and not any RIVAL anchor
listed, (c) short (<= 9 words, plain text, Unicode symbols, no LaTeX, no "...", never restating the anchor's own words), and
(d) supported by the SOURCE CARD: give the exact supporting words copied verbatim from the card as "quote".
If the card cannot support such a tile, return "text": null.
Return JSON only: {{"tiles": [{{"i": <index>, "text": "<new tile or null>", "quote": "<verbatim words from the card>"}}]}}"""


def _norm(t: str) -> str:
    import unicodedata
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", t or "").replace("\u00ad", "").lower()).strip()


def plan_fixes(db) -> dict:
    """from the default-thinking audits: per published set, what to do with each failing tile. q4 alone, with the rival
    mapped to a set of the chapter, is settled by its conflict pair (never dealt together); everything else is rewritten;
    an anchor that fails retires its set."""
    live = {x["set_id"]: x for x in db["match_v1_sets"].find({"status": "published", "exams": "JEE"}, {"_id": 0})}
    names = defaultdict(set)
    for x in live.values():
        names[x["chapter_id"]].add(" ".join(sorted(akeys(x["anchor"]["text"]))))
    plan = {"retire": [], "rewrite": [], "paired": 0}
    rank = {"scale": 0, "val_compact": 1, "pilot": 2}
    best = {}
    for r in db[AUDIT].find({"tag": {"$in": list(rank)}}, {"_id": 0}):
        if r["set_id"] in live and (r["set_id"] not in best or rank[r["tag"]] < rank[best[r["set_id"]]["tag"]]):
            best[r["set_id"]] = r
    for sid, r in best.items():
        x = live[sid]
        if r.get("anchor_ok") is False:
            plan["retire"].append({"set_id": sid, "why": "anchor: " + (r.get("anchor_why") or "not a sound anchor")})
            continue
        facts = {f["fact_id"]: f for f in x["fact_pool"]}
        for t in r["tiles"]:
            if t["fact_id"] not in facts or not (t["q0"] is False or t["q2"] is False or t["q4"] is False):
                continue
            mapped = t.get("also") and " ".join(sorted(akeys(t["also"]))) in names[x["chapter_id"]]
            if t["q0"] is not False and t["q2"] is not False and mapped:
                plan["paired"] += 1
                continue
            plan["rewrite"].append({"set_id": sid, "fact_id": t["fact_id"], "text": t["text"], "q": "q0" if t["q0"] is False else "q2" if t["q2"] is False else "q4",
                                    "why": t.get("why") or "", "rival": t.get("better") or t.get("also")})
    plan["rewrite"].sort(key=lambda w: ({"q0": 0, "q2": 1, "q4": 2}[w["q"]], w["set_id"]))
    return plan


def apply_fixes(cap: float, db=None, bucket: str | None = None, suffix: str = "w10", snap=None, log_to=None) -> dict:
    """rewrite (Pro, from the source card) -> $0 gates -> re-audit the changed sets (q0/q2/q4); a tile that fails again is
    dropped; a set left with < 2 facts is retired. Wrong (q0) tiles the budget cannot reach are dropped (free); q2/q4 ones
    are queued. Snapshot first, every change in changes_99.jsonl; the source Wit Cards are never touched."""
    from features.match.pilot import PRO, _json
    from features.match.store import IMPORTS, refresh_chapter
    from features.witcards.engine import approvals
    from features.witcards.engine.core import BUCKETS, Run
    db = db if db is not None else _db()
    plan = plan_fixes(db)
    live = {x["set_id"]: x for x in db["match_v1_sets"].find({"status": "published", "exams": "JEE"}, {"_id": 0})}
    touched = sorted({w["set_id"] for w in plan["rewrite"]} | {r["set_id"] for r in plan["retire"]})
    B = bucket or AUDIT_BUCKET  # Phase 113 (W12): the launch bucket (Run.guard caps it); W10 kept its own approval
    snap = (snap or _snapshot)(db, "fixes", touched, sorted({live[s]["chapter_id"] for s in touched}))
    cap = min(cap, round(BUCKETS[B] - Run.spent_bucket(B), 4))
    if B == AUDIT_BUCKET:
        approvals.check(f"{AUDIT_BUCKET}-rewrite", AUDIT_BUCKET, cap)
    at = datetime.now(timezone.utc).isoformat()
    run = Run(f"{B}:rewrite:{at[:19]}", cap, B)  # 99c fix: a Run's cap is per name and cumulative - one name per pass
    log, new_text, dropped, queued = [], {}, [], []
    work = plan["rewrite"]
    for i in range(0, len(work), 12):
        part = work[i:i + 12]
        if run.spent() + 0.006 * len(part) > cap * 0.55:  # keep the rest of the money for the re-audit of what changed
            for w in work[i:]:
                (dropped if w["q"] == "q0" else queued).append(w)
            break
        subj = live[part[0]["set_id"]]["subject"]
        body = [{"i": k, "anchor": live[w["set_id"]]["anchor"]["text"], "old_tile": w["text"], "problem": f"{w['q']}: {w['why']}", "rivals": [w["rival"]] if w["rival"] else [],
                 "source_card": _source(db, live[w["set_id"]])[:700]} for k, w in enumerate(part)]
        r = _json(run.ai("text", *PRO, "Reply with JSON only.", REWRITE_PROMPT.format(subject=subj) + "\n\nITEMS:\n" + json.dumps(body, ensure_ascii=False), est=round(0.006 * len(part), 4)))
        got = {t.get("i"): t for t in (r or {}).get("tiles") or []}
        for k, w in enumerate(part):
            t = got.get(k) or {}
            txt, quote = (t.get("text") or "").strip(), (t.get("quote") or "").strip()
            x = live[w["set_id"]]
            ok = (txt and quote and _norm(quote) in _norm(_source(db, x)) and tilefit.fits(txt) and not lint.fact_flags(txt)
                  and lint.akey(txt) not in {lint.akey(f["text"]) for f in x["fact_pool"]} and lint.akey(txt) != lint.akey(x["anchor"]["text"]))
            if ok:
                new_text[(w["set_id"], w["fact_id"])] = (txt, quote)
            else:
                dropped.append(w)
    # apply: rewrites (new fact id, so learning stats never mix the old and new tile), drops
    changed = defaultdict(list)
    for (sid, fid), (txt, quote) in new_text.items():
        changed[sid].append(("rewrite", fid, txt, quote))
    for w in dropped:
        changed[w["set_id"]].append(("drop", w["fact_id"], None, None))
    model = PRO[1]  # P113: the rewrite id suffix has no hyphen - the schema's fact id tail is [A-Za-z0-9]+ (the 3 malformed "-w10" ids)
    for sid, ops in changed.items():
        x = live[sid]
        pool = []
        for f in x["fact_pool"]:
            op = next((o for o in ops if o[1] == f["fact_id"]), None)
            if op is None:
                pool.append(f)
            elif op[0] == "rewrite":
                pool.append({**f, "fact_id": f["fact_id"] + suffix, "text": op[2], "source_quote": op[3], "verify": {"ok": True, "by": f"w10-rewrite:{model}"}})
                log.append({"at": at, "step": "99c-fix", "action": "rewrite", "set_id": sid, "fact_id": f["fact_id"], "old": f["text"], "new": op[2], "why": next(w for w in work if w["set_id"] == sid and w["fact_id"] == f["fact_id"])["why"]})
            else:
                log.append({"at": at, "step": "99c-fix", "action": "drop", "set_id": sid, "fact_id": f["fact_id"], "old": f["text"], "why": "failed review; no sound rewrite"})
        db["match_v1_sets"].update_one({"set_id": sid}, {"$set": {"fact_pool": pool, "w10_fixed_at": at}})
    # re-audit what was rewritten; a rewritten tile that fails again is dropped
    re_ids = sorted({sid for (sid, _) in new_text})
    left = round(cap - run.spent(), 4)
    if re_ids and left > 0.1:
        try:
            audit([(s, "recheck") for s in re_ids], cap=left, tag="recheck", batch=24, run_name=f"recheck:{at[:19]}", bucket=B, done_ids=set())
        except Exception as e:
            print("recheck stopped:", str(e)[:100])
    for r in db[AUDIT].find({"tag": "recheck", "set_id": {"$in": re_ids}}, {"_id": 0}):
        bad = {t["fact_id"] for t in r["tiles"] if t["fact_id"].endswith(suffix) and (t["q0"] is False or t["q2"] is False or t["q4"] is False)}
        if bad:
            x = db["match_v1_sets"].find_one({"set_id": r["set_id"]}, {"_id": 0, "fact_pool": 1})
            db["match_v1_sets"].update_one({"set_id": r["set_id"]}, {"$set": {"fact_pool": [f for f in x["fact_pool"] if f["fact_id"] not in bad]}})
            log += [{"at": at, "step": "99c-fix", "action": "drop", "set_id": r["set_id"], "fact_id": b, "why": "rewrite failed the re-audit"} for b in sorted(bad)]
    unchecked = [s for s in re_ids if not db[AUDIT].find_one({"tag": "recheck", "set_id": s, "at": {"$gte": datetime.fromisoformat(at)}}, {"_id": 1})]
    for sid in unchecked:  # root: a rewrite that did not pass the recheck is dropped - an unrechecked one too
        x = db["match_v1_sets"].find_one({"set_id": sid}, {"_id": 0, "fact_pool": 1})
        gone = [f["fact_id"] for f in x["fact_pool"] if (sid, f["fact_id"][:-len(suffix)]) in new_text and f["fact_id"].endswith(suffix)]
        db["match_v1_sets"].update_one({"set_id": sid}, {"$set": {"fact_pool": [f for f in x["fact_pool"] if f["fact_id"] not in gone]}})
        log += [{"at": at, "step": "99c-fix", "action": "drop", "set_id": sid, "fact_id": b, "why": "rewrite not rechecked (budget)"} for b in gone]
    # retire: failed anchors, and sets left with fewer than 2 facts
    retire = {r["set_id"]: r["why"] for r in plan["retire"]}
    for sid in changed:
        n = len((db["match_v1_sets"].find_one({"set_id": sid}, {"_id": 0, "fact_pool": 1}) or {}).get("fact_pool") or [])
        if n < 2:
            retire.setdefault(sid, f"only {n} fact(s) left after the review")
    for sid, why in retire.items():
        if B == AUDIT_BUCKET:
            db["match_v1_sets"].update_one({"set_id": sid, "status": "published"}, {"$set": {"status": "retired", "retired_by": f"w10-fix:{at}", "retire_reason": "w10 99c: " + why}})
        else:  # Phase 113: never deleted or retired - quarantined (hidden, kept, reversible)
            db["match_v1_sets"].update_one({"set_id": sid, "status": "published"}, {"$set": {"status": "quarantined", "quarantined_by": f"{suffix}-fix:{at}", "quarantine_reason": why}})
        log.append({"at": at, "step": f"{suffix}-fix", "action": "retire" if B == AUDIT_BUCKET else "quarantine", "set_id": sid, "anchor": live[sid]["anchor"]["text"], "why": why})
    chs = sorted({live[s]["chapter_id"] for s in set(changed) | set(retire)})
    for ch in chs:
        c = refresh_chapter(db, ch)
        db[IMPORTS].insert_one({"batch_id": f"w10-fix-{ch}", "at": datetime.now(timezone.utc), "owner": "w10", "kind": "fix", "reason": "w10 99c: audit fixes",
                                "chapters": [{k: c[k] for k in ("chapter_id", "set_count", "content_ceiling", "content_hash")}], "status": "ok"})
    (log_to or _log)(log)
    acts = Counter(r["action"] for r in log)
    return {"snapshot": snap, "planned_rewrites": len(work), "paired_by_conflicts": plan["paired"], "rewritten": acts["rewrite"], "dropped": acts["drop"],
            "retired": acts["retire"], "queued_q2_q4": len(queued), "unrechecked_rewrites": len(unchecked), "spent": round(run.spent(), 4), "chapters": len(chs)}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["gates"]:
        ex = a[a.index("--exam") + 1] if "--exam" in a else "JEE"
        s = gates(ex)
        print(json.dumps({k: s[k] for k in ("sets", "flagged_any", "flagged_excluding_question_sourced", "by_gate", "cross_anchor_named", "open_reports", "paused")}, indent=1))
    elif a[:1] == ["dedupe"]:
        print(json.dumps(dedupe(dry="--dry" in a), indent=1, ensure_ascii=False, default=str))
    elif a[:1] == ["conflicts"]:
        print(json.dumps(build_conflicts(), indent=1))
    elif a[:1] == ["calibrate"]:  # step 4: the 150 pilot sets again at LOW thinking (<= $0.40 incl.), 24 per call
        ps = [(r["set_id"], r["picked"]) for r in _db()[AUDIT].find({"tag": "pilot"}, {"_id": 0, "set_id": 1, "picked": 1})]
        print(json.dumps(audit(ps, cap=0.40, tag="cal_low", batch=24, params={"thinking_level": "low"}), indent=1))
    elif a[:1] == ["validate"]:  # failing-only output on 48 pilot sets (every set the pilot failed on q0/q2 first), default thinking
        d = _db()
        rows = list(d[AUDIT].find({"tag": "pilot"}, {"_id": 0, "set_id": 1, "picked": 1, "tiles": 1}))
        hard = sorted(r["set_id"] for r in rows if any(t["q0"] is False or t["q2"] is False for t in r["tiles"]))
        rest = sorted(r["set_id"] for r in rows if r["set_id"] not in hard)
        import random
        ps = [(x, "val") for x in (hard + random.Random(4).sample(rest, 48 - len(hard)))[:48]]
        print(json.dumps(audit(ps, cap=0.20, tag="val_compact", batch=16, compact=True), indent=1))
    elif a[:1] == ["fixplan"]:
        p_ = plan_fixes(_db())
        print(json.dumps({"retire": len(p_["retire"]), "rewrite": len(p_["rewrite"]), "paired": p_["paired"], "by_q": dict(Counter(w["q"] for w in p_["rewrite"]))}))
    elif a[:1] == ["fix"]:
        print(json.dumps(build_conflicts(), indent=1))  # the audit's q4 / q2 pairs first (free)
        from features.witcards.engine.core import BUCKETS, Run
        print(json.dumps(apply_fixes(cap=round(BUCKETS[AUDIT_BUCKET] - Run.spent_bucket(AUDIT_BUCKET), 4)), indent=1, default=str))
        print(json.dumps(build_conflicts(), indent=1))
    elif a[:1] == ["scale"]:  # root 22 Dec: default thinking, per-tile output; flagged -> unflagged L1-30 -> L31-60 -> rest; audit total <= $8.00
        from features.witcards.engine.core import Run
        d = _db()
        done = {r["set_id"] for r in d[AUDIT].find({"tag": {"$in": ["pilot", "val_compact", "scale"]}}, {"_id": 0, "set_id": 1})}
        live = list(d["match_v1_sets"].find({"status": "published", "exams": "JEE"}, {"_id": 0, "set_id": 1, "level": 1}))
        fl = {r["set_id"]: r for r in d[FLAGS].find({"exam": "JEE"}, {"_id": 0, "set_id": 1, "gates": 1, "flags": 1})}
        def rank(x):
            r = fl.get(x["set_id"])
            if r:
                strong = any(f.get("how") == "named" for f in r["flags"])
                return (0, 0 if strong else 1 if "near_dup" in r["gates"] else 2 if "cross_anchor" in r["gates"] else 3, x["level"], x["set_id"])
            return (1 if x["level"] <= 30 else 2 if x["level"] <= 60 else 3, 0, x["level"], x["set_id"])
        order = [x["set_id"] for x in sorted(live, key=rank) if x["set_id"] not in done]
        wk, nw = (int(a[a.index("--worker") + 1]), int(a[a.index("--of") + 1])) if "--worker" in a else (0, 1)
        order = order[wk::nw]  # parallel workers: disjoint slices of the same priority order, each 1/n of the room
        tier = {x["set_id"]: ("flagged" if x["set_id"] in fl else "L1-30" if x["level"] <= 30 else "L31-60" if x["level"] <= 60 else "L61+") for x in live}
        lim = float(a[a.index("--limit-total") + 1]) if "--limit-total" in a else 8.00  # root 22 Dec: 99c pass $8.00; second pass up to the $14 W10 bucket minus the fix reserve
        room = round(lim - Run.spent_bucket(AUDIT_BUCKET), 4)
        print("to audit", len(order), "room", room)
        for attempt in (1, 2):  # a set without a valid verdict is asked once more
            left = [s for s in order if not d[AUDIT].find_one({"set_id": s, "tag": "scale"}, {"_id": 1})]
            room = round((lim - Run.spent_bucket(AUDIT_BUCKET)) / nw, 4)
            if room < 0.2 or not left:
                break
            try:
                print(json.dumps(audit([(s, "scale:" + tier[s]) for s in left], cap=room, tag="scale", batch=24, run_name=f"scale{wk}" + (a[a.index("--pass") + 1] if "--pass" in a else ""))))
            except Exception as e:  # the cap guard: stop, the rest is queued
                print("stopped:", str(e)[:120])
                break
        if nw > 1 and wk != 0:
            sys.exit(0)  # worker 0 writes the queue file
        got = {r["set_id"] for r in d[AUDIT].find({"tag": {"$in": ["pilot", "val_compact", "scale"]}}, {"_id": 0, "set_id": 1})}
        q = Counter(tier[s] for s in tier if s not in got)
        json.dump({"audited": len(got & set(tier)), "published": len(tier), "queued": dict(q), "queued_total": sum(q.values())},
                  open("/app/memory/product/phase99/audit_queue_99c.json", "w"), indent=1)
        print("queued", dict(q))
    elif a[:1] == ["pilot"]:  # 99b: python -m features.match.w10 pilot  (<= $1.20, bucket match-jee-w10-audit)
        ps = pick()
        lim = int(a[a.index("--limit") + 1]) if "--limit" in a else None
        bt = int(a[a.index("--batch") + 1]) if "--batch" in a else 10
        print(json.dumps(audit(ps, cap=1.20, tag="pilot", limit=lim, batch=bt), indent=1))
        rep = audit_report("pilot")
        json.dump(rep, open("/app/memory/product/phase99/audit_pilot_99b.json", "w"), indent=1, ensure_ascii=False, default=str)
        print(json.dumps({k: rep[k] for k in ("all", "flagged", "random", "by_pick", "tiles", "gate_vs_audit_ambiguity")}, indent=1))
    else:
        print(__doc__)
