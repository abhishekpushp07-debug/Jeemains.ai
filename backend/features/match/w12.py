"""Phase 113 (Match W12): finish the JEE content audit inside the launch-match-w12 bucket ($13, Run.guard: bucket + $100 parent).

Verdict files live in /tmp/w12 (and Object Storage), never in the live DB or /app (P109 rule). Only the fixes touch the DB.
    python -m features.match.w12 calibrate      Flash on the 150 W10 pilot sets -> agreement with Pro's pilot verdicts
    python -m features.match.w12 screen --worker i --of n    Flash over every published JEE set without a W10 verdict
    python -m features.match.w12 confirm        Pro re-audits every set Flash failed + a random 10 % of Flash passes (miss rate)
    python -m features.match.w12 report         per-set verdict (ok / fixed / quarantined / queued) -> phase113/audit_w12.json
The rules and engine are never touched; a set is never deleted (quarantine = status "quarantined", kept and reversible)."""
import json
import os
import random
import sys
from collections import Counter
from datetime import datetime, timezone

from features.match.pilot import FLASH, PRO
from features.match.w10 import AUDIT, _db, audit

BUCKET = os.environ.get("W12_BUCKET", "launch-match-w12")  # root 26 Dec: the last 674 sets run on $4.80 of launch-reserve
DIR = "/tmp/w12"
OUT = "/app/memory/product/phase113/audit_w12.json"
os.makedirs(DIR, exist_ok=True)


def _rows(name: str) -> dict:
    out = {}
    for fn in sorted(os.listdir(DIR)):
        if fn.startswith(name) and fn.endswith(".jsonl"):
            for ln in open(os.path.join(DIR, fn)):
                r = json.loads(ln)
                out[r["set_id"]] = r
    return out


def _sink(name: str):
    f = open(os.path.join(DIR, name + ".jsonl"), "a")

    def put(row):
        f.write(json.dumps({**row, "at": str(row["at"])}, ensure_ascii=False) + "\n"); f.flush()
    return put


def queue(db) -> list:
    """published JEE sets without any W10 verdict, in W10's priority order (flagged, then L1-30, L31-60, rest)"""
    done = {r["set_id"] for r in db[AUDIT].find({"tag": {"$in": ["pilot", "val_compact", "scale", "recheck"]}}, {"_id": 0, "set_id": 1})}
    fl = {r["set_id"] for r in db["match_w10_flags"].find({"exam": "JEE"}, {"_id": 0, "set_id": 1})}
    live = [x for x in db["match_v1_sets"].find({"status": "published", "exams": "JEE"}, {"_id": 0, "set_id": 1, "level": 1}) if x["set_id"] not in done]
    return [x["set_id"] for x in sorted(live, key=lambda x: (0 if x["set_id"] in fl else 1 if x["level"] <= 30 else 2 if x["level"] <= 60 else 3, x["level"], x["set_id"]))]


def _snap(db, tag: str, set_ids: list, chapter_ids: list) -> str:
    """the before-image of every set a fix touches: /tmp + Emergent Object Storage (never /app)"""
    import gzip
    from bson import json_util
    sys.path.insert(0, "/app/scripts")
    from p109_backup_offsite import _put
    body = {"sets": list(db["match_v1_sets"].find({"set_id": {"$in": set_ids}}, {"_id": 0})), "chapters": list(db["match_v1_chapters"].find({"chapter_id": {"$in": chapter_ids}}, {"_id": 0}))}
    raw = gzip.compress(json_util.dumps(body).encode())
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    path = f"{DIR}/snap-{tag}-{stamp}.json.gz"
    open(path, "wb").write(raw)
    _put(f"witcards/match-w12/snap-{tag}-{stamp}.json.gz", raw, "application/gzip")
    return path


def _log(rows: list) -> None:
    with open(f"{DIR}/changes_113.jsonl", "a") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, default=str) + "\n")


def free_plan(db, rows: dict) -> dict:
    """$0 fixes from the W12 verdicts (W10's rules): a failed anchor -> quarantine; a wrong tile (q0) or a tile that belongs
    under another anchor (q2) -> dropped; a tile a second deck anchor also answers (q4) -> a conflict pair when that anchor
    is a set of the chapter (never dealt together), else dropped; a set left with < 2 sound facts -> quarantine."""
    from features.match.w10 import akeys
    live = {x["set_id"]: x for x in db["match_v1_sets"].find({"status": "published", "exams": "JEE"}, {"_id": 0})}
    names = {}
    for x in live.values():
        names.setdefault(x["chapter_id"], set()).add(" ".join(sorted(akeys(x["anchor"]["text"]))))
    plan = {"quarantine": {}, "drop": {}, "paired": 0}
    for sid, r in rows.items():
        if r["verdict"] != "fail" or sid not in live:
            continue
        x = live[sid]
        if r.get("anchor_ok") is False:
            plan["quarantine"][sid] = "anchor: " + (r.get("anchor_why") or "not a sound anchor")
            continue
        have = {f["fact_id"] for f in x["fact_pool"]}
        drops = []
        for t in r["tiles"]:
            if t["fact_id"] not in have:
                continue
            if t["q0"] is False:
                drops.append((t["fact_id"], "q0 wrong: " + (t.get("why") or "")))
            elif t["q2"] is False:
                drops.append((t["fact_id"], "q2 belongs under '" + str(t.get("better") or "another anchor") + "': " + (t.get("why") or "")))
            elif t["q4"] is False:
                if t.get("also") and " ".join(sorted(akeys(t["also"]))) in names[x["chapter_id"]]:
                    plan["paired"] += 1
                else:
                    drops.append((t["fact_id"], "q4 also answers '" + str(t.get("also") or "another anchor") + "': " + (t.get("why") or "")))
        if len(have) - len(drops) < 2:
            plan["quarantine"][sid] = f"only {len(have) - len(drops)} sound fact(s) left"
        elif drops:
            plan["drop"][sid] = drops
    return plan


def fix(db, dry: bool = False) -> dict:
    from features.match.engine.core import MIN_SETS_PER_CAP, cap_for
    from features.match.store import IMPORTS, refresh_chapter
    from features.match.w10 import apply_fixes, build_conflicts
    from features.witcards.engine.core import BUCKETS, Run
    at = datetime.now(timezone.utc).isoformat()
    out = {}
    # 1. the 3 malformed fact ids (P110 health): "<set>.fN-w10" -> "<set>.fNw10" (the schema's tail is [A-Za-z0-9]+)
    ren = []
    for x in db["match_v1_sets"].find({"fact_pool.fact_id": {"$regex": "-w10$"}}, {"_id": 0, "set_id": 1, "status": 1, "fact_pool": 1}):
        pool = [{**f, "fact_id": f["fact_id"][:-4] + "w10"} if f["fact_id"].endswith("-w10") else f for f in x["fact_pool"]]
        ren.append({"at": at, "step": "113-ids", "action": "rename_fact_id", "set_id": x["set_id"], "status": x["status"],
                    "ids": [[f["fact_id"], g["fact_id"]] for f, g in zip(x["fact_pool"], pool) if f["fact_id"] != g["fact_id"]]})
        if not dry:
            db["match_v1_sets"].update_one({"set_id": x["set_id"]}, {"$set": {"fact_pool": pool}})
    out["renamed"] = ren
    # 2. the W10 rewrite queue (paid, from each set's source card, re-audited; a failed rewrite is dropped)
    left = round(BUCKETS[BUCKET] - Run.spent_bucket(BUCKET), 4)
    out["rewrites"] = "dry" if dry else apply_fixes(cap=left, db=db, bucket=BUCKET, suffix="w12", snap=_snap, log_to=_log)
    # 3. the $0 fixes from the W12 verdicts
    rows = _rows("pro")
    plan = free_plan(db, rows)
    touched = sorted(set(plan["drop"]) | set(plan["quarantine"]))
    live = {x["set_id"]: x for x in db["match_v1_sets"].find({"set_id": {"$in": touched}}, {"_id": 0})}
    out["free"] = {"sets_dropping_tiles": len(plan["drop"]), "tiles_dropped": sum(len(v) for v in plan["drop"].values()), "quarantine": len(plan["quarantine"]), "paired_q4": plan["paired"]}
    if dry:
        return out
    out["snapshot"] = _snap(db, "w12-free", touched, sorted({x["chapter_id"] for x in live.values()}))
    log = []
    for sid, drops in plan["drop"].items():
        gone = {f for f, _ in drops}
        db["match_v1_sets"].update_one({"set_id": sid, "status": "published"}, {"$set": {"fact_pool": [f for f in live[sid]["fact_pool"] if f["fact_id"] not in gone], "w12_fixed_at": at}})
        log += [{"at": at, "step": "113-w12", "action": "drop", "set_id": sid, "fact_id": f, "why": w} for f, w in drops]
    for sid, why in plan["quarantine"].items():
        db["match_v1_sets"].update_one({"set_id": sid, "status": "published"}, {"$set": {"status": "quarantined", "quarantined_by": f"w12:{at}", "quarantine_reason": why}})
        log.append({"at": at, "step": "113-w12", "action": "quarantine", "set_id": sid, "anchor": live[sid]["anchor"]["text"], "why": why})
    _log(ren + log)
    out["conflicts"] = build_conflicts(db=db, extra=list(rows.values()))
    # 4. playable minimum: a chapter below cap_for(1) x MIN_SETS_PER_CAP published sets turns "Coming soon" (its sets held, kept)
    need = cap_for(1) * MIN_SETS_PER_CAP
    chs = sorted({x["chapter_id"] for x in live.values()})
    soon = []
    for ch in chs:
        n = db["match_v1_sets"].count_documents({"chapter_id": ch, "status": "published"})
        if n < need:
            db["match_v1_sets"].update_many({"chapter_id": ch, "status": "published"}, {"$set": {"status": "held", "held_reason": f"chapter below the playable minimum ({n} < {need}): Coming soon"}})
            soon.append({"chapter_id": ch, "published": n, "need": need})
    for ch in chs:
        c = refresh_chapter(db, ch)
        db[IMPORTS].insert_one({"batch_id": f"w12-fix-{ch}", "at": datetime.now(timezone.utc), "owner": "w12", "kind": "fix", "reason": "P113 W12: audit fixes",
                                "chapters": [{k: c[k] for k in ("chapter_id", "set_count", "content_ceiling", "content_hash")}], "status": "ok"})
    out["coming_soon"] = soon
    out["chapters_refreshed"] = len(chs)
    return out


if __name__ == "__main__":
    a = sys.argv[1:]
    d = _db()
    if a[:1] == ["calibrate"]:
        ps = [(r["set_id"], "cal") for r in d[AUDIT].find({"tag": "pilot"}, {"_id": 0, "set_id": 1})]
        print(audit(ps, cap=0.60, tag="cal_flash", db=d, batch=24, bucket=BUCKET, model=FLASH, sink=_sink("cal_flash"), done_ids=set(_rows("cal_flash")), run_name="cal_flash"))
        P = {r["set_id"]: r for r in d[AUDIT].find({"tag": "pilot"}, {"_id": 0})}
        F = _rows("cal_flash")
        both = [s for s in F if s in P]
        pf = [s for s in both if P[s]["verdict"] == "fail"]
        print(json.dumps({"sets": len(both), "agree": sum(P[s]["verdict"] == F[s]["verdict"] for s in both), "pro_fails": len(pf),
                          "flash_caught": sum(F[s]["verdict"] == "fail" for s in pf), "flash_fails": sum(F[s]["verdict"] == "fail" for s in both)}))
    elif a[:1] == ["calpro"]:  # Pro, failing-only output, 48 sets per call, on 96 pilot sets: does a bigger batch keep Pro's recall?
        P = {r["set_id"]: r for r in d[AUDIT].find({"tag": "pilot"}, {"_id": 0})}
        ps = [(s, "cal") for s in sorted(P)[:96]]
        print(audit(ps, cap=0.70, tag="cal_pro48", db=d, batch=48, compact=True, bucket=BUCKET, model=PRO, sink=_sink("cal_pro48"), done_ids=set(_rows("cal_pro48")), run_name="cal_pro48"))
        F = _rows("cal_pro48")
        both = [s for s in F if s in P]
        pf = [s for s in both if P[s]["verdict"] == "fail"]
        print(json.dumps({"sets": len(both), "agree": sum(P[s]["verdict"] == F[s]["verdict"] for s in both), "pilot_fails": len(pf),
                          "caught": sum(F[s]["verdict"] == "fail" for s in pf), "new_fails": sum(F[s]["verdict"] == "fail" for s in both)}))
    elif a[:1] == ["screen"]:
        wk, nw = (int(a[a.index("--worker") + 1]), int(a[a.index("--of") + 1])) if "--worker" in a else (0, 1)
        cap = float(a[a.index("--cap") + 1]) if "--cap" in a else 1.0
        nm, M = ("pro", PRO) if "--pro" in a else ("flash", FLASH)  # calibration: Flash caught 8/49 of Pro's fails, so the audit is Pro (W10's batch-24 setting)
        order = queue(d)[wk::nw]
        print("to screen", len(order), flush=True)
        for attempt in (1, 2):  # a set without a valid verdict is asked once more
            have = set(_rows(nm))
            left = [s for s in order if s not in have]
            if not left:
                break
            try:
                print(audit([(s, "w12") for s in left], cap=cap, tag=f"w12_{nm}", db=d, batch=24, bucket=BUCKET, model=M, sink=_sink(f"{nm}.{wk}"),
                            done_ids=have, run_name=f"{nm}{wk}.{attempt}" + (a[a.index("--pass") + 1] if "--pass" in a else "")), flush=True)  # a Run's cap is per name
            except Exception as e:
                print("stopped:", str(e)[:160], flush=True)
                break
    elif a[:1] == ["confirm"]:
        wk, nw = (int(a[a.index("--worker") + 1]), int(a[a.index("--of") + 1])) if "--worker" in a else (0, 1)
        cap = float(a[a.index("--cap") + 1]) if "--cap" in a else 1.0
        F = _rows("flash")
        fails = sorted(s for s, r in F.items() if r["verdict"] == "fail")
        passes = sorted(s for s, r in F.items() if r["verdict"] == "pass")
        probe = random.Random(113).sample(passes, len(passes) // 10)
        order = (fails + probe)[wk::nw]
        print("to confirm", len(order), flush=True)
        have = set(_rows("pro"))
        try:
            print(audit([(s, "probe" if s in set(probe) else "flash_fail") for s in order if s not in have], cap=cap, tag="w12_pro", db=d, batch=24, bucket=BUCKET,
                        model=PRO, sink=_sink(f"pro.{wk}"), done_ids=have, run_name=f"pro{wk}"), flush=True)
        except Exception as e:
            print("stopped:", str(e)[:160], flush=True)
    elif a[:1] == ["fix"]:
        print(json.dumps(fix(d, dry="--dry" in a), indent=1, default=str))
    elif a[:1] == ["stats"]:
        F, Pr = _rows("flash"), _rows("pro")
        q = queue(d)
        print(json.dumps({"queue": len(q), "flash": len(F), "flash_fail": sum(r["verdict"] == "fail" for r in F.values()), "pro": len(Pr),
                          "pro_fail": sum(r["verdict"] == "fail" for r in Pr.values()), "pro_by_pick": Counter((r["picked"], r["verdict"]) for r in Pr.values()).most_common()}, default=str))
    else:
        print(__doc__)
