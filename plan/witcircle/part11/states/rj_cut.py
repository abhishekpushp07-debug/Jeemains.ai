"""Phase 1.2 pocket 9r (build): Rajasthan 2026 MBBS/BDS opening and closing NEET All India Ranks.

Input: rj.py's lists (both reads agree on every field). Round 2 and Round 3 lists hold every seat holder after the
round (remarks "Did not opt for Upgradation", "Retained Round 1 Seat", "Upgraded", "Fresh Allotted in Round 2"); the
revised Round 2 PwBD list replaces those candidates' Round 2 rows (matched by registration, in memory). Round 1 is the
provisional list (the final Round 1 file is a scan without text). Stray lists only that round's allotments.
Seat = college + seat type printed in brackets (Government / Management / NRI / General = private college's state seat).
Checks (all must pass for ok):
  1. No NEET rank twice in a list (rj.py).
  2. Every Round 3 row's printed Round 2 college and category equal that candidate's Round 2 row.
  3. Round 1 holders per college / seat type / category never exceed the Board's Round 1 seat matrix.
Reported, not blocking: how many Round 2 rows print a Round 1 seat that differs from the provisional Round 1 list
(provisional vs final).
Run: python3 rj_cut.py [dry]
"""
import datetime as dt
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db  # noqa: E402
from rules import put  # noqa: E402

STATE = "Rajasthan"
DATA = Path(__file__).parent / "data" / "rj"
MIRROR = DATA / "mirror"
ROUND_NAME = {"R1": "Round 1 (provisional)", "R2": "Round 2", "R3": "Round 3", "STRAY": "Stray Vacancy Round"}
CATS = {"UR": "Unreserved", "EB": "EWS", "MB": "MBC", "OB": "OBC", "SC": "SC", "ST": "ST", "SA": "Sahariya"}
# the seat matrix's short / longer spellings of three colleges -> the allotment lists' spelling (both normalised)
MATRIX_ALIAS = {"ruhscmsjaipur": "ruhscollegeofmedicalsciencesjaipur",
                "drsstantiadentalcollegehospitalandresearchcentersriganganagar": "drsstantiadentalcollegehospitalresearchcentresriganganagar"}
# private colleges the allotment lists spell otherwise than the matrix (list -> matrix, each pair read by eye, same town)
LIST_ALIAS = {"darshandentalcollegehospitaludaipur": "darshandentalcollegeudaipur",
              "surenderadentalcollegeresearchinstitutesriganganagar": "surendradentalcollegesriganganagar",
              "mahatmagandhidentalcollegeandhospitaljaipur": "mahatmagandhidentalcollegejaipur",
              "geetanjaliinstituteofmedicalsciencesjaipur": "geetanjaliinstitueofmedicalsciencesjaipur",
              "rrdentalcollegehospitaludaipur": "rrdentalcollegeudaipur",
              "daswanidentalcollegeandresearchcentrekota": "daswanidentalcollegekota",
              "geetanjalidentalandresearchinstituteudaipur": "geetanjalidentalresearchinstituteudaipur",
              "maharajagangasinghdentalcollegeresearchcentresriganganagar": "maharajagangasinghdcganganagar",
              "nationalinstituteofmedicalsciencesresearchnimsjaipur": "nationalinstituteofmedicalscienceresearchnimsjaipur",
              "jnuinstituteformedicalsciencesresearchcentrejaipur": "jaipurnationaluniversityinstituteofmedicalsciencesandresearchcentrejaipur",
              "aryamedicalcollegeandhospitaljaipur": "aryamedicalcollegeandhospital",
              "americanintinstofmedscudaipur": "americaninternationalinstituteofmedicalsciencesbedwas"}

SOURCE = {"name": "Rajasthan NEET UG Counselling Board 2026: seat matrix and allotment results (official files, exampath.in mirror)",
          "url": "https://exampath.in/downloads/neet-ug/rajasthan"}


def norm(name):
    name = re.sub(r",?\s*(govt\.?|mgmt\.?|nri|gen\.?)\s*seat\s*$", "", name.strip(), flags=re.I)
    return re.sub(r"[^a-z0-9]", "", name.lower())


def split(inst):
    m = re.fullmatch(r"(.*?)\s*\((Government|Management|NRI|General)\)", inst)
    return (m.group(1), m.group(2)) if m else (inst, None)


def matrix():
    """{(norm name, seat type, category): seats} from the Round 1 seat matrix; a section's type is named by its Total row."""
    out, pending = {}, []
    heads = ["URB", "URG", "EBB", "EBG", "MBB", "MBG", "OBB", "OBG", "SCB", "SCG", "STB", "STG", "SAB", "SAG"]
    with pdfplumber.open(MIRROR / "ep_seat-matrix-2026-r1.pdf") as pl:
        for p in pl.pages:
            for t in p.extract_tables():
                for r in t:
                    cs = [" ".join((c or "").split()) for c in r]
                    if len(cs) != 17:
                        continue
                    if cs[1].startswith("Total ("):
                        lab = cs[1]
                        kind = "Government" if "Govt" in lab else "NRI" if "NRI" in lab else "Management" if "Mgmt" in lab else "General" if "Gen" in lab else None
                        for name, nums in pending:
                            key = re.sub(r"(govtseat|mgmtseat|genseat|rajasthan|mgmt)$", "", norm(name))  # the matrix's own suffixes
                            key = MATRIX_ALIAS.get(key, key)
                            for h, n in zip(heads, nums):
                                if n.isdigit():
                                    out[(key, kind, h)] = out.get((key, kind, h), 0) + int(n)
                            out[(key, kind, "*")] = out.get((key, kind, "*"), 0) + int(nums[-1] or 0)
                        pending = []
                    elif cs[0].isdigit():
                        pending.append((cs[1], cs[2:]))
    return out


def load(_id):
    return [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]


def main():
    dry = "dry" in sys.argv[1:]
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    build = "rj-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    checks, problems, info = Counter(), Counter(), Counter()
    for _id in ("rj_2026_R1", "rj_2026_R2", "rj_2026_R2_PWBD", "rj_2026_R3", "rj_2026_STRAY"):
        s = summary.get(_id)
        if not s or not s["reads_agree"] or s["checks"]:
            problems[f"{_id}: reads not agreed / checks {s and s['checks']}"] += 1
    if problems:
        print(dict(problems))
        return
    r1, r2, pw, r3, st = (load(x) for x in ("rj_2026_R1", "rj_2026_R2", "rj_2026_R2_PWBD", "rj_2026_R3", "rj_2026_STRAY"))
    pw_regs = {r["reg"] for r in pw}
    r2 = [r for r in r2 if r["reg"] not in pw_regs] + pw
    info["Round 2 rows replaced by the revised PwBD list"] = len(pw_regs)
    by2 = {r["reg"]: r for r in r2}
    by1 = {r["reg"]: r for r in r1}
    for r in r3:  # 2
        if not r["prev_inst"]:
            continue
        p = by2.get(r["reg"])
        if p is None:
            info["Round 3 rows printing a Round 2 seat, candidate not in the Round 2 list"] += 1
        elif (p["inst"], p["acat"]) == (r["prev_inst"], r["prev_cat"]):
            checks["Round 3 rows whose Round 2 seat equals the Round 2 list"] += 1
        else:
            problems[f"Round 3 AIR {r['air']}: prints Round 2 {r['prev_inst']} {r['prev_cat']}, Round 2 list {p['inst']} {p['acat']}"] += 1
    for r in r2:
        if r["prev_inst"]:
            p = by1.get(r["reg"])
            k = "equal" if p and (p["inst"], p.get("acat")) == (r["prev_inst"], r["prev_cat"]) else "differ / not in provisional list"
            info[f"Round 2 rows' Round 1 seat vs provisional Round 1: {k}"] += 1
    seats = matrix()
    per, alias = Counter(), {}
    for r in r1:  # 3
        name, kind = split(r["inst"])
        n = norm(name)
        if n in LIST_ALIAS:
            info[f"list name read as the matrix's: {n} -> {LIST_ALIAS[n]}"] = 1
        per[(LIST_ALIAS.get(n, n), kind, r["acat"])] += 1
    for (n, kind, c), v in per.items():
        cap = seats.get((n, kind, c))
        if cap is None and kind in ("Management", "NRI") and (n, kind, "*") in seats:
            cap = seats[(n, kind, "*")]  # NRI / private management seats are not split by category in the matrix
            v = sum(x for (n2, k2, _), x in per.items() if (n2, k2) == (n, kind))
        if cap is None:
            problems[f"seat matrix: {n} {kind} {c} not in the matrix"] += 1
        elif v > cap:
            problems[f"seat matrix: {n} {kind} {c}: {v} held, matrix {cap}"] += 1
        else:
            checks["Round 1 groups within the seat matrix"] += 1
    cut = {}
    for rnd, rows, doc in (("R1", r1, "rj_2026_R1"), ("R2", r2, None), ("R3", r3, "rj_2026_R3"), ("STRAY", st, "rj_2026_STRAY")):
        g = defaultdict(list)
        for r in rows:
            name, kind = split(r["inst"])
            if kind is None:
                problems[f"{rnd}: seat type not read in {r['inst']!r}"] += 1
                continue
            src = doc or ("rj_2026_R2_PWBD" if r["reg"] in pw_regs else "rj_2026_R2")
            g[(name, kind, r["course"], r["acat"])].append((r["air"], r["page"], r["sno"], src, r["score"]))
        for (name, kind, course, cat), v in g.items():
            lo, hi = min(v), max(v)
            cut[(rnd, name, kind, course, cat)] = {"open": lo[0], "close": hi[0], "n": len(v), "score": hi[4],
                                                   "src": {"doc": hi[3], "page": hi[1], "sno": hi[2]}}
    print(build, dict(checks), dict(info), len(cut), "groups")
    for k, v in list(problems.items())[:30]:
        print("  ", v, k)
    if dry:
        return
    code = {n: f"RJ:{norm(n)[:40]}" for n in {k[1] for k in cut}}
    rows = [{"_id": f"{build}:2026:{rnd}:{code[name]}:{course}:{kind}:{cat}", "build": build, "authority": STATE, "year": 2026, "round": rnd,
             "round_name": ROUND_NAME[rnd], "stray": rnd == "STRAY",
             "version": "provisional (the final Round 1 list is a scan without text)" if rnd == "R1" else "as published by the Board",
             "college": code[name], "course": course, "quota": kind, "cat": cat, "open": v["open"], "close": v["close"], "score": v["score"],
             "held": v["n"], "new": None, "rank_kind": "AIR", "source": "official", "src": v["src"]}
            for (rnd, name, kind, course, cat), v in cut.items()]
    d.wc_college_cutoffs.insert_many(rows, ordered=False)
    for name, c in code.items():
        kinds = {r["quota"] for r in rows if r["college"] == c}
        put(d.wc_colleges, c, {"name": name, "state": STATE, "authority": STATE, "build": build, "years": [2026],
                               "type": "government" if "Government" in kinds else "private",
                               "courses": sorted({r["course"] for r in rows if r["college"] == c})}, now)
    for k in sorted({r["cat"] for r in rows}):
        put(d.wc_college_categories, f"{STATE}:{k}", {"authority": STATE, "code": k,
             "plain": f"{CATS.get(k[:2], k[:2])}, {'female' if k.endswith('G') else 'general (boys and girls)'}", "source": SOURCE,
             "review": "last letter B / G read as the matrix's two columns per category (G = seats for girls): brochure to confirm"}, now)
    for y in (2024, 2025):
        put(d.wc_college_notes, f"STATE:{STATE}:{y}", {"state": STATE, "year": y, "kind": "year-missing",
             "title": f"Rajasthan {y}: Board's lists not reachable",
             "text": ("The 2024 counselling portal was not found; " if y == 2024 else
                      "The 2025 portal (rajugneet2025.in) is now a domain for sale; the Internet Archive keeps only its later-round files "
                      "(allotted lists of 17.11, 16.12 and 26.12.2025), not Rounds 1-3; ") + "no mirror of the official files was found.",
             "source": {"name": "Rajasthan NEET UG Counselling Board", "url": "https://rajugneet2026.com/"}}, now)
    ok = not problems and len(rows) > 0
    d.wc_college_builds.insert_one({"_id": build, "authority": STATE, "at": now, "ok": bool(ok), "years": [2026], "gaps": [],
                                    "checks": {**dict(checks), **dict(info)}, "problems": dict(problems),
                                    "colleges": len(code), "sources": "official (mirror copy)"})
    print(build, "ok" if ok else "NOT ok", len(rows), "rows")


if __name__ == "__main__":
    main()
