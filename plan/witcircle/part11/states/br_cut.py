"""Phase 1.2 pocket 13 (second half): Bihar 2024-2026 opening and closing NEET AIR per college, course, seat category,
seat type (general / female), round.

Reads data/br/ (br.py: two reads of every BCECE Board UGMAC allotment result).
- A round's list holds that round's participants: new allotments, upgrades, and seats retained by those who took part
  (Bihar asks for fresh registration and choices each round). Opening / closing AIR count every row listed, as the Board's
  own "Opening and Closing Rank" tables do (2026 R1-R5 checked against them: the third look, below).
- 2024's original First Round list was revised by the Board; the revised one (first part of the round-wise file) is used,
  the original is kept and counted, not used.
- Seat category is the allotted one (UR, BC, EBC, EWS, SC, ST; RCG = Reserved Category Girls, DQ = Disabled Quota, per the
  UGMAC prospectus 3.2 / 3.6; NRI; MM / SM = Muslim / Sikh Minority, as the Board's own opening / closing tables write
  them; WQ read as the prospectus' Ward Quota, marked for review). The candidate's own category and the state ranks are
  kept on the rows.
- Ranks are NEET AIR as printed. State ranks are drawn afresh each round ("3.UR- 91") and are not used across rounds.
Checks (a build is "ok" only when all pass): both reads agree on every list used; no AIR twice in a list; every row has a
college, course, seat category, seat type and AIR; the Board's opening / closing AIR equal ours for every MBBS/BDS group
they print. Nothing earlier is deleted: each run is a new build.

Run: python3 br_cut.py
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
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from rules import put  # noqa: E402
import br  # noqa: E402

DATA = br.OUT
AUTH = "Bihar"
MAIN = ("R1", "R2", "R3")
ORDER = ("R1", "R2", "R3", "STRAY", "SSTRAY")
COURSES = {"M.B.B.S.": "MBBS", "B.D.S.": "BDS"}
REVIEW = {"WQ": "Ward Quota (prospectus documents list)"}
# the Board's opening / closing tables spell out what the result lists abbreviate
BOARD_CAT = {"MUSLIM-MINORITY": "MM", "SIKH-MINORITY": "SM"}
# rounds the Board announced whose results were not out when read: listed, never filled in
PENDING = {(2026, "SSTRAY-2"): "Special Stray Vacancy Round-2 (Adv. BCECEB(UGMAC)-2026/21 dated 08.12.2026)"}


def slug(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper().replace("&", " AND ")).strip("-")


def board_table(path):
    """The Board's opening / closing table: {(institute, course, seat type, category): (AIR open, AIR close)}.
    Rows are bottom-aligned like the result lists (a wrapped institute name sits above its row's line); numbers go to the
    heading whose centre is nearest ("NEET-AIR OPENING RANK", ..., "CAT CLOSING RANK")."""
    out = {}
    for p in pymupdf.open(path):
        ws = p.get_text("words")
        hy = next(w for w in ws if w[4] == "COURSE")[3]
        head = sorted((w for w in ws if abs(w[3] - hy) < 2 and w[0] > 330), key=lambda w: w[0])
        cols, cur = [], []
        for w in head:  # "NEET-AIR OPENING RANK" | "NEET-AIR CLOSING RANK" | "UR OPENING RANK" | ...
            cur.append(w)
            if w[4] == "RANK":
                cols.append(((cur[0][0] + cur[-1][2]) / 2, " ".join(x[4] for x in cur)))
                cur = []
        course_x = next(w for w in ws if w[4] == "COURSE")[0]
        # every row's course cell starts at the course column (left-aligned), whatever the course
        ends = sorted({round(w[3], 1) for w in ws if w[1] > hy and abs(w[0] - course_x) < 3})
        prev = hy + 1
        for y in ends:
            rw = [w for w in ws if prev < w[3] <= y + 1.5]
            prev = y + 1.5
            inst = " ".join(w[4] for w in sorted((w for w in rw if w[2] < course_x - 2), key=lambda w: (round(w[1]), w[0])))
            line = sorted((w for w in rw if w[0] >= course_x - 2 and abs(w[3] - y) < 1.5), key=lambda w: w[0])
            if line[0][4] not in COURSES:
                continue  # veterinary, fisheries, ...: not kept
            vals = {}
            for w in line:  # the six number columns in order: NEET AIR open, close, UR open, close, CAT open, close
                if w[4].isdigit():
                    vals[min(range(len(cols)), key=lambda i: abs(cols[i][0] - (w[0] + w[2]) / 2))] = int(w[4])
            words = [w[4] for w in line[1:] if not w[4].isdigit()]
            out[(inst, COURSES[line[0][4]], words[0].upper(), words[1])] = (vals.get(0), vals.get(1))
    return out


def key(name):
    """Institute names wrap differently in the two kinds of table ("GAYA- DOBHI" / "GAYA-DOBHI"): letters and digits only."""
    return re.sub(r"[^A-Z0-9]", "", name.upper())


# one college printed two ways in different years (spelling / address), by its letters-and-digits key -> the other's
ALIAS = {key("BUDHA INST. OF DENTAL SCIENCE & HOSPITAL"): key("BUDDHA INST. OF DENTAL SCIENCE & HOSPITAL"),
         key("VIRAAT RAMAYAN INSTITUTE OF MEDICAL SCIENCE,KOYLA BELWA, EAST CHAMPARAN"):
             key("VIRAAT RAMAYAN INSTITUTE OF MEDICAL SCIENCES,KOYLA BELWA, PS CHAKIA, EAST CHAMPARAN")}


def resolve(names):
    """{printed name: the name its college is kept under}. Names that differ only in spacing are one; a name the Board's
    list cut short ("BUDDHA INST. OF DENTAL SCIENCE &") is the one longer name it begins; ALIAS joins the rest."""
    by_key = collections.defaultdict(list)
    for n in sorted(names):
        by_key[key(n)].append(n)
    keys = sorted(by_key)
    out = {}
    for k in keys:
        to = ALIAS.get(k, k)
        longer = [o for o in keys if o != to and o.startswith(to)]
        if len(longer) == 1 and len(to) >= 12:
            to = longer[0]
        target = by_key.get(to, by_key[k])
        best = max(target, key=len)
        for n in by_key[k]:
            out[n] = best
    return out


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"br-{now:%Y%m%d-%H%M%S}"
    problems, groups, colleges, used, lists = collect()
    third = compare(groups, problems)
    write(d, now, build, problems, groups, colleges, used, lists, third)


def collect():
    """Rows of every list used -> (problems, groups, colleges, used, lists); reads files only."""
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, groups, colleges, used, lists = [], {}, {}, [], {}
    for _id, year, rnd, title, path in br.LISTS:
        s = summary.get(_id)
        if not s:
            problems.append(f"{_id}: not read")
            continue
        if not s["reads_agree"]:
            problems.append(f"{_id}: the two reads differ")
            continue
        rows = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
        if rnd == "R1-ORIG":
            used.append({"doc": _id, "rows": len(rows), "use": "superseded by the Board's revised First Round list"})
            continue
        for r in rows:
            lists.setdefault((year, r["round"]), {"doc": _id, "rows": []})["rows"].append(r)
    canon = resolve({r["inst"] for L in lists.values() for r in L["rows"] if r["inst"]})
    for (year, rnd), L in sorted(lists.items(), key=lambda kv: (kv[0][0], ORDER.index(kv[0][1]))):
        rows = L["rows"]
        twice = [k for k, n in collections.Counter(r["air"] for r in rows).items() if n > 1]
        if twice:
            problems.append(f"{L['doc']} {rnd}: {len(twice)} AIRs listed twice")
        bad = [r for r in rows if not (r["inst"] and r["course"] in COURSES and r["acat"] and r["stype"] and r["air"])]
        if bad:
            problems.append(f"{L['doc']} {rnd}: {len(bad)} rows without a college, course, category, seat type or AIR")
        used.append({"doc": L["doc"], "year": year, "round": rnd, "rows": len(rows),
                     "status": dict(collections.Counter(r["status"] or "(not printed)" for r in rows))})
        for r in rows:
            if r in bad:
                continue
            cid = f"BR:{slug(canon[r['inst']])}"
            course = COURSES[r["course"]]
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set()})
            c["names"][r["inst"]] += 1
            c["courses"].add(course)
            c["years"].add(year)
            seat = r["stype"].split()[0]
            g = groups.setdefault((year, rnd, cid, course, r["acat"], seat), {"rows": [], "doc": L["doc"], "inst": r["inst"]})
            g["rows"].append(r)
    return problems, groups, colleges, used, lists


def compare(groups, problems):
    """Third look: the Board's own opening / closing AIR (2026 R1-R5) against ours, group by group."""
    third = []
    for _id, year, rnd, title, path in br.OCR:
        table = {(key(i), c, s, BOARD_CAT.get(k, k)): v for (i, c, s, k), v in board_table(br.CACHE / path.rsplit("/", 1)[1]).items()}
        mine = {(key(g["inst"]), course, seat, cat): (min(r["air"] for r in g["rows"]), max(r["air"] for r in g["rows"]))
                for (y, rr, cid, course, cat, seat), g in groups.items() if y == year and rr == rnd}
        for k in [k for k in table if k not in mine]:  # a name the Board's table cut short: the one same-start name
            near = [m for m in mine if m[1:] == k[1:] and m[0][:24] == k[0][:24] and m not in table]
            if len(near) == 1:
                table[near[0]] = table.pop(k)
        same = [k for k, v in table.items() if mine.get(k) == v]
        differ = [(k, v, mine.get(k)) for k, v in table.items() if k in mine and mine[k] != v]
        board_only = [k for k in table if k not in mine]
        ours_only = [k for k in mine if k not in table]
        third.append({"doc": _id, "round": rnd, "board_groups": len(table), "same": len(same), "differ": differ[:10],
                      "board_only": board_only[:10], "ours_only": ours_only[:10],
                      "n": [len(differ), len(board_only), len(ours_only)]})
        if differ or board_only or ours_only:
            problems.append(f"{_id}: {len(differ)} groups differ from the Board's table, {len(board_only)} only in it, "
                            f"{len(ours_only)} only in ours")
    return third


def write(d, now, build, problems, groups, colleges, used, lists, third):
    docs = []
    for (year, rnd, cid, course, cat, seat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["air"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{cat}|{seat}", "build": build, "authority": AUTH,
                     "year": year, "round": rnd, "round_kind": "participants", "main": rnd in MAIN, "college": cid,
                     "course": course, "quota": "UGMAC", "cat": cat, "seat_type": seat, "rank_kind": "AIR",
                     "open": rs[0]["air"], "close": rs[-1]["air"], "held": len(rs),
                     "src": {"doc": g["doc"], "page_of_close": rs[-1]["page"], "rank_of_close": rs[-1]["air"]},
                     **({"review": REVIEW[cat]} if cat in REVIEW else {})})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "names": sorted(c["names"]), "courses": sorted(c["courses"]),
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({k[0] for k in lists})
    rounds = {str(y): [r for r in ORDER if (y, r) in lists] for y in years}
    gaps = [f"{y} {r}" for y in years for r in ORDER if (y, r) not in lists]
    gaps += [f"{y} {r}" for (y, r) in PENDING]
    for (y, r), t in PENDING.items():
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{r}", {
            "state": AUTH, "year": y, "round": r, "kind": "round-missing", "title": f"Bihar {y}: {r} allotment not out yet",
            "text": t, "source": {"name": "BCECE Board UGMAC notices", "url": "https://bceceboard.bihar.gov.in/"}},
            now.isoformat(timespec="seconds"))
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(L["rows"]) for L in lists.values()), "third_look": third, "pending": {f"{y} {r}": t for (y, r), t in PENDING.items()},
              "review_categories": REVIEW, "rank_basis": "NEET AIR as printed",
              "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "gaps": gaps, "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("rounds", "cutoffs", "colleges", "rows")}))
    for t in third:
        print(" third look", t["doc"], t["board_groups"], "same", t["same"], "n", t["n"], t["differ"][:2], t["board_only"][:2], t["ours_only"][:2])
    for u in used:
        print(" ", u)


if __name__ == "__main__":
    main()
