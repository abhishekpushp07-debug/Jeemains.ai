"""Phase 1.2 pocket 9 (second half): Tamil Nadu 2024-2026 opening and closing ranks per college, course, quota, category, round.

Reads data/tn/ (tn.py: two reads of every Selection Committee MBBS/BDS allotment list).
- One list per year, round and quota: the "Final" list when Tamil Nadu published one, else the latest provisional list;
  the others stay kept as documents, unused.
- Quota: the list's own (GQ 92.5%, GQ 7.5% government-school, MQ, special categories); in row-wise lists each row's
  allotment cell says its seat ("GQ_MBBS (Govt. Colleges)", "MQ_BDS (SF Colleges)", "NRI_MBBS (SF Colleges)").
- Category: Government Quota lists print the candidate's community, not the seat's category, so GQ cutoffs are by the
  candidate's community (with a special seat such as "CMC 20%" or "IRT Ward" kept apart); MQ lists print the seat's category.
- Ranks are Tamil Nadu's merit ranks (GQ and MQ lists separate), ties marked 249, 249A; "0" (NRI) is unranked and those
  seats go by NEET marks. A list printing "ALLOTTED FROM / ALLOTTED TO" and a status ("Retained", ...) lists every seat
  held after its round ("holding": its closing rank is the last rank holding that seat then); other lists hold only
  that round's allotments ("new"). Rows holding no seat ("NRI Lapsed") are counted and left out of the cutoffs.
Checks (a build is "ok" only when all pass): both reads agree on every list used; no rank twice in a list; marks never
rise as rank worsens; every row has its college. Nothing earlier is deleted: each run is a new build.

Run: python3 tn_cut.py
"""
import collections
import datetime as dt
import gzip
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db  # noqa: E402

DATA = Path(__file__).parent / "data" / "tn"
AUTH = "Tamil Nadu"
MAIN = ("SPECIAL", "R1", "R2", "R3")
TYPES = {"Govt. Colleges": "government", "SF Colleges": "self-financing", "ESIC": "ESIC", "Private": "private", "Govt.": "government"}


def rank_key(r):
    m = re.match(r"^(\d+)([A-Z]?)$", r or "")
    return (int(m.group(1)), m.group(2)) if m and int(m.group(1)) > 0 else None


def slug(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper().replace("&", " AND ")).strip("-")


def resolver(all_rows):
    """Some lists print a college's name cut short (2026 Round 3's 7.5% list: "GOVERNMENT DHARMAPURI MEDICAL COLLEGE,").
    A printed name maps to the one fuller name, seen in Tamil Nadu's own lists, that begins with it; when several do, to the
    fuller name the same candidate (same year, quota, rank) holds in another list; else it stays as printed (for review)."""
    names = {r["college"].rstrip(" .,") for _, _, r in all_rows if r["college"]}
    by_rank = collections.defaultdict(set)
    for (year, quota), _, r in all_rows:
        if r["college"]:
            by_rank[(year, quota, r["rank"])].add(r["college"].rstrip(" .,"))
    unresolved = collections.Counter()

    def full(key, r):
        n = r["college"].rstrip(" .,")
        longer = [m for m in names if m != n and m.startswith(n) and m[len(n)] in " ,.("]
        if not longer:
            return n
        if len(longer) == 1:
            return longer[0]
        same = [m for m in by_rank[(key[0], key[1], r["rank"])] if m in longer]
        if len(same) == 1:
            return same[0]
        unresolved[n] += 1
        return n
    return full, unresolved


def seat(row, quota):
    """(seat quota, course, college type, category) of one row."""
    m = re.match(r"^((?:[A-Za-z0-9.]+_)*)(MBBS|BDS)\s*\(?([^)]*)\)?", row["allot"] or "")
    if m:  # "GQ_MBBS (Govt. Colleges)", "NRI_Lapsed_MBBS (SF Colleges)" (an NRI seat that lapsed), 7.5%: "MBBS (Govt. Colleges)"
        q, course = m.group(1).rstrip("_").upper() or quota, m.group(2)
        kind = TYPES.get(m.group(3).strip(), m.group(3).strip() or None)
    else:  # college-wise lists: no allotment cell; a dental college's seat is BDS
        q, course, kind = quota, "BDS" if "DENTAL" in row["college"].upper() else "MBBS", None
    if quota in ("GQ7.5", "SPORTS", "EXS", "PWD", "SPECIALCAT"):
        q = quota
    if q in ("MQ", "NRI") or quota == "MQ":
        cat = row["cat"] or q
    else:
        cat = row["comm"] + (f" | {row['cat']}" if row["cat"] else "")
    return q, course, kind, cat


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"tn-{now:%Y%m%d-%H%M%S}"
    summary = json.loads((DATA / "summary.json").read_text())
    pick = {}
    for s in sorted(summary, key=lambda s: (s["stage"] == "final", s["date"])):
        # main rounds: final beats provisional, then the latest date; stray-type rounds: every list is its own round,
        # named by its date (Tamil Nadu ran two special stray rounds in December 2025)
        rnd = s["round"] if s["round"] in MAIN else f"{s['round']}-{s['date'][8:10]}{s['date'][5:7]}"
        pick[(s["year"], rnd, s["quota"])] = s
    problems, checks, groups, colleges = [], {}, {}, {}
    used = []
    loaded = {k: [json.loads(x) for x in gzip.open(DATA / f"{s['doc']}.jsonl.gz", "rt")] for k, s in pick.items()}
    full, unresolved = resolver([((k[0], k[2]), s, r) for k, s in pick.items() for r in loaded[k]])
    for (year, rnd, quota), s in sorted(pick.items()):
        if not s["reads_agree"]:
            problems.append(f"{s['doc']}: the two reads differ")
        rows = loaded[(year, rnd, quota)]
        ranked = [r for r in rows if rank_key(r["rank"])]
        twice = [k for k, n in collections.Counter(r["rank"] for r in ranked).items() if n > 1]
        if twice:
            problems.append(f"{s['doc']}: {len(twice)} ranks listed twice")
        srt = sorted(ranked, key=lambda r: rank_key(r["rank"]))
        rises = sum(1 for a, b in zip(srt, srt[1:]) if (b["marks"] or 0) > (a["marks"] or 0))
        if rises:
            problems.append(f"{s['doc']}: marks rise {rises} times as rank worsens")
        noseat = [r for r in rows if not r["college"] and re.search(r"LAPS|NOT ALLOT|CANCEL", f"{r['cat']} {r['status']}".upper())]
        nocol = sum(1 for r in rows if not r["college"]) - len(noseat)
        if nocol:
            problems.append(f"{s['doc']}: {nocol} rows without a college")
        kind_of_list = "holding" if any(r["status"].upper().startswith("RETAIN") for r in rows) else "new"
        used.append({"doc": s["doc"], "rows": len(rows), "unranked": len(rows) - len(ranked), "stage": s["stage"],
                     "kind": kind_of_list, "no_seat": len(noseat)})
        rank_kind = "TN MQ rank" if quota == "MQ" else "TN GQ rank"
        for r in rows:
            if not r["college"]:
                continue
            q, course, kind, cat = seat(r, quota)
            name = full((year, quota), r)
            cid = f"TN:{slug(name)}"
            c = colleges.setdefault(cid, {"names": collections.Counter(), "types": collections.Counter(), "courses": set()})
            c["names"][name] += 1
            if kind:
                c["types"][kind] += 1
            c["courses"].add(course)
            g = groups.setdefault((year, rnd, cid, course, q, cat), {"rows": [], "doc": s["doc"], "rank_kind": rank_kind,
                                                                     "kind": kind_of_list})
            g["rows"].append(r)
    docs = []
    for (year, rnd, cid, course, q, cat), g in groups.items():
        ranked = sorted((r for r in g["rows"] if rank_key(r["rank"])), key=lambda r: rank_key(r["rank"]))
        marks = sorted(r["marks"] for r in g["rows"] if r["marks"] is not None)
        first, last = (ranked[0], ranked[-1]) if ranked else (None, None)
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{q}|{cat}", "build": build, "authority": AUTH, "year": year,
                     "round": rnd, "round_kind": g["kind"], "main": rnd in MAIN, "college": cid, "course": course, "quota": q,
                     "cat": cat, "rank_kind": g["rank_kind"] if ranked else "NEET marks",
                     # numbers, so they compare as ranks; a rank printed with a letter ("138A") keeps its printing beside
                     "open": rank_key(first["rank"])[0] if first else None, "close": rank_key(last["rank"])[0] if last else None,
                     **({"open_printed": first["rank"], "close_printed": last["rank"]}
                        if ranked and (rank_key(first["rank"])[1] or rank_key(last["rank"])[1]) else {}),
                     "open_marks": first["marks"] if first else (marks[-1] if marks else None),
                     "close_marks": last["marks"] if last else (marks[0] if marks else None),
                     "held": len(g["rows"]), "src": {"doc": g["doc"], "sno_of_close": (last or g["rows"][0])["sno"],
                                                     "page_of_close": (last or g["rows"][0]).get("page")}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {
            "authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0], "courses": sorted(c["courses"]),
            "type": c["types"].most_common(1)[0][0] if c["types"] else None, "seen_at": now.isoformat(timespec="seconds"),
            "review": None if c["types"] else "type not printed in the college-wise lists"}}, upsert=True)
    checks.update({"lists_used": used, "reads_agree": f"{sum(1 for u in used if pick_ok(summary, u['doc']))} of {len(used)} lists",
                   "cutoffs": len(docs), "colleges": len(colleges), "rows": sum(u["rows"] for u in used),
                   "names_cut_short_unresolved": dict(unresolved),
                   "categories": "GQ by candidate's community (not printed per seat); MQ by seat category"})
    years = sorted({k[0] for k in pick})
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8])
    print(json.dumps({k: v for k, v in checks.items() if k != "lists_used"})[:800])
    print(sorted({(k[0], k[1]) for k in pick}))


def pick_ok(summary, doc):
    return next(s["reads_agree"] for s in summary if s["doc"] == doc)


if __name__ == "__main__":
    main()
