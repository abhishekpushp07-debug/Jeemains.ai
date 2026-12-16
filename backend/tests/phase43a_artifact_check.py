# Phase 43a artifact checks (read-only): list file, batch report, ledger, meter, scratch proof
import json
from collections import Counter

D = "/app/backend/data/colleges"
P = "/app/memory/product/phase43a/proof"
out = []


def ok(cond, msg):
    out.append(("PASS" if cond else "FAIL") + " " + msg)


# list file
L = json.load(open(f"{D}/lists/engineering_top200.json"))
entries = L if isinstance(L, list) else (L.get("colleges") or L.get("entries") or L.get("list"))
print("list top keys:", list(L.keys()) if isinstance(L, dict) else "list", "entry keys:", list(entries[0].keys()))
bypos = {e.get("pos"): e for e in entries}
for pos, cid in [(9, "nit-trichy"), (11, "bits-pilani"), (30, "dtu-delhi")]:
    e = bypos.get(pos, {})
    ok(e.get("id") == cid and e.get("match") == "matched" and isinstance(e.get("evidence"), dict) and e.get("evidence"),
       f"pos {pos} -> {e.get('id')} match={e.get('match')} evidence={type(e.get('evidence')).__name__}")
c = Counter(e.get("match") for e in entries)
ok(dict(c) == {"matched": 70, "new": 116, "needs match": 14}, f"counts {dict(c)}")
nm = [e for e in entries if e.get("match") == "needs match"]
bad = [e.get("pos") for e in nm if e.get("settled_on") and (not (e.get("reason") or "").strip() or e.get("id") is not None)]
ok(not bad, f"needs-match settled entries w/o reason or with id: {bad}; settled_on count {sum(1 for e in nm if e.get('settled_on'))}/{len(nm)}")
nm_any_bad = [e.get("pos") for e in nm if e.get("id") is not None]
ok(not nm_any_bad, f"needs-match entries with non-null id: {nm_any_bad}")
ids = [e.get("id") for e in entries if e.get("id")]
dups = [k for k, v in Counter(ids).items() if v > 1]
ok(not dups, f"duplicate ids in list: {dups}")
matched_no_ev = [e.get("pos") for e in entries if e.get("match") == "matched" and not e.get("evidence")]
print("INFO matched without evidence (pre-43a matches may lack it):", len(matched_no_ev), matched_no_ev[:10])

# batch report
B = json.load(open(f"{D}/drafts/batch_engineering_top200_1-25_dry.json"))
print("batch keys:", list(B.keys()))
rows = B.get("rows") or B.get("colleges") or []
poss = [r.get("pos") for r in rows]
ok(len(rows) == 25 and sorted(poss) == list(range(1, 26)), f"batch rows {len(rows)} positions unique={len(set(poss))}")
ok(B.get("resumed_at") == [5], f"resumed_at {B.get('resumed_at')}")
tot = B.get("totals", {})
ok(tot.get("usd") == 0.0 and tot.get("ai_calls") == 0, f"totals {tot}")
need = ["sections_live", "tabs", "sourced_facts", "photos", "held", "ai_calls", "usd", "seconds"]
miss = [(r.get("pos"), k) for r in rows for k in need if k not in r]
ok(not miss, f"rows missing fields: {miss[:10]}")
held = [r for r in rows if r.get("held")]
held_noreason = [r.get("pos") for r in held if not (r.get("reason") or (isinstance(r.get("held"), str) and r.get("held")))]
ok(not held_noreason, f"held rows {len(held)} ({[r.get('pos') for r in held]}), without reason: {held_noreason}")
print("INFO held sample:", {k: held[0].get(k) for k in ("pos", "held", "reason", "status")} if held else None)
print("INFO statuses:", Counter(r.get("status") for r in rows))

# ledger
lines = [json.loads(x) for x in open(f"{D}/drafts/cost_ledger.jsonl") if x.strip()]
nz = [x for x in lines if x.get("usd") not in (0, 0.0)]
ok(not nz, f"ledger lines {len(lines)}, non-zero usd: {len(nz)}")
print("INFO ledger keys:", list(lines[0].keys()) if lines else None)

# meter
M = json.load(open(f"{P}/pocket_meter_43a.json"))
s = M.get("summary", {})
ok(s.get("q410_without_source") == 0 and s.get("q411_max_usd") == 0, f"meter summary {s}")
mrows = M.get("rows") or M.get("runs") or []
aiims = [r for r in mrows if "aiims" in json.dumps(r).lower() and "new delhi" in json.dumps(r).lower()]
if aiims:
    ar = json.dumps(aiims[0].get("admission_rows"))
    ok("206" in ar and "31622" in ar.replace(",", "") and "OBC-PwD" in ar, f"AIIMS admission_rows {aiims[0].get('admission_rows')}")
else:
    ok(False, "AIIMS row not found in meter; keys " + str(list(M.keys())))

# scratch
S = json.load(open(f"{P}/scratch_43a.json"))
print("scratch keys:", list(S.keys()))
j9 = S.get("jrn579") or {}
j0 = S.get("jrn580") or {}
print("INFO jrn579:", json.dumps(j9)[:800])
print("INFO jrn580:", json.dumps(j0)[:600])
txt9 = json.dumps(j9)
ok('"after_rollback_equals_before": true' in txt9, "jrn579 after_rollback_equals_before true")
ok('"live_db_unchanged": true' in json.dumps(S), "live_db_unchanged true")
print("\n".join(out))
