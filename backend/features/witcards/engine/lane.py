"""Chemistry lane (root, 17 Dec): capability pre-flight per chapter; draft when judged coverage >= 0.80, or >= 0.70 for the
descriptive chapters (Commons photos count). A held chapter never stops the lane: the next one runs."""
import json, os, subprocess, sys
sys.path.insert(0, "/app/backend")
from features.witcards.engine.supervised import require as _require
_require("lane")  # root (iteration 96): never an unsupervised lane
PRIORITY = ["jee-chem-12-electrochemistry", "jee-chem-12-chemical-kinetics", "jee-chem-12-solutions", "jee-chem-11-redox-reactions",
            "jee-chem-11-organic-chemistry-some-basic-principles-and-techniques", "jee-chem-11-hydrocarbons", "jee-chem-12-aldehydes-ketones-and-carboxylic-acids",
            "jee-chem-12-amines", "jee-chem-12-p-block-elements", "jee-chem-12-coordination-compounds", "jee-chem-12-the-d-and-f-block-elements",
            "jee-chem-12-biomolecules", "jee-chem-12-principles-related-to-practical-chemistry"]  # root (17 Dec): drafting order when money is short
PER_CHAPTER = 0.95  # preflight leftovers + 60-80 cards


def budget_ok(ch: str):
    """Root (18 Dec): re-checked before every chapter against the real ledger: the subject's allocation and the $100 hard cap must both
    still hold a realistic chapter cost (ledger averages); a chapter that cannot fit is "pending budget", never drafted thin."""
    from features.witcards.engine.core import BUCKETS, GLOBAL_CAP, Run
    subj = "chemistry" if "-chem-" in ch else "maths" if "-math-" in ch else "biology" if "-bio-" in ch else "physics"
    est = {"chemistry": 1.15, "maths": 1.20, "biology": 1.40}.get(subj, 1.0)
    left = BUCKETS[subj] - Run.spent_bucket(subj)
    glob = GLOBAL_CAP - Run.spent_total()
    est = min(est, 0.95)  # checked after the preflight is already paid: only the draft is still to pay (ledger: ~$0.9)
    return left >= est and glob - RESERVE >= est, round(min(left, glob - RESERVE), 2), 0


import re as _re
KEYERR = _re.compile(r"Daily spend limit[^\n]{0,80}|[Oo]ut of balance|[Ii]nsufficient (?:balance|credits?)|Budget has been exceeded[^\n]{0,60}|budget_exceeded|CANARY-FAILED")
RESERVE = 3.00  # root (18 Dec): ~$3 of the global remainder stays untouched for end-of-content fixes and the final independent check


DESCRIPTIVE = {"jee-chem-12-coordination-compounds", "jee-chem-12-the-d-and-f-block-elements", "jee-chem-12-p-block-elements", "jee-chem-12-biomolecules"}
from features.witcards.engine.core import db as _db
for ch in sys.argv[1:]:
    if _db()["witcards"].count_documents({"chapter_id": ch, "hidden": {"$ne": True}}) >= 30:  # watchdog restarts: a live chapter is done
        print("LIVE", ch, flush=True)
        continue
    from features.witcards.engine.core import GLOBAL_CAP as _GC, Run as _Run
    if _GC - _Run.spent_total() - RESERVE < 1.45:  # root (18 Dec): stop paid drafting when $3 remains (a chapter ≈ $1.45 all in)
        print("STOP-RESERVE", ch, round(_GC - _Run.spent_total(), 2), flush=True)
        break
    if ch in os.environ.get("REUSE_PF", "").split(","):  # root (18 Dec): an already-paid preflight is drafted as it stands, not re-run
        line = "PF " + json.dumps(json.load(open("/app/memory/product/phase62/preflight.json"))[ch])
        out = subprocess.CompletedProcess([], 0, line, "")
    else:
        out = subprocess.run([sys.executable, "-c", f"from features.witcards.engine import rollout as R; import json; o=R.preflight('{ch}'); o.pop('uncovered',None); print('PF', json.dumps(o))"],
                             capture_output=True, text=True, cwd="/app/backend")
    line = next((l for l in out.stdout.splitlines() if l.startswith("PF ")), None)
    if KEYERR.search(out.stderr or ""):  # owner (19 Dec): the Universal Key itself failed - stop safely, never retry in a loop
        print("KEY-ERROR", ch, KEYERR.search(out.stderr).group(0), flush=True)
        sys.exit(42)
    if not line:
        print("PREFLIGHT-FAIL", ch, out.stderr[-600:], flush=True)
        if "no NCERT text" in out.stderr or "meta['ncert']['book']" in out.stderr:  # ... or a unit with no NCERT chapter at all (Practical Chemistry)  # a parser gap, not a lane crash: held and reported
            print("NCERT-MISSING", ch, flush=True)
            continue
        if "CapReached" not in out.stderr and "BudgetShort" not in out.stderr:
            last = [l for l in out.stderr.strip().splitlines() if l.strip()][-1:] or ["?"]
            sys.exit(f"preflight crash {ch}: {last[0][:200]}")  # a real crash: the watchdog logs the reason and restarts the lane
        continue
    d = json.loads(line[3:])
    cov, need = d.get("coverage_verified", 0), (0.65 if "-bio-" in ch else 0.70 if ch in DESCRIPTIVE or "-math-" in ch else 0.80)  # root (18 Dec): Biology bar 0.65  # root (18 Dec): Biology and Maths use the descriptive bar
    print("PF", ch, cov, "need", need, d.get("capability", {}).get("judged_ok"), d.get("photo_verified"), d.get("plan_usd"), flush=True)
    if cov < need:
        if not os.environ.get("SHIP_UNDER_BAR"):
            print("HOLD", ch, "coverage", cov, flush=True)
            continue
        # owner (19 Dec, final stage): every syllabus chapter ships; under its bar it is drafted anyway - verification, every image >= 8,
        # honest text boxes and every content_audit gate unchanged - and reported as "shipped under bar" with its true coverage
        print("SHIP-UNDER-BAR", ch, "coverage", cov, "bar", need, flush=True)
    if os.environ.get("PREFLIGHT_ONLY"):  # root (18 Dec): Biology runs preflight only for now
        print("READY", ch, flush=True)
        continue
    ok, left, ahead = budget_ok(ch)
    if not ok:
        print("PENDING-BUDGET", ch, f"${left} left, {ahead} higher-priority chapters not live", flush=True)
        continue
    with open(f"/app/backend/.runlogs/draft-{ch}.log", "w") as lf:  # a file, not a pipe: the drafting run survives its lane being restarted
        r = subprocess.run([sys.executable, "-m", "features.witcards.engine.rollout", ch, "--per-card", "0.0145"], stdout=lf, stderr=subprocess.STDOUT, text=True,
                           cwd="/app/backend", start_new_session=True)
    r.stdout = open(f"/app/backend/.runlogs/draft-{ch}.log").read()
    if KEYERR.search(r.stdout):
        print("KEY-ERROR", ch, KEYERR.search(r.stdout).group(0), flush=True)
        sys.exit(42)
    r.stderr = r.stdout
    subprocess.run([sys.executable, "-m", "features.witcards.engine.fallbacks"], capture_output=True, cwd="/app/backend")  # $0: no figure without a fallback
    print("DRAFTED", ch, r.returncode, r.stdout.strip().splitlines()[-1][:400] if r.stdout.strip() else r.stderr[-400:], flush=True)
    # iteration 97: every drafted chapter goes straight through the live-content gates ($0 audit + fix: key-fact faces, title flows,
    # callout leaders, value match) and the NCERT-number labelling, so no new card waits for a manual audit
    from features.content.service import chapter_index as _ci  # noqa: E402
    if ((_ci().get(ch) or {}).get("ncert") or {}).get("lab"):  # root (iteration 99): every lab-mode card carries its experiment's Lab Manual label
        pr = subprocess.run([sys.executable, "-m", "features.witcards.engine.labman", "relabel", ch], capture_output=True, text=True, cwd="/app/backend")
        print("POST", ch, "labman", (pr.stdout.strip().splitlines() or [pr.stderr[-200:]])[-1][:200], flush=True)
    for post in (["-m", "features.witcards.engine.content_audit", "--fix"], ["-m", "features.witcards.engine.numgate", "--fix"],
                 ["-m", "features.witcards.engine.figlock", "--enforce"]):
        pr = subprocess.run([sys.executable, *post], capture_output=True, text=True, cwd="/app/backend")
        print("POST", ch, post[1].rsplit(".", 1)[-1], (pr.stdout.strip().splitlines() or ["?"])[-1][:200], flush=True)
