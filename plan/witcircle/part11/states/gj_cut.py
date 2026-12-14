"""Phase 1.2 pocket 7g (build): Gujarat (ACPUGMEC) 2026 MBBS/BDS opening and closing NEET All India Ranks.

Input: the four merit-wise allotment lists read twice by gj.py (both readers agreed on every field used).
A list is a "held after the round" list when it carries seats from earlier rounds (Adm Round < its round);
then its closing rank is the highest AIR holding the seat after that round. A list with only its own round's
allotments gives that round's own opening/closing.
Checks (all must pass for ok):
  1. Seat matrix: Round 1 holders per college / quota / category never exceed ACPUGMEC's Round 1 seat matrix.
  2. Score order: sorted by AIR, NEET scores never rise (two independent columns of the list agree).
  3. Third look: ACPUGMEC's own "Last Merit" report for Rounds 1-2 (OPEN column, state merit number)
     equals the highest merit number among OPEN holders in our rows.
Run: python3 gj_cut.py [dry]
"""
import datetime as dt
import gzip
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db  # noqa: E402
from rules import put  # noqa: E402
from gj import LISTS, LISTS24  # noqa: E402

STATE = "Gujarat"
DATA = Path(__file__).parent / "data" / "gj"
MIRROR = DATA / "mirror"
QUOTA = {"GQ": "Government (state) quota", "MQ": "Management quota", "NQ": "NRI quota", "LQ": "Municipal local quota"}
CATS = {"OP": "Open", "SE": "SEBC", "SC": "SC", "ST": "ST", "EW": "EWS", "MQ": "Management (no category)", "NRI": "NRI (no category)"}
TYPE = {"Govt.": "government", "GMERS": "government (GMERS society)", "Municipal": "municipal", "SFI": "private (self-financed)"}
SOURCE = {"name": "ACPUGMEC Gujarat: seat matrix and merit-wise allotment lists 2026-27 (official files, exampath.in mirror)",
          "url": "https://exampath.in/downloads/neet-ug/gujarat"}


# 2024 colleges not in the 2026 seat matrix: name as printed in ACPUGMEC's 2024 institute-wise list (heading line)
EXTRA = {"SILMED": {"course": "MBBS", "name": "National Modern Medical Medical Education and research Institute (Government Medical college)",
                    "type": "government", "note": "2024 lists only (code SILMED); not in ACPUGMEC's 2026 seat matrix"}}


def matrix():
    """{code: {...}} from ACPUGMEC's Round 1 seat matrices (MBBS, BDS)."""
    out = {}
    for course, f in (("MBBS", "ep_seat-matrix-2026-r1-mbbs.pdf"), ("BDS", "ep_seat-matrix-2026-r1-bds.pdf")):
        kind = None
        with pdfplumber.open(MIRROR / f) as pl:
            rows = [[" ".join((c or "").split()) for c in r] for p in pl.pages for t in p.extract_tables() for r in t]
        for r in rows:
            if len(r) != 14:
                continue
            kind = next((v for k, v in TYPE.items() if r[0].startswith(k)), kind) if r[0] else kind
            if re.fullmatch(r"[A-Z]{2,10}", r[1]) and r[1] not in ("CODE", "TOTAL") and r[3].isdigit():
                n = [int(x) for x in r[3:]]
                out[r[1]] = {"course": course, "name": r[2], "type": kind, "intake": n[0], "MQ": n[2], "NQ": n[3], "GQ": n[4],
                             "SC": n[5], "ST": n[6], "SE": n[7], "EW": n[8], "OP": n[9]}
    return out


def names():
    """Cleaner names from ACPUGMEC's college lists (code -> name)."""
    out = {}
    for f in ("ep_colleges-mbbs-2026.pdf", "ep_colleges-bds-2026.pdf"):
        with pdfplumber.open(MIRROR / f) as pl:
            for p in pl.pages:
                for t in p.extract_tables():
                    for r in t:
                        cs = [" ".join((c or "").split()) for c in r]
                        code = next((c for c in cs if re.fullmatch(r"[A-Z]{2,10}", c)), None)
                        name = next((c for c in cs[1:] if len(c) > 12 and not re.fullmatch(r"[A-Z]{2,10}", c)), None)
                        if code and name and cs[0].isdigit():
                            out[code] = name
    return out


def last_merit(f):
    """{(code, quota): OPEN last merit} from ACPUGMEC's "Last Merit" report (the GQ/MQ/NQ OPEN column, x 120-182)."""
    out = {}
    with pdfplumber.open(MIRROR / f) as pl:
        for p in pl.pages:
            lines = defaultdict(list)
            for w in p.extract_words():
                lines[round(w["top"])].append((w["x0"], w["text"]))
            for ln in lines.values():
                m = next((re.fullmatch(r"([A-Z]{2,10})-(GQ|MQ|NQ)", t) for _, t in sorted(ln) if re.fullmatch(r"[A-Z]{2,10}-(GQ|MQ|NQ)", t)), None)
                nums = [t for x, t in ln if 120 <= x < 182 and re.fullmatch(r"\d+(\.\d+)?", t)]
                if m and nums:
                    out[(m.group(1), m.group(2))] = float(nums[0])
    return out


def seat_code(code, q, seats):
    """Municipal colleges print NHL / SMC in the lists; the matrix splits them into NHLG (govt) and NHLL (local) rows."""
    return code if code in seats else code + ("L" if q == "LQ" else "G")


def main():
    dry = "dry" in sys.argv[1:]
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    build = "gj-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    seats, nm = {**matrix(), **EXTRA}, names()
    checks, problems, third = Counter(), Counter(), Counter()
    cut, kinds, prev_merit, last_year, inst_r1 = {}, {}, {}, None, None
    for _id, year, rnd, name in sorted(LISTS24, key=lambda x: x[2] != "R1-INST") + LISTS:  # R1-INST read first
        if year != last_year:
            prev_merit, last_year = {}, year
        s = summary.get(_id)
        if not s or not s["reads_agree"] or s["checks"]:
            problems[f"{_id}: reads not agreed / checks {s and s['checks']}"] += 1
            continue
        rows = [json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")]
        if rnd == "R1-INST":  # 2024 Round 1's institute-wise file: the same allotments as its merit-wise file?
            inst_r1 = Counter((r["aiq"], r["college"], r["adm_cat"], r["round"]) for r in rows)
            continue
        if (year, rnd) == (2024, "R1"):
            mw = Counter((r["aiq"], r["college"], r["adm_cat"], r["round"]) for r in rows)
            checks["2024 R1 merit-wise = institute-wise rows"] = sum((mw & (inst_r1 or Counter())).values())
            if mw != inst_r1:
                problems[f"2024 R1: merit-wise and institute-wise files differ ({sum((mw - (inst_r1 or Counter())).values())} / "
                         f"{sum(((inst_r1 or Counter()) - mw).values())} rows)"] += 1
        held = any(int(r["round"]) < int(rnd[1:]) for r in rows)
        kinds[(year, rnd)] = "held after the round" if held else "this round's allotments only"
        g = defaultdict(list)
        for r in rows:
            checks["rows"] += 1
            code, _, q = r["college"].partition("-")
            if seat_code(code, q, seats) not in seats or q not in QUOTA or not r["aiq"].isdigit():
                problems[f"{_id}: unread college/quota/rank {r['college']} {r['aiq']}"] += 1
                continue
            g[(code, q, r["adm_cat"])].append((int(r["aiq"]), r["page"], r["sr"], float(r["merit"] or 0), int(r["score"])))
        # 2. score order: higher AIR never has a higher NEET score
        allr = sorted(x for v in g.values() for x in v)
        bad = [(a, b) for a, b in zip(allr, allr[1:]) if b[4] > a[4]]
        checks[f"{year} {rnd} score order breaks"] = len(bad)
        if bad:
            problems[f"{_id}: {len(bad)} rows where a higher AIR has a higher score, e.g. {bad[:2]}"] += 1
        # 1. seat matrix (Round 1)
        if (year, rnd) == (2026, "R1"):  # the seat matrix read is 2026's
            per = Counter()
            for (code, q, c), v in g.items():
                per[(seat_code(code, q, seats), q if q in ("MQ", "NQ") else c[:2])] += len(v)
            for (code, k), n in per.items():
                cap = seats[code].get(k)
                if cap is None or n > cap:
                    problems[f"seat matrix {code} {k}: {n} held, matrix {cap}"] += 1
                else:
                    checks["seat-matrix groups within"] += 1
        # 3. third look: ACPUGMEC Last Merit report, OPEN column
        rep = MIRROR / f"ep_last-rank-{year}-r{rnd[1:]}.pdf"
        if rep.exists():
            for (code, q), want in last_merit(rep).items():
                if want == 99999:  # ACPUGMEC prints 99999 where seats stayed open to every remaining candidate
                    third["report 99999 (no cut)"] += 1
                    continue
                cat = {"GQ": "OP", "MQ": "MQ", "NQ": "NRI"}[q]
                have = max((x[3] for x in g.get((code, q, cat), [])), default=None)
                third["compared"] += 1
                # the report prints whole numbers; tied merit numbers in the list end in .5 (2326.5 prints as 2327)
                if have is not None and want in (have, math.ceil(have)):
                    third["equal"] += 1
                elif prev_merit.get((code, q, cat)) is not None and want in (prev_merit[(code, q, cat)], math.ceil(prev_merit[(code, q, cat)])):
                    # The report keeps the earlier round's last merit when that candidate later moved up or left
                    # (checked: SMC-GQ 3260 moved to NAMOMED-GQ in Round 2; AMCD-GQ 7651 is in no Round 2 list).
                    third["equal to the earlier round's last merit (that candidate moved or left)"] += 1
                else:
                    third[f"{year} {rnd} differ"] += 1
                    problems[f"third look {year} {rnd} {code}-{q} OPEN: report {want}, list {have}"] += 1
        for (code, q, c), v in g.items():
            lo, hi = min(v), max(v)
            cut[(year, rnd, code, q, c)] = {"open": lo[0], "close": hi[0], "n": len(v), "score": hi[4],
                                            "src": {"doc": _id, "page": hi[1], "sno": hi[2]}}
        prev_merit = {k: max(x[3] for x in v) for k, v in g.items()}
    print(build, dict(checks), dict(third), kinds, len(cut), "groups")
    for k, v in list(problems.items())[:30]:
        print("  ", v, k)
    if dry:
        return
    rows = [{"_id": f"{build}:{y}:{rnd}:GJ:{c}:{seats[seat_code(c, q, seats)]['course']}:{q}:{k}", "build": build, "authority": STATE, "year": y,
             "round": rnd, "round_name": f"Round {rnd[1:]}", "version": f"as published by ACPUGMEC ({kinds[(y, rnd)]})" + (", frenzet.com copy of the official file" if y == 2024 else ""),
             "stray": False,
             "college": f"GJ:{c}", "course": seats[seat_code(c, q, seats)]["course"], "quota": q, "cat": k, "open": v["open"], "close": v["close"],
             "score": v["score"], "held": v["n"], "new": None, "rank_kind": "AIR", "source": "official", "src": v["src"]}
            for (y, rnd, c, q, k), v in cut.items()]
    d.wc_college_cutoffs.insert_many(rows, ordered=False)
    for c in sorted({r["college"][3:] for r in rows}):
        s = seats[seat_code(c, "GQ", seats)]
        put(d.wc_colleges, f"GJ:{c}", {"name": nm.get(c, s["name"]), "state": STATE, "type": s["type"], "authority": STATE,
                                       "build": build, "courses": [s["course"]],
                                       "years": sorted({r["year"] for r in rows if r["college"] == f"GJ:{c}"})}, now)
    for k in sorted({r["cat"] for r in rows}):
        put(d.wc_college_categories, f"{STATE}:{k}", {"authority": STATE, "code": k,
             "plain": CATS.get(k[:2] if k not in CATS else k, k) + (", persons with disability" if k.endswith("PH") else ""),
             "source": SOURCE}, now)
    have = {(r["year"], r["round"]) for r in rows}
    if any(y == 2024 for y, _ in have):
        put(d.wc_college_notes, f"STATE:{STATE}:2024", {"state": STATE, "year": 2024, "kind": "year-source",
             "title": "Gujarat 2024: ACPUGMEC's own files, from another host",
             "text": "ACPUGMEC's 2024 files sit only on medadmgujarat.ncode.in, which does not answer from outside India's networks, "
                     "and the Internet Archive has no copy. Its Round 1 and Round 2 merit-wise and Round 3 institute-wise allotment "
                     "lists (Crystal Reports originals) were found unchanged in frenzet.com's uploads: Witcircle reads those, both "
                     "readers agreeing on every row, Round 3 checked against each college's own count table and Round 1 against "
                     "its institute-wise file. Rounds 4-6 (stray vacancy rounds) were not found.",
             "source": {"name": "ACPUGMEC archive 2024 (file names); frenzet.com copies",
                        "url": "https://medadmgujarat.org/ug/Archive_MD_2024.aspx"}}, now)
    for y in (2025,) if any(y == 2024 for y, _ in have) else (2024, 2025):
        put(d.wc_college_notes, f"STATE:{STATE}:{y}", {"state": STATE, "year": y, "kind": "year-missing",
             "title": f"Gujarat {y}: official lists not reachable",
             "text": f"ACPUGMEC's {y} merit-wise allotment and last-merit files sit only on medadmgujarat.ncode.in, which does not answer "
                     "from outside India's networks; the Internet Archive has no copy and no other full copy was found "
                     "(only partial aggregator tables, not used).",
             "source": {"name": f"ACPUGMEC archive {y}", "url": f"https://medadmgujarat.org/ug/Archive_MD_{y}.aspx"}}, now)
    gaps = [f"2026 {r}" for r in ("R5", "R6") if (2026, r) not in have]
    gaps += [f"2024 {r}" for r in ("R4", "R5", "R6") if (2024, r) not in have and any(y == 2024 for y, _ in have)]
    for g in [f"2026 {r}" for r in ("R5", "R6")] + [f"2024 {r}" for r in ("R4", "R5", "R6")]:
        nid = f"STATE:{STATE}:{g.replace(' ', ':')}"  # noted missing by an earlier build, found since: the note says so now
        if g not in gaps and d.wc_college_notes.find_one({"_id": nid, "kind": "round-missing"}):
            src = next(v["src"]["doc"] for (y, rnd, *_), v in cut.items() if (y, rnd) == (int(g[:4]), g[5:]))
            put(d.wc_college_notes, nid, {"state": STATE, "year": int(g[:4]), "round": g[5:], "kind": "round-source",
                 "title": f"Gujarat {g}: list found", "text": f"ACPUGMEC's {g} merit-wise allotment list was found later as an "
                 f"unchanged copy of the official file ({src}); both readers agree on every row.",
                 "source": {"name": src, "url": summary[src]["url"]}}, now)
    for g in gaps:
        put(d.wc_college_notes, f"STATE:{STATE}:{g.replace(' ', ':')}", {"state": STATE, "year": int(g[:4]), "round": g[5:], "kind": "round-missing",
             "title": f"Gujarat {g}: not read", "text": f"ACPUGMEC's {g} file sits only on its host medadmgujarat.ncode.in, which does not "
                     "answer from outside India's networks, and no copy of it was found elsewhere.",
             "source": {"name": "ACPUGMEC", "url": "https://medadmgujarat.org/ug/"}}, now)
    ok = not problems and len(rows) > 0
    d.wc_college_builds.insert_one({"_id": build, "authority": STATE, "at": now, "ok": bool(ok), "years": sorted({r["year"] for r in rows}),
                                    "gaps": gaps, "checks": {**dict(checks), **{f"third {k}": v for k, v in third.items()}},
                                    "problems": dict(problems), "colleges": len({r["college"] for r in rows}), "sources": "official (mirror copy)"})
    print(build, "ok" if ok else "NOT ok", len(rows), "rows")


if __name__ == "__main__":
    main()
