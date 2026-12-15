"""Phase 1.2 pocket 10 (second half): Kerala 2024-2026 opening and closing KEAM ranks per college, course, category, phase.

Reads data/kl/ (kl.py: two reads of every CEE MBBS/BDS allotment list). College codes are CEE's ("KKM", "TVM").
- The allotted category (SM, EZ, MU, ... and the self-financing quotas) is the seat's category; KEAM ranks, not AIR.
- A phase list "holds" when most seats held after the last holding list are listed again (phase 2 and 3 list
  everyone's seat after the phase); its closing rank is the last rank holding that seat then. Stray lists hold only
  that round's allotments and stay their own rounds.
- "#": provisionally allotted subject to the screening committee; counted, kept in the cutoffs, shown on the build.
Checks (a build is "ok" only when all pass): both reads agree on every list; no rank twice in a list; every row has a
college and a course. Third look: CEE's own last-rank tables (per main phase) against these closing ranks.
Nothing earlier is deleted: each run is a new build.

Run: python3 kl_cut.py
"""
import collections
import datetime as dt
import gzip
import json
import re
import sys
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db, local  # noqa: E402

DATA = Path(__file__).parent / "data" / "kl"
AUTH = "Kerala"
MAIN = ("P1", "P2", "P3")
ORDER = ["P1", "P2", "P3", "P4", "P5", "P6", "P6-1", "P6-2", "STRAY", "STRAY-1", "STRAY-2", "STRAY-3",
         "SSTRAY", "SSTRAY-1", "SSTRAY-2", "SSTRAY-3", "SSTRAY-4", "SSTRAY-5"]
WORDS = {"SM": "State merit", "EZ": "Ezhava", "MU": "Muslim", "BH": "OBC Hindu", "LA": "Latin Catholic & Anglo Indian",
         "DV": "Dheevara", "VK": "Viswakarma", "BX": "OBC Christian", "KN": "Kusavan", "KU": "Kudumbi", "SC": "SC",
         "ST": "ST", "EW": "EWS", "NR": "NRI", "PD": "PwD"}
LR_COLS = ["SM", "EZ", "MU", "BH", "LA", "DV", "VK", "BX", "KN", "KU", "SC", "ST", "EW"]


def lastranks(d, year, phase):
    """CEE's last-rank table of one phase: {(code, course, cat): rank} (the 13 printed columns and "Other Categories")."""
    x = d.wc_college_docs.find_one({"_id": f"kl_{year}_lastrank_{phase}"})
    if not x:
        return {}
    doc = pymupdf.open(local(x))  # the kept copy: this machine's cache, else object storage
    out, course = {}, None
    for p in doc:
        words = p.get_text("words")
        head = next((w for w in words if w[4] == "SM" and any(v[4] == "EZ" and abs(v[1] - w[1]) < 3 for v in words)), None)
        if not head:
            continue
        cols = {w[4]: w[0] for w in words if abs(w[1] - head[1]) < 3 and w[4] in LR_COLS}
        other_x = next((w[0] for w in words if w[4] == "Other" and abs(w[1] - head[1]) < 3), 1e9)
        for w in words:
            if w[4] in ("MBBS", "BDS") and w[0] < 40:
                course = w[4]
        rows = [w for w in words if w[1] > head[1] + 5 and w[0] < 40 and re.fullmatch(r"[A-Z]{2,4}", w[4])]
        for r in rows:
            line = [w for w in words if abs(w[1] - r[1]) < 3]
            for w in line:
                if w[0] < other_x - 15 and re.fullmatch(r"\d+", w[4]):
                    cat = min(cols, key=lambda k: abs(cols[k] - w[0]))
                    out[(r[4], course, cat)] = int(w[4])
        for w in words:  # other categories: "PD:31904," near their row (above, on or below it)
            m = re.fullmatch(r"([A-Z]{2}):(\d+),?", w[4])
            if m and w[0] >= other_x - 15 and rows:
                r = min(rows, key=lambda r: abs(r[1] - w[1]))
                out[(r[4], course, m.group(1))] = int(m.group(2))
    return out


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"kl-{now:%Y%m%d-%H%M%S}"
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, checks, groups, colleges, kinds, flagged = [], {}, {}, {}, {}, 0
    for year in (2024, 2025, 2026):
        held_before = None
        for rnd in ORDER:
            _id = f"kl_{year}_result_{rnd}"
            if _id not in summary:
                continue
            s = summary[_id]
            if not s["reads_agree"]:
                problems.append(f"{_id}: the two reads differ")
                continue
            rows = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
            twice = [k for k, n in collections.Counter(r["rank"] for r in rows).items() if n > 1]
            if twice:
                problems.append(f"{_id}: {len(twice)} ranks listed twice")
            bad = [r for r in rows if not (r["code"] and r["course"] and r["acat"] and r["rank"].isdigit())]
            if bad:
                problems.append(f"{_id}: {len(bad)} rows without a college, course, category or rank")
            pairs = {(r["rank"], r["code"]) for r in rows}
            kind = "holding" if rnd == "P1" or (held_before and len(pairs & held_before) > 0.5 * len(held_before)) else "new"
            kinds[_id] = kind
            if kind == "holding":
                held_before = pairs
            for r in rows:
                if r in bad:
                    continue
                r["acat"] = re.sub(r"\s*-\s*", "-", r["acat"])  # 2024 prints "FL - EZ", later years "FL-EZ"
                flagged += r["flag"]
                c = colleges.setdefault(r["code"], {"names": collections.Counter(), "courses": set()})
                c["names"][r["college"]] += 1
                c["courses"].add(r["course"])
                groups.setdefault((year, rnd, r["code"], r["course"], r["acat"]), []).append(r)
    docs = []
    for (year, rnd, code, course, cat), rows in groups.items():
        rs = sorted(rows, key=lambda r: int(r["rank"]))
        docs.append({"_id": f"{build}|{year}|{rnd}|{code}|{course}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": kinds[f"kl_{year}_result_{rnd}"], "main": rnd in MAIN, "college": f"KL:{code}",
                     "course": course, "quota": "STATE", "cat": cat, "rank_kind": "KEAM rank",
                     "open": int(rs[0]["rank"]), "close": int(rs[-1]["rank"]), "held": len(rs),
                     "provisional_screening": sum(r["flag"] for r in rs),
                     "src": {"doc": f"kl_{year}_result_{rnd}", "sl_of_close": rs[-1]["sl"], "page_of_close": rs[-1].get("page")}})
    # third look: CEE's last-rank tables
    third = {}
    for year in (2024, 2025, 2026):
        for ph in MAIN:
            lr = lastranks(d, year, ph)
            if not lr:
                continue
            ours = {}  # CEE's tables count an "FL-EZ" seat under EZ: compared on the closing across both codes
            for g in docs:
                if g["year"] == year and g["round"] == ph:
                    k = (g["college"][3:], g["course"], g["cat"].removeprefix("FL-"))
                    ours[k] = max(ours.get(k, 0), g["close"])
            # the 13 printed columns are KEAM ranks; "Other Categories" (PT:1, PI:2, CC:22) are ranks in those categories'
            # own lists, not comparable with KEAM ranks: counted, not compared
            both = [k for k in lr if k in ours and k[2] in LR_COLS]
            same = sum(1 for k in both if lr[k] == ours[k])
            third[f"{year} {ph}"] = {"cee_values": len(lr), "compared": len(both), "same": same,
                                     "other_categories_not_compared": sum(1 for k in lr if k[2] not in LR_COLS),
                                     "differ": [(k, lr[k], ours[k]) for k in both if lr[k] != ours[k]][:8]}
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for code, c in colleges.items():
        d.wc_colleges.update_one({"_id": f"KL:{code}"}, {"$set": {"authority": AUTH, "state": AUTH, "code": code,
            "name": c["names"].most_common(1)[0][0], "courses": sorted(c["courses"]), "seen_at": now.isoformat(timespec="seconds")}},
            upsert=True)
    for key in {g["cat"] for g in docs}:
        d.wc_college_categories.update_one({"_id": f"{AUTH}|{key}"}, {"$set": {"authority": AUTH, "code": key,
            "plain": " / ".join(WORDS.get(p, p) for p in key.split("-")),
            "review": None if all(p in WORDS for p in key.split("-")) else "Kerala's own code: words to be taken from the KEAM prospectus",
            "source": "CEE allotment lists and last-rank tables"}}, upsert=True)
    checks.update({"lists": kinds, "reads_agree": f"{sum(1 for k in kinds if summary[k]['reads_agree'])} of {len(kinds)} lists",
                   "cutoffs": len(docs), "colleges": len(colleges), "provisional_screening_rows": flagged, "third_look": third})
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"),
                                    "years": sorted({k[0] for k in groups}), "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8])
    print(json.dumps({k: v for k, v in checks.items() if k not in ("lists",)}, default=str)[:2500])


if __name__ == "__main__":
    main()
