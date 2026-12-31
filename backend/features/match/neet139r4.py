"""Phase 139 STEPS C + D (root, 31 Dec): NEET Match round 4. Writer Opus 5.5 -> Haiku 5.5 first pass -> Sonnet 5.5 strict (tiered)
-> the v2 NEET-plus tile check (tilecheck139.gate) on every new set; direct Emergent only, bucket neet-match-emergent-r4, cap $25.
New sets are a separate PENDING release (status "pending", not in any pack) until the builder's hand review publishes them, so
root's running review sample stays stable. Order: p-Block to >= 10 live -> Physics (round-3 yield diagnosis; <= $2 pilot on the
two nearest chapters; then nearest-to-playable) -> the remaining Chemistry and Zoology chapters. One chapter per process
(litellm leaks threads per asyncio.run).
    cd /app/backend && set -a && . ./.env && set +a && python3 -m features.match.neet139r4 next|status|publish <ids.json>
Round-3 Physics diagnosis (side log): 254 of 597 guard drops were "too few content words" - unit / direction / formula tiles such as
"SI unit: N m² C⁻¹", "Makes p parallel to E", "Field is conservative"; Physics live sets cost ~$0.17 each vs ~$0.08 elsewhere.
Fix: PHYS_RELAX (>= 2 content words, or a formula, passes for Physics; the tile check drops worked-example numbers) + the writer note.
"""
import json
import sys
from pathlib import Path

from features.match import neet134b as W

import os
CHEMREUSE = os.environ.get("NEET_ROUND") == "chemreuse"  # user-approved JEE->NEET Chemistry reuse: own bucket, $13 cap
R5 = os.environ.get("NEET_ROUND") == "r5" or CHEMREUSE  # phase 139 round 5 (owner REQ-13915): the 16 NEET Physics chapters at 0 live, $20
HERE = Path("/app/memory/product/phase139/work/" + ("chemreuse" if CHEMREUSE else "r5" if R5 else "r4"))
PLAN = HERE / "plan.json"
PBLOCK = "neet-chem-12-p-block-elements"
HR = "p139 chem-reuse hand review" if CHEMREUSE else "p139 r5 hand review" if R5 else "p139 r4 hand review"
R5_TARGET, R5_FIRST = 12, 1.2  # aim 12 so hand-review refusals still leave >= 10; first pass $1.20 a chapter, then a top-up pass
SLICES = {"physics5": 19.25, "physics5_topup": 19.25, "pblock": 4.5, "physics_pilot": 2.0, "physics": 10.5, "chem_zoo": 7.0}  # p-Block 3 -> 4.5 after the guard fix (see GUARD_FIX)  # + the $0.75 reserve = $24.75 of $25
PHYS_NOTE = """
- Physics: a unit, direction, condition or formula tile is fine ("SI unit: N m² C⁻¹", "Torque ⟂ to p and E", "Field is
  conservative"), but never a worked-example number (a specific body's mass, charge or answer) or a many-digit constant."""
PB_NOTE = """
- p-Block (owner rule): write group trends, anomalous first-element behaviour, oxidation states, inert-pair effect, and the standard
  compounds that show them: hydrides, halides, oxides, oxoacids (structures, acidity), interhalogens, xenon fluorides/oxides,
  allotropes. Never industrial process steps or conditions (Ostwald, Haber, Contact), lab preparation recipes or uses lists."""


# GUARD_FIX (31 Dec, after $2.29 of p-Block gave 0 sets): Opus wrote sound trend/compound tiles, but 86 died on "too few content
# words" (symbol tiles), 66 on a weak lead ("Has ...", "Unlike ..."), and the strict checker judged old-NCERT cards "as NCERT states
# it". Fixes: the symbol relax covers Chemistry too; the writer note forbids weak leads; the checker note sets the NEET-plus scope.
SCOPE_NOTE = """
- SCOPE (NEET 2026, owner policy): a source card may be the pre-2023 NCERT edition or a standard source beyond NCERT inside the NMC
  syllabus. correct = true by standard textbook chemistry, biology or physics; never mark a tile wrong or ungrounded only because the
  current rationalised NCERT does not print it - judge it against its source card."""
LEAD_NOTE = """
- Never start a tile with Has, Is, Are, Unlike, Like, It, Also, Only, Both or The: write "Two C–C bond lengths", "Permanent, unlike SO₂"."""


def setup():
    W.BUCKET, W.CAP, W.REL, W.WORK = ("neet-match-chem-reuse", 13.0, "p139-neet-chemreuse", HERE) if CHEMREUSE else ("neet-match-emergent-r5", 20.0, "p139-neet-r5", HERE) if R5 else ("neet-match-emergent-r4", 25.0, "p139-neet-r4", HERE)
    W.WRITER_MODEL, W.PENDING, W.PHYS_RELAX, W.LIVE_ST = W.OPUS, True, True, ["published", "pending"]
    W.WRITER_LIMITS = W.WRITER_LIMITS.replace("Every tile must be a fact the NCERT chapter itself teaches.",
                                              "Every tile must be a fact its source card states (NCERT, or in-syllabus beyond NCERT).")
    if SCOPE_NOTE not in W.CHECKER_NOTE:
        W.CHECKER_NOTE += SCOPE_NOTE
        W.WRITER_LIMITS += LEAD_NOTE
    HERE.mkdir(parents=True, exist_ok=True)


def _live(ch: str) -> int:
    return W.db()[W.SETS].count_documents({"chapter_id": ch, "status": {"$in": ["published", "pending"]}})


def queue() -> list:
    """[(slice, chapter, subject, target, budget)] in root's order"""
    d, order = W.db(), dict(W.chapter_order())
    if R5:  # nearest-to-yield first: the chapters with the most source cards
        # after the JEE->NEET reuse (jee2neet139) only the Physics chapters still under target get written
        zero = [(ch, s) for ch, s in order.items() if s == "Physics" and _live(ch) < R5_TARGET]
        zero.sort(key=lambda x: -len(W.cards(d, x[0])))
        return [("physics5", ch, s, R5_TARGET, R5_FIRST) for ch, s in zero] + [("physics5_topup", ch, s, R5_TARGET, 0.9) for ch, s in zero]
    low = sorted([(ch, s) for ch, s in order.items() if _live(ch) < W.MIN_LIVE], key=lambda x: -_live(x[0]))
    phys = [x for x in low if x[1] == "Physics"]
    del d
    q = [("pblock", PBLOCK, "Chemistry", 12, 3.0)]
    q += [("physics_pilot", ch, s, 12, 1.0) for ch, s in phys[:2]]
    q += [("physics", ch, s, 12, 2.0) for ch, s in phys[2:]]
    q += [("chem_zoo", ch, s, 12, 2.0) for ch, s in low if s in ("Chemistry", "Zoology", "Botany") and ch != PBLOCK]
    return q


def _ck_usd(ch: str) -> float:
    p = W._ck(ch)
    return sum(k.get("usd", 0) for k in json.loads(p.read_text())["chunks"]) if p.exists() else 0.0


def _slice_usd(st: dict, sl: str) -> float:
    return round(sum(_ck_usd(q[1]) for q in st["queue"] if q[0] == sl), 4)


def next_one() -> dict:
    import random
    setup()
    st = json.loads(PLAN.read_text()) if PLAN.exists() else {"done": [], "slice_usd": {}, "queue": [list(x) for x in queue()]}
    PLAN.write_text(json.dumps(st, indent=1))  # the queue is frozen at the first call
    for sl, ch, sub, target, budget in st["queue"]:
        if (f"{sl}:{ch}" if R5 else ch) in st["done"] or (R5 and sl.endswith("topup") and _live(ch) >= target):
            continue
        used = max(st["slice_usd"].get(sl, 0.0), _slice_usd(st, sl))  # the checkpoints count a pass that was stopped mid-chapter
        left = min(budget, SLICES[sl] - used, W.CAP - W.RESERVE - W.spent())
        if left < 0.4:
            st["done"].append(f"{sl}:{ch}" if R5 else ch)
            st.setdefault("skipped", {})[ch] = f"slice {sl} at ${used:.2f} of ${SLICES[sl]:.2f}"
            PLAN.write_text(json.dumps(st, indent=1))
            continue
        lim0 = W.WRITER_LIMITS
        W.WRITER_LIMITS += PB_NOTE if ch == PBLOCK else PHYS_NOTE if sub == "Physics" else ""
        u0, n0 = W.spent(), _live(ch)
        try:
            ckp = W._ck(ch)  # a chapter re-queued after a fix: its "done" checkpoint must not stop the new pass
            if ckp.exists() and _live(ch) < target:
                c0 = json.loads(ckp.read_text())
                if c0.get("stage") == "done":
                    ckp.write_text(json.dumps({**c0, "stage": "retry"}, indent=1))
            had = _ck_usd(ch)  # run_chapter's budget is the chapter's cumulative round-4 spend: add this pass's allowance to it
            W.run_chapter(ch, sub, random.Random(1394), {"n": 0, "miss": 0, "escalated": False}, target=target, budget=had + left)
        except W.Paused as e:
            st["paused"] = str(e)
        finally:
            W.WRITER_LIMITS = lim0
        du = round(W.spent() - u0, 4)
        st["slice_usd"][sl] = round(used + du, 4)
        st["done"].append(f"{sl}:{ch}" if R5 else ch)
        st.setdefault("chapters", {})[f"{sl}:{ch}" if R5 else ch] = {"slice": sl, "usd": du, "live_before": n0, "live_after": _live(ch)}
        PLAN.write_text(json.dumps(st, indent=1))
        return {"chapter": ch, **st["chapters"][f"{sl}:{ch}" if R5 else ch], "spent": W.spent()}
    st["state"] = "done"
    PLAN.write_text(json.dumps(st, indent=1))
    return {"state": "done", "spent": W.spent()}


def status() -> dict:
    setup()
    d = W.db()
    st = json.loads(PLAN.read_text()) if PLAN.exists() else {}
    pend = d[W.SETS].count_documents({"chapter_id": {"$regex": "^neet-"}, "status": "pending"})
    return {"spent": W.spent(), "cap": W.CAP, "pending": pend, "done": len(st.get("done", [])), "chapters": st.get("chapters", {}), "paused": st.get("paused")}


def listing(ch: str | None = None) -> list:
    """the pending sets for the hand review: [set_id, anchor, tiles, beyond source]"""
    q = {"chapter_id": ch or {"$regex": "^neet-"}, "status": "pending"}
    return [[x["set_id"], x["anchor"]["text"], [f["text"] for f in x["fact_pool"]], (x.get("beyond_ncert") or {}).get("source")]
            for x in W.db()[W.SETS].find(q, {"_id": 0}).sort("set_id", 1)]


def publish(decisions: dict) -> dict:
    """the hand review: {set_id: "ok" | "drop:<tile>|<tile>" | "refuse:<why>"}; ok/drop publish (>= 2 tiles left), refuse quarantines.
    Undecided pending sets stay pending (the next batch). Then the release record, the touched chapters' packs and the Match release export."""
    setup()
    d, now = W.db(), W.now()
    pend = {x["set_id"]: x for x in d[W.SETS].find({"chapter_id": {"$regex": "^neet-"}, "status": "pending"}, {"_id": 0})}
    # a batch = the pending sets that already have a hand decision; sets written since stay pending for the next batch
    log, n, chs = W._log(), {"published": 0, "refused": 0, "tiles_dropped": 0}, set()
    for sid, dec in decisions.items():
        x = pend.get(sid)
        if not x:
            continue
        chs.add(x["chapter_id"])
        keep = x["fact_pool"]
        if dec.startswith("drop:"):
            gone = set(dec[5:].split("|"))
            keep = [f for f in keep if f["text"] not in gone]
            d[W.SIDE].insert_one({"set_id": sid, "chapter_id": x["chapter_id"], "release": W.REL, "at": now,
                                  "quarantined_facts": [{"text": t, "why": HR} for t in gone]})
            n["tiles_dropped"] += len(gone)
        if dec.startswith("refuse:") or len(keep) < 2:
            d[W.SETS].update_one({"set_id": sid}, {"$set": {"status": "quarantined", "fact_pool": keep, "quarantine": {
                "at": now, "release": W.REL, "why": [HR + ": " + (dec[7:] if dec.startswith("refuse:") else "under 2 tiles")]}}})
            log["quarantined"].append(sid)
            n["refused"] += 1
        else:
            # iteration_151: level_reason is required by the set schema; a writer reply that dropped it gets the plain default
            row_lr = (d[W.SETS].find_one({"set_id": sid}, {"level_reason": 1}) or {}).get("level_reason")
            lr = {} if row_lr else {"level_reason": "NCERT fact"}
            for f in keep:  # every fact item needs its own level_reason too
                f.setdefault("level_reason", row_lr or "NCERT fact")
            d[W.SETS].update_one({"set_id": sid}, {"$set": {"status": "published", "fact_pool": keep, "reviewed": {"at": now, "by": HR}, **lr}})
            log.setdefault("published", []).append(sid)
            n["published"] += 1
        log["pending"] = [y for y in log.get("pending", []) if y != sid]
    W._save_log(log)
    for ch in sorted(chs):
        W.refresh_chapter(d, ch)
    return n



def regate(ch: str | None = None) -> dict:
    """round-4 sets quarantined "under 2 checked facts" before 31 Dec 12:00: the import gate's Sonnet replies were cut off by the
    reasoning budget (max_tokens 1000 + 35/item, every tile U), so good sets fell out. Re-run the fixed gate on them; a set it keeps
    goes back to PENDING (the hand review is the final check), the rest stay quarantined."""
    from features.match import tilecheck139 as T
    setup()
    d, log, n = W.db(), W._log(), {"regated": 0, "pending": 0}
    q = {"quarantine.release": W.REL, "quarantine.why": ["under 2 checked facts"], "fact_pool.1": {"$exists": True}, **({"chapter_id": ch} if ch else {})}
    by = {}
    for s in d[W.SETS].find(q, {"_id": 0}):
        by.setdefault(s["chapter_id"], []).append(s)
    for c, ss in by.items():
        good, _ = T.gate([dict(s) for s in ss], c, model=W.SONNET)
        n["regated"] += len(ss)
        for g in good:
            d[W.SETS].update_one({"set_id": g["set_id"]}, {"$set": {"status": "pending", "fact_pool": g["fact_pool"], "pending": {"release": W.REL, "at": W.now(), "via": "regate"},
                                                                  **({"beyond_ncert": g["beyond_ncert"]} if g.get("beyond_ncert") else {})}, "$unset": {"quarantine": ""}})
            log["quarantined"] = [x for x in log["quarantined"] if x != g["set_id"]]
            (lambda L: L.append(g["set_id"]) if g["set_id"] not in L else None)(log.setdefault("pending", []))
            n["pending"] += 1
    W._save_log(log)
    return n


if __name__ == "__main__":
    if sys.argv[1] == "publish":
        print(json.dumps(publish(json.loads(Path(sys.argv[2]).read_text()))))
    else:
        print(json.dumps({"next": next_one, "status": status, "regate": regate}[sys.argv[1]](), indent=1, default=str)[:3000])
