"""Phase 1.2 pocket 14 (second half): Jharkhand 2024-2026 opening and closing state merit (CML) rank per college, course,
allotted category, round.

Reads data/jh/ (jh.py: two reads of every JCECEB state-quota allotment list).
- A round's list holds that round's allotments: fresh allotments and upgrades (with the previous seat printed); a
  candidate who kept an earlier seat without moving is not listed again. Opening / closing count every row listed, as
  the Board's own 2025-26 cut-off table does (checked against it: the third look, below).
- Rank = CML Rank, the candidate's place on the Board's State Merit List of that round (drawn afresh each round, so
  ranks compare inside one round). It is not an All-India rank and is never turned into one. The 2026 Stray and
  Special Stray lists also print NEET AIR: kept beside the CML ranks.
- Category = the allotted one (UR, ST, SC, BC-I, BC-II, EWS). A seat with a disability tag ("UR--Deaf", "BC-I-- Blind",
  "UR-PH") counts in "<category>-PH", the tags kept; the Board's table puts all of them in one PH* column.
- 2024 Round 2: no allotment list published (see jh.py); a gap, never filled in.
Checks (a build is "ok" only when all pass): both reads agree on every list; serials 1..n; no CML rank twice in a list;
every row has a rank, college, course and category; the Board's closing CML rank equals ours for every 2025 MBBS/BDS
group it prints (and it prints none we do not have). Nothing earlier is deleted: each run is a new build.

Run: python3 jh_cut.py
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
import jh  # noqa: E402

DATA = jh.OUT
AUTH = "Jharkhand"
MAIN = ("R1", "R2", "R3")
ORDER = ("R1", "R2", "R3", "STRAY", "SSTRAY", "SSTRAY2", "ADDL")
COURSES = {"M.B.B.S.": "MBBS", "B.D.S.": "BDS"}
# the Board's 2025-26 table numbers its rounds
BOARD_ROUND = {"Round 1": "R1", "Round 2": "R2", "Round 3": "R3", "Round 4": "STRAY", "Round 5": "SSTRAY", "Round 6": "ADDL"}
# rounds held whose allotment list was never published: listed, never filled in
MISSING = {}  # 2024 Round 2: found 15 Dec 2026 on jceceb.jharkhand.gov.in/download/1574.pdf (read; its old note kept)
PORTAL_2024 = "https://web.archive.org/web/20241203175041/https://neetug.jceceb.org.in/Public/Home"
# rounds a year did not hold for MBBS/BDS (the list exists for other courses only, or the round was not held)
NOT_HELD = {(2024, "ADDL"), (2025, "SSTRAY2"), (2026, "ADDL")}
CAT = re.compile(r"(UR|ST|SC|BC-II|BC-I|EWS|PTG)(?:-+(.+))?$")
# "Primitive Tribe" = the Board's PTG seats (its seat matrices: "UR | ST | PTG ST | SC | BC-I | BC-II | EWS")
PTG = re.compile(r"^PrimitiveTribe$", re.I)
# the Board's 2025-26 cut-off table names three colleges its own way: its letters-and-digits key -> ours
BOARD_NAME = {"RAJENDRAINSTITUTEOFMEDICALSCIENCESRIMSRANCHI": "RAJENDRAINSTITUTEOFMEDICALSCIENCESRANCHI",
              "VANANCHALDENTALCOLLEGEANDHOSPITALGARHWA": "VANANCHALDENTALCOLLEGEANDHOSPITALFARATHIYAGARHWA",
              "MAHATMAGANDHIMEMORIALMGMMEDICALCOLLEGEJAMSHEDPUR": "MAHATMAGANDHIMEMORIALMEDICALCOLLEGE"}
# one college printed several ways (address added or left out, short / full name, a garbled printing), by the start of its
# letters-and-digits key -> (the key it is kept under, the name shown; None = its longest printing)
SAME = [("AWADHDENTALCOLLEGE", "AWADHDENTALCOLLEGE", None),
        ("MANIPALTATAMEDICALCOLLEGE", "MANIPALTATAMEDICALCOLLEGE", None),
        ("MEDINIRAIMEDICALCOLLEGE", "MEDINIRAIMEDICALCOLLEGE", None),
        ("MGMMEDICALCOLLEGEDIMNAROADMANGOJAMSHEDPUR", "MAHATMAGANDHIMEMORIALMEDICALCOLLEGE",
         "Mahatma Gandhi Memorial Medical College, Dimna Road, Mango, Jamshedpur"),
        ("MAHATMAGANDHIMEMORIALMEDICALCOLLEGE", "MAHATMAGANDHIMEMORIALMEDICALCOLLEGE",
         "Mahatma Gandhi Memorial Medical College, Dimna Road, Mango, Jamshedpur"),
        ("PHULOJHANOMEDICALCOLLEGE", "PHULOJHANOMEDICALCOLLEGE", None),
        ("SHAHEEDNIRMALMAHTOMEDICALCOLLEGE", "SHAHEEDNIRMALMAHTOMEDICALCOLLEGE", None),
        # 2026 lists print "Sido Kanhu Medical College & Hospital, Dumkado Kanhu Medical College &": the Board's fee notice
        # (notifications/2112.pdf) names it "Sido Kanhu Medical College & Hospital, Dumka"
        ("SIDOKANHUMEDICALCOLLEGE", "SIDOKANHUMEDICALCOLLEGE", "Sido Kanhu Medical College & Hospital, Dumka")]


def slug(name):
    return re.sub(r"[^A-Z0-9]+", "-", name.upper().replace("&", " AND ")).strip("-")


def key(name):
    return re.sub(r"[^A-Z0-9]", "", name.upper())


def category(acat):
    """'BC-I-- Blind' -> ('BC-I-PH', 'Blind'); 'UR' -> ('UR', None); anything else -> (None, None)."""
    s = re.sub(r"\s+", "", acat)
    if PTG.match(s):
        return "PTG", None
    m = CAT.match(s)
    if not m:
        return None, None
    return (m.group(1) + "-PH", m.group(2)) if m.group(2) else (m.group(1), None)


def canon_of(names):
    """{printed name: (key kept, name shown)}: same letters-and-digits = one; SAME joins the rest."""
    group, shown = {}, {}
    for n in names:
        k = key(n)
        hit = next(((g, s) for p, g, s in SAME if k.startswith(p)), (k, None))
        group[n] = hit[0]
        if hit[1]:
            shown[hit[0]] = hit[1]
    for g in set(group.values()):
        shown.setdefault(g, max((n for n in group if group[n] == g), key=len))
    return {n: (g, shown[g]) for n, g in group.items()}


def board_table():
    """The Board's 2025-26 cut-off: {(college key, course, round, category): closing CML rank}; 0 = no seat allotted."""
    out, inst = {}, None
    cats = ["UR", "ST", "SC", "BC-I", "BC-II", "EWS", "PH*"]
    for p in pymupdf.open(jh.CACHE / jh.CUT[0][3]):
        for t in p.find_tables().tables:
            for r in t.extract():
                cs = [jh.cell(c) for c in r]
                if cs[2] not in BOARD_ROUND:
                    continue
                inst = cs[0] or inst
                if cs[1] not in COURSES:
                    continue
                for i, c in enumerate(cats):
                    out[(inst, COURSES[cs[1]], BOARD_ROUND[cs[2]], c)] = int(cs[3 + 2 * i])
    return out


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"jh-{now:%Y%m%d-%H%M%S}"
    problems, groups, colleges, used, lists, canon = collect()
    third = compare(groups, problems, canon)
    write(d, now, build, problems, groups, colleges, used, lists, third)


def collect():
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    problems, groups, colleges, used, lists = [], {}, {}, [], {}
    for _id, year, rnd, title, name in jh.LISTS:
        s = summary.get(_id)
        if not s:
            problems.append(f"{_id}: not read")
            continue
        if not s["reads_agree"]:
            problems.append(f"{_id}: the two reads differ")
            continue
        if s["checks"]:
            problems.append(f"{_id}: {s['checks']}")
        rows = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
        used.append({"doc": _id, "year": year, "round": rnd, "rows": s["rows"], "mbbs_bds": len(rows)})
        if rows:
            lists[(year, rnd)] = {"doc": _id, "rows": rows}
    canon = canon_of({r["inst"] for L in lists.values() for r in L["rows"]})
    for (year, rnd), L in lists.items():
        for r in L["rows"]:
            cat, tag = category(r["acat"])
            if not cat:
                problems.append(f"{L['doc']} sl {r['sno']}: category {r['acat']!r} not known")
                continue
            k, best = canon[r["inst"]]
            cid = f"JH:{slug(best)}"
            course = COURSES[r["course"]]
            c = colleges.setdefault(cid, {"names": collections.Counter(), "courses": set(), "years": set(), "key": k})
            c["names"][r["inst"]] += 1
            c["courses"].add(course)
            c["years"].add(year)
            g = groups.setdefault((year, rnd, cid, course, cat), {"rows": [], "doc": L["doc"], "tags": collections.Counter()})
            g["rows"].append(r)
            if tag:
                g["tags"][tag] += 1
    return problems, groups, colleges, used, lists, canon


ROW = re.compile(r"(?<!\d)(\d{1,5}) (19\d{6}) \d{10,12} ")


def reg_rows(name):
    """{the Board's registration no. (19xxxxxx): serial no.} from a list's text. Held in memory for the third look only,
    never stored."""
    out = {}
    for p in pymupdf.open(jh.CACHE / name):
        for m in ROW.finditer(" ".join(p.get_text().split())):
            out.setdefault(m.group(2), int(m.group(1)))
    return out


def held_after_r2(canon):
    """The Board's 2025-26 table ranks Round 2 by the seats held after Round 2: the Round 2 list, plus the Round 1 seats
    of those not in it, everyone placed on the Round 2 State Merit List (its serial = State CML rank).
    -> ({(college key, course, Board column): closing rank}, Round 1 seats kept, Round 1 holders not on it, counts)."""
    merit = reg_rows(jh.MERIT[0][3])
    r1, r2 = reg_rows("1780.pdf"), reg_rows("1852.pdf")
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    rows1 = {r["sno"]: r for r in (json.loads(x) for x in gzip.open(DATA / "jh_2025_R1.jsonl.gz", "rt"))}
    rows2 = [json.loads(x) for x in gzip.open(DATA / "jh_2025_R2.jsonl.gz", "rt")]
    out, kept, no_rank = {}, 0, 0

    def add(r, rank):
        cat, _ = category(r["acat"])
        if cat and cat != "PTG":
            k = (canon[r["inst"]][0], COURSES[r["course"]], "PH*" if cat.endswith("-PH") else cat)
            out[k] = max(out.get(k, 0), rank)
    for r in rows2:
        add(r, r["crank"])
    for reg, sno in r1.items():
        if reg in r2 or sno not in rows1:
            continue
        if reg not in merit:
            no_rank += 1
            continue
        add(rows1[sno], merit[reg])
        kept += 1
    counts = {"r1": len(r1), "r1_rows": summary["jh_2025_R1"]["rows"], "r2": len(r2), "r2_rows": summary["jh_2025_R2"]["rows"]}
    return out, kept, no_rank, counts


def compare(groups, problems, canon):
    """Third look: the Board's closing CML rank (2025 R1 - Additional) against ours, group by group."""
    table = board_table()
    keys = {}
    for (year, rnd, cid, course, cat), g in groups.items():
        if year == 2025:
            keys.setdefault(cid, canon[g["rows"][0]["inst"]][0])
    mine, per2 = {}, {}
    for (year, rnd, cid, course, cat), g in groups.items():
        if year != 2025 or cat == "PTG":  # the Board's table has no PTG column
            continue
        c = "PH*" if cat.endswith("-PH") else cat
        m = max(r["crank"] for r in g["rows"])
        into = per2 if rnd == "R2" else mine
        into[(keys[cid], course, rnd, c)] = max(into.get((keys[cid], course, rnd, c), 0), m)
    held, kept, no_rank, counts = held_after_r2(canon)
    held = {(ck, course, "R2", c): v for (ck, course, c), v in held.items()}
    if counts["r1"] != counts["r1_rows"] or counts["r2"] != counts["r2_rows"]:
        problems.append(f"2025 R1 / R2 lists: registration numbers found for {counts['r1']} / {counts['r2']} of "
                        f"{counts['r1_rows']} / {counts['r2_rows']} rows")
    # the Board's table cuts no names short but adds or drops the address: match by the one key that begins the other
    named = {}
    for inst in {k[0] for k in table}:
        bk = key(inst)
        if bk in BOARD_NAME:
            named[inst] = BOARD_NAME[bk]
            continue
        hit = [k for k in set(keys.values()) if k.startswith(bk) or bk.startswith(k)]
        named[inst] = hit[0] if len(hit) == 1 else None
        if len(hit) != 1:
            problems.append(f"Board table college {inst!r}: {len(hit)} of ours match")
    board = {(named[i], c, r, k): v for (i, c, r, k), v in table.items() if named[i]}
    exact = {k: v for k, v in board.items() if k[2] != "R2"}
    same = [k for k, v in exact.items() if v and mine.get(k) == v]
    differ = [(k, v, mine.get(k)) for k, v in exact.items() if v and k in mine and mine[k] != v]
    board_only = [k for k, v in exact.items() if v and k not in mine]
    ours_only = [k for k in mine if not board.get(k)]
    # Round 2: the Board counts seats held after the round (who joined is not published), so its closing rank must lie
    # between the Round 2 list's own closing (on the same merit list) and the one with every unmoved Round 1 seat kept
    r2keys = {k for k, v in board.items() if k[2] == "R2" and v} | set(per2) | set(held)
    r2_out = [(k, per2.get(k, 0), board.get(k, 0), held.get(k, 0)) for k in sorted(r2keys)
              if not (per2.get(k, 0) <= board.get(k, 0) <= held.get(k, 0) and (board.get(k, 0) or not per2.get(k)))]
    r2_at_held = sum(1 for k in r2keys if board.get(k) and board.get(k) == held.get(k))
    if differ or board_only or ours_only or r2_out:
        problems.append(f"2025 cut-off table: {len(differ)} groups differ, {len(board_only)} only in it, {len(ours_only)} only "
                        f"in ours; Round 2: {len(r2_out)} outside the bounds")
    return [{"doc": jh.CUT[0][0], "board_groups": sum(1 for v in exact.values() if v), "same": len(same),
             "differ": differ[:10], "board_only": board_only[:10], "ours_only": ours_only[:10],
             "n": [len(differ), len(board_only), len(ours_only)],
             "r2": {"groups": len(r2keys), "within_bounds": len(r2keys) - len(r2_out), "equal_to_all_kept": r2_at_held,
                    "outside": r2_out[:10]},
             "r2_measure": f"the Board's Round 2 = seats held after Round 2, on the Round 2 State Merit List; bounds: the Round 2 "
                           f"list alone, and it + {kept} Round 1 seats of candidates not in it; {no_rank} Round 1 holders "
                           f"not on that merit list"}]


def write(d, now, build, problems, groups, colleges, used, lists, third):
    docs = []
    for (year, rnd, cid, course, cat), g in groups.items():
        rs = sorted(g["rows"], key=lambda r: r["crank"])
        air = [r["air"] for r in rs if r["air"]]
        docs.append({"_id": f"{build}|{year}|{rnd}|{cid}|{course}|{cat}", "build": build, "authority": AUTH,
                     "year": year, "round": rnd, "round_kind": "allotted in the round (new and upgraded)", "main": rnd in MAIN,
                     "college": cid, "course": course, "quota": "STATE", "cat": cat,
                     "rank_kind": "JCECEB State Merit List (CML) rank of the round", "open": rs[0]["crank"],
                     "close": rs[-1]["crank"], "held": len(rs),
                     **({"air_printed": {"open": min(air), "close": max(air)}} if air and len(air) == len(rs) else {}),
                     **({"pwd_tags": dict(g["tags"])} if g["tags"] else {}),
                     "src": {"doc": g["doc"], "page_of_close": rs[-1]["page"], "sno_of_close": rs[-1]["sno"],
                             "rank_of_close": rs[-1]["crank"]}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for cid, c in colleges.items():
        d.wc_colleges.update_one({"_id": cid}, {"$set": {"authority": AUTH, "state": AUTH, "name": c["names"].most_common(1)[0][0],
                                                         "names": sorted(c["names"]), "courses": sorted(c["courses"]),
                                                         "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    years = sorted({k[0] for k in lists})
    rounds = {str(y): [r for r in ORDER if (y, r) in lists] for y in years}
    gaps = [f"{y} {r}" for y in years for r in ORDER if (y, r) not in lists and (y, r) not in NOT_HELD
            and not any(u["year"] == y and u["round"] == r for u in used)]  # a list read with no MBBS/BDS rows: not held for them
    checks = {"lists_used": used, "rounds": rounds, "cutoffs": len(docs), "colleges": len(colleges),
              "rows": sum(len(L["rows"]) for L in lists.values()), "third_look": third,
              "missing": {f"{y} {r}": t for (y, r), t in MISSING.items()}, "rank_basis": docs[0]["rank_kind"] if docs else None,
              "college_years": {cid: sorted(c["years"]) for cid, c in colleges.items()}}
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"), "years": years,
                                    "gaps": gaps, "ok": not problems, "problems": problems, "checks": checks})
    for (y, r) in lists:  # a round noted missing earlier and read now: the note says so (its old text kept in its history)
        nid = f"STATE:{AUTH}:{y}:{r}"
        if (d.wc_college_notes.find_one({"_id": nid}) or {}).get("kind") == "round-missing":
            put(d.wc_college_notes, nid, {"state": AUTH, "year": y, "round": r, "kind": "round-source",
                                          "title": f"Jharkhand {y} {r}: allotment list read",
                                          "text": "JCECEB's own list (its site's downloads), read by both readers.",
                                          "source": {"name": "JCECEB", "url": "https://jceceb.jharkhand.gov.in/download/1574.pdf"}},
                now.isoformat(timespec="seconds"))
    for (y, r), why in MISSING.items():
        put(d.wc_college_notes, f"STATE:{AUTH}:{y}:{r}", {
            "state": AUTH, "year": y, "round": r, "kind": "round-missing", "title": f"Jharkhand {y} Round 2: allotment list not published",
            "text": "JCECEB held a 2nd Round of state-quota counselling in 2024 (its merit list, not-eligible list and the vacant seats "
                    "after it are on the Board's portal), but the portal never linked a Round 2 allotment list and the Board's file "
                    "storage holds none. So Witcircle shows no Jharkhand 2024 Round 2 closing rank; Rounds 1 and 3, Stray and "
                    "Special Stray are shown.",
            "source": {"name": "JCECEB NEET (UG) portal, Internet Archive copy of 03 Dec 2024", "url": PORTAL_2024}, "why": why},
            now.isoformat(timespec="seconds"))
    print(build, "ok" if not problems else "PROBLEMS", problems[:8], "gaps", gaps)
    print(json.dumps({k: v for k, v in checks.items() if k in ("rounds", "cutoffs", "colleges", "rows")}))
    for t in third:
        print(" third look", t["board_groups"], "same", t["same"], "n", t["n"], t["differ"][:3], t["board_only"][:3], t["ours_only"][:3])


if __name__ == "__main__":
    main()
