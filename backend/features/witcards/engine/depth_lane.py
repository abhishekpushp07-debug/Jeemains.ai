"""Root (iteration 98, GO): the Biology depth lane. Spends only from 'biology-depth' ($40). Separate supervised lane; breadth keeps
its own lanes. Chapters in NEET-weight order (bio_targets: NCERT length x NEET weight), each deepened only once it is live.

Per chapter, in batches of <= BATCH cards until the chapter reaches its target:
  section-balanced plan (each NCERT section's share of the target by text length, minus its live cards)
  -> rollout.topup (planning dedup gate incl. same-structure/different-facet, NCERT-grounded drafting, verification, figures
     kit -> web >= 8 -> key-fact face, import)
  -> unique_gate.fact_check (fact-level dedup vs older cards, <= $0.05)
  -> numfix on the chapter (NCERT-only numbers, Unicode-safe, <= $0.10)
  -> pyqlink (strict 'Asked in' links, <= $0.05)
The postgate lane then runs the $0 audit + number labelling on the new cards.
Run: python3 -m features.witcards.engine.watchdog depthbio -- python3 -m features.witcards.engine.depth_lane"""
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timezone

from . import bio_targets as T
from . import rollout as R
from .core import CapReached, Run, db

# root (iteration 104, decision 1): the same coverage-driven lane fills the four short JEE Maths chapters from 'maths-fill' to 90 %.
BUCKET = os.environ.get("WC_DEPTH_BUCKET", "biology-depth")
SUFFIX = "" if BUCKET == "biology-depth" else "_" + BUCKET
COVER_PREFIX = "cover" if BUCKET == "biology-depth" else "mathfill"


def _cover_prefix() -> str:
    """The coverage run's ledger prefix follows the CURRENT bucket (the JEE fill runner switches bucket per chapter)."""
    return {"biology-depth": "cover", "maths-fill": "mathfill"}.get(BUCKET, f"{BUCKET}-cover")
PER_CARD = 0.0145
CHEM_CH_CAP = 6.0  # root (20 Dec): Chemistry hard cap a chapter; stop rule in deepen()
JEE_FILL = ("chem-fill", "phy-fill", "math-fill2")  # owner-topup-100: full figure ladder, $0.025 / card, batches of 60
BATCH = 80
REFILL = ("neet-bio-12-sexual-reproduction-in-flowering-plants", "neet-bio-12-reproductive-health")
DONE_AT = float(os.environ.get("WC_DEPTH_DONE_AT", "0.95"))  # root: a chapter is done at >= 95 % of its NCERT facts covered
OVERDRAFT = 1.15  # the planning gate drops restatements before drafting; this covers the post-draft rejects
OUT = "/app/memory/product/phase62/depth_progress" + SUFFIX + ".json"
KEYERR = re.compile(r"Daily spend limit|[Oo]ut of balance|[Ii]nsufficient (balance|credits?)|[Bb]udget has been exceeded|budget_exceeded|CANARY-FAILED")


def live_n(ch: str) -> int:
    return db()["witcards"].count_documents({"chapter_id": ch, "hidden": {"$ne": True}})


def plan(ch: str, target: int, batch: int) -> dict:
    from . import gold as G
    p = R.run_chapter(ch, 1, PER_CARD, only_prep=True)
    tags = G.ncert_tags(None, G.BOOK)
    live = Counter(d["ncert"] for d in db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}}, {"ncert": 1}))
    lens = {k: len(p["secs"].get(sec) or "") for k, sec in G.SEC.items()}
    tot = sum(lens.values()) or 1
    want = {k: max(0, round(target * lens[k] / tot) - live.get(tags.get(G.SEC[k]), 0)) for k in G.SEC}
    need = sum(want.values()) or 1
    scale = min(1.0, batch / need)
    extra = {}
    for k, n in want.items():
        n = round(n * scale * OVERDRAFT)
        if n:
            sec = G.SEC[k]
            extra[k] = {"n": n, "section": sec, "name": tags.get(sec, sec).split(", ", 1)[-1], "sub": G.SUBTOPIC_OF.get(k)}
    return extra


STATE = "/app/memory/product/phase62/depth_state" + SUFFIX + ".json"  # the batch in flight: resume runs only its missing steps (cached, no double pay)


def _save(state: dict | None):
    if state is None:
        if os.path.exists(STATE):
            os.remove(STATE)
        return
    json.dump(state, open(STATE, "w"), indent=1, default=str)


def _post(ch: str, since: datetime, state: dict) -> dict:
    """The after-import steps of a batch, each recorded as done so a restart never repeats a finished one."""
    from . import numfix, pyqlink
    from . import verify as V
    from .unique_gate import fact_check
    out = state.setdefault("out", {})
    tag = since.strftime("%m%d%H%M")  # caps are per batch; a resumed batch keeps its tag (cached answers, same ledger)
    if "fact" not in state["done"]:
        from .approvals import check
        check(f"factcheck-{ch}", BUCKET, 0.05)
        out["fact"] = len(fact_check(ch, since, cap=0.05, apply=True, tag=tag, bucket=BUCKET)["same"])
        state["done"].append("fact"); _save(state)
    if state.get("final") is False:  # a coverage batch: number fixes + "Asked in" run ONCE per chapter (they scan the whole chapter)
        return out
    if "numfix" not in state["done"]:
        effort = V.EFFORT
        out["numfix"] = numfix.main(0.10, only=[ch], bucket=BUCKET, run_name=f"numfix-depth-{ch}-{tag}")
        V.EFFORT = effort  # numfix verifies at low thinking; drafting keeps the rollout's own level
        state["done"].append("numfix"); _save(state)
    if SUFFIX and "pyq" not in state["done"]:
        state["done"].append("pyq")  # iteration 104: NEET PYQs link only to Biology chapters
    if "pyq" not in state["done"]:
        from .approvals import check
        pn = f"pyq-depth-{ch}-{tag}{state.get('pyq_retry', '')}"  # iteration 103: a retry after a fixed canary failure gets its own run
        check(pn, BUCKET, 0.10)  # root: every paid step checks its approval before the first call
        out["pyq"] = pyqlink.link(ch, Run(pn, 0.10, bucket=BUCKET), True).get("linked")
        state["done"].append("pyq"); _save(state)
    return out


_T0 = __import__("time").time()


def _code_changed() -> bool:
    import glob
    return any(os.path.getmtime(f) > _T0 for f in glob.glob("/app/backend/features/witcards/engine/*.py"))


def _depth_usd() -> float:
    """What the biology-depth bucket has really spent (the ledger), so cost per card counts only new money, never cached replays."""
    return sum(x.get("usd") or 0 for x in db()["wc_spend"].find({"bucket": BUCKET, "kind": {"$nin": ["reservation", "owner-reservation"]}}, {"usd": 1}))


BASE = "/app/memory/product/phase62/depth_chapter_base" + SUFFIX + ".json"  # per chapter: cards / coverage / time at the start, kept across restarts


def _ch_usd(ch: str, since: str) -> float:
    """New money this chapter has spent since its depth start (facts, coverage, drafting, numfix, "Asked in"), from the ledger."""
    return sum(x.get("usd") or 0 for x in db()["wc_spend"].find({"bucket": BUCKET, "chapter": {"$regex": re.escape(ch)}, "at": {"$gte": since},
                                                                 "kind": {"$nin": ["reservation", "owner-reservation"]}}, {"usd": 1}))


def _mix(ch: str, since: str) -> dict:
    """The visual mix of the cards depth added to the chapter (root: reported per deepened chapter)."""
    out = Counter()
    for c in db()["witcards"].find({"chapter_id": ch, "hidden": {"$ne": True}, "created_at": {"$gte": datetime.fromisoformat(since)}},
                                   {"_id": 0, "figure.kind": 1, "figure.family": 1, "figure.spec.callout": 1}):
        f = c.get("figure") or {}
        fam = f.get("family") or ""
        out["highlight" if (f.get("spec") or {}).get("callout") else "cardface" if fam == "cardface" else
            "photo" if f.get("kind") in ("photo", "web", "free") or fam == "photo" else "text diagram" if fam in
            ("flow", "compare", "tree", "venn", "cycle", "timeline") else "kit template" if f.get("kind") == "kit" else "other"] += 1
    return dict(out)


def deepen(ch: str, target: int = 0) -> dict:
    """Coverage-driven (root, iteration 98): facts once per chapter -> covered/uncovered -> cards only for uncovered facts, until
    >= DONE_AT of the chapter's facts are covered or two batches in a row add < 5 cards. The card count is what coverage needs."""
    from . import factplan as FP
    from . import gold as G
    st = {"chapter": ch, "before": live_n(ch), "batches": [], "spent": 0.0}
    usd0 = _depth_usd()
    st["start"] = datetime.now(timezone.utc).replace(tzinfo=None).isoformat()
    old = json.load(open(STATE)) if os.path.exists(STATE) else None
    if old and old.get("ch") == ch:  # a restart mid-batch: finish only the steps that did not run
        print("DEPTH-RESUME", ch, "done", old["done"], flush=True)
        _post(ch, datetime.fromisoformat(str(old["since"])), old)
        _save(None)
    p = R.run_chapter(ch, 1, PER_CARD, only_prep=True)
    tags = G.ncert_tags(None, G.BOOK)
    facts = (FP.extract(ch, p["secs"], dict(G.SEC), bucket=BUCKET, run_name=None if BUCKET == "maths-fill" else f"{BUCKET}-facts-{ch}", cap=0.12 if BUCKET == "maths-fill" else 0.40)
             if SUFFIX else FP.extract(ch, p["secs"], dict(G.SEC)))
    FP.coverage(ch, facts, f"n{live_n(ch)}", bucket=BUCKET, prefix=_cover_prefix())  # tag = the live card set, so a restart re-reads cached yes/no answers (no re-pay)
    bases = json.load(open(BASE)) if os.path.exists(BASE) else {}
    if ch not in bases:
        bases[ch] = {"before": st["before"], "coverage_before": FP.share(facts), "start": st["start"]}
        json.dump(bases, open(BASE, "w"), indent=1)
    st.update(bases[ch])
    st["facts"] = len(facts)
    print("DEPTH-FACTS", ch, len(facts), "covered now", FP.share(facts), "at depth start", st["coverage_before"], flush=True)
    while FP.share(facts) < DONE_AT:
        from .watchdog import held_exit
        held_exit()  # root (20 Dec): a hold file stops the lane here, at a batch boundary with state saved
        if _code_changed():  # a batch boundary (state saved): pick up kit / ladder fixes in a fresh process, nothing re-paid
            print("DEPTH-RELOAD code changed since start", flush=True)
            sys.exit(75)
        n0, usd_b, c0 = live_n(ch), _depth_usd(), FP.share(facts)
        if BUCKET == "chem-fill" and _ch_usd(ch, st["start"] + "+00:00") >= CHEM_CH_CAP:  # root (20 Dec): hard $6 a chapter
            st["stopped"] = f"chapter cap ${CHEM_CH_CAP}"
            break
        briefs = FP.groups(facts, BATCH)
        if not briefs:
            break
        extra = {k: {"n": len(v), "section": G.SEC[k], "name": re.sub(r"^\d+(?:\.\d+)*\s+", "", tags.get(G.SEC[k], G.SEC[k]).split(", ", 1)[-1]), "sub": G.SUBTOPIC_OF.get(k)}
                 for k, v in briefs.items()}
        from .approvals import check
        check(f"depth-topup-{ch}", BUCKET, round(sum(v["n"] for v in extra.values()) * PER_CARD, 4))
        since = datetime.now(timezone.utc).replace(tzinfo=None)
        state = {"ch": ch, "since": since.isoformat(), "done": [], "final": False}
        _save(state)
        G.PLAN_FACTS = briefs
        ftype = {x["fact"]: x.get("type", "") for x in facts}
        G.PLAN_TYPES = {br: ftype.get(br.split(" | ")[0], "") for v in briefs.values() for br in v}
        from . import figladder
        G.DEPTH_DG = figladder.diagrams(ch)  # root (iteration 98): highlight variants of the chapter's verified kit diagrams first
        G.FULL_LADDER = BUCKET in JEE_FILL  # owner (iteration 104): 'aesthetic appealing' - the full kit / web ladder for JEE fill
        try:
            r = R.topup(ch, extra, PER_CARD, bucket=BUCKET)
        finally:
            G.PLAN_FACTS, G.PLAN_TYPES, G.DEPTH_DG, G.FULL_LADDER = {}, {}, {}, False
        state["done"].append("topup"); _save(state)
        out = _post(ch, since, state)
        _save(None)
        aimed = {p.strip() for v in briefs.values() for br in v for p in br.split(" | ")}
        FP.coverage(ch, facts, f"n{live_n(ch)}", bucket=BUCKET, prefix=_cover_prefix(), only=aimed if SUFFIX else None)
        b = {"briefs": sum(len(v) for v in briefs.values()), "plan_gate_dropped": r.get("plan_gate_dropped", 0),
             "drafted": r.get("added", 0), "draft_dropped": r.get("dropped", 0), "fact_dedup_retired": out["fact"],
             "added": live_n(ch) - n0, "coverage": FP.share(facts), "planned_figures": dict(figladder.LAST_MIX), "spent": round(_depth_usd() - usd_b, 4)}
        st["batches"].append(b)
        print("DEPTH", ch, json.dumps(b), flush=True)
        st["empty"] = st.get("empty", 0) + 1 if b["added"] < 5 else 0
        if st["empty"] >= 2:
            break  # what is left did not turn into new cards twice: treat the remainder as covered/trivial at card granularity
        if BUCKET == "chem-fill":  # root (20 Dec) Chemistry stop rule, the Biology spirit: stop when a batch no longer pays
            pts = (b["coverage"] - c0) * 100
            st["low"] = st.get("low", 0) + 1 if pts < 1.5 else 0
            b["points"], b["usd_per_point"] = round(pts, 2), round(b["spent"] / max(0.01, pts), 3)
            why = ("two batches in a row under +1.5 coverage points" if st["low"] >= 2 else
                   f"marginal ${b['usd_per_point']} per coverage point > $0.60" if b["usd_per_point"] > 0.60 else
                   f"chapter cap ${CHEM_CH_CAP}" if _ch_usd(ch, st["start"] + "+00:00") >= CHEM_CH_CAP else "")
            if why:
                st["stopped"] = why
                print("DEPTH-STOP", ch, why, flush=True)
                break
    start = datetime.fromisoformat(st.get("start") or datetime.now(timezone.utc).replace(tzinfo=None).isoformat())
    fin = {"ch": ch, "since": start.isoformat(), "done": ["topup", "fact"], "final": True}
    _save(fin)
    out = _post(ch, start, fin)  # once per chapter: NCERT number fixes + strict "Asked in" links over the whole chapter
    _save(None)
    st["numfix"], st["asked_in_cards"] = (out.get("numfix") or {}).get("report"), out.get("pyq")
    st["after"], st["coverage_after"] = live_n(ch), FP.share(facts)
    st["visual_mix"] = _mix(ch, st["start"])
    st["spent"] = round(_ch_usd(ch, st["start"] + "+00:00"), 4)  # facts + coverage + drafting + numfix + asked-in, new money only
    st["cost_per_card"] = round(st["spent"] / max(1, st["after"] - st["before"]), 4)
    return st


def main():
    done = json.load(open(OUT)) if os.path.exists(OUT) else []
    seen = {d["chapter"] for d in done}
    order = sorted(T.targets().items(), key=lambda kv: -kv[1])  # NEET-weight order only (the targets are no longer goals)
    first = [kv for kv in order if kv[0] in REFILL]  # root (iteration 98): chapters whose ungrounded cards were retired are refilled next
    for ch, target in first + [kv for kv in order if kv[0] not in REFILL]:
        if ch in seen or live_n(ch) < 30:  # deepened only once live in breadth
            continue
        try:
            st = deepen(ch, target)
        except CapReached as e:
            print("DEPTH-CAP", ch, str(e)[:160], flush=True)
            sys.exit(42)
        except Exception as e:  # noqa: BLE001
            if KEYERR.search(str(e)):
                print("KEY-ERROR", ch, str(e)[:160], flush=True)
                sys.exit(42)  # stop safely, never a retry loop
            raise
        done.append(st)
        json.dump(done, open(OUT, "w"), indent=1)
        print("DEPTH-DONE", ch, st["before"], "->", st["after"], "facts", st["facts"], "coverage", st["coverage_before"], "->",
              st["coverage_after"], "spent", st["spent"], "per card", st["cost_per_card"], "chapters", len(done), flush=True)


if __name__ == "__main__":
    from .supervised import require
    require("depth_lane")
    main()
