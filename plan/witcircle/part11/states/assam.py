"""Phase 1.2 pocket 11a: Assam (DME Assam) 2026 MBBS/BDS selection lists, Rounds 1-3 + Stray, and 2025's Stray Round list
(the only 2025 MBBS/BDS list the Internet Archive kept), read and built.

DME Assam's site does not answer from this server; the official files are taken from the exampath.in mirror, which keeps
them unchanged ("GOVERNMENT OF ASSAM, DIRECTORATE OF MEDICAL EDUCATION ... Provisional selection List of Candidates
(Round-1)"). Source marked "official" with the mirror named.
Each list prints every registered candidate in state-rank order with the seat held after that round, or none:
Sr.No | Reg. L Sr.No | NEET roll / rank / score (one cell) | DME app. no. | revised state rank | name | category | sub category |
special category | selection: college code, quota, college name (one cell; empty or "NA" = no seat).
Read A: PyMuPDF find_tables; read B: pdfplumber; every compared cell must agree. Roll / app. numbers and names never stored.
Checks (all must pass for ok): both reads agree; serials 1..n; NEET rank never falls as the state rank rises; no NEET
rank twice.
Run: python3 assam.py read [doc=<id>] | python3 assam.py build [dry]
"""
import datetime as dt
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber
import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402
from readhelp import mu_find, plumb  # noqa: E402
from rules import put  # noqa: E402

STATE = "Assam"
OUT = Path(__file__).parent / "data" / "as"
MIRROR = OUT / "mirror"
BASE = "https://exampath.in/assets/downloads/neet-ug/2026/state/assam/"
LISTS = [("as_2026_R1", "R1", "allotment-2026-r1.pdf", "Provisional selection list of candidates, Round 1"),
         ("as_2026_R2", "R2", "allotment-2026-r2.pdf", "Selection list of candidates, Round 2"),
         ("as_2026_R3", "R3", "allotment-2026-r3.pdf", "Selection list of candidates, Round 3"),
         ("as_2026_STRAY", "STRAY", "allotment-2026-stray.pdf", "Selection list of candidates, Stray Vacancy Round"),
         # 2025: DME Assam's own file, kept by the Internet Archive (data/as/wb; the other 2025 rounds' lists were not archived)
         ("as_2025_STRAY", "STRAY", "wb20251210021220_admission_notice_after_stray_round_ug_online_counselling_session_2025_1.pdf",
          "Admission notice with the provisional selection list of candidates after the Stray Round"),
         ("as_2025_R5", "R5", "wb20260203023256_admission_notice_after_5th_round_online_counselling_session_2025_0.pdf",
          "Admission notice with the provisional selection list of candidates after Round 5 (BDS vacant seats)"),
         ("as_2025_R1", "R1", "wb20251225132432_admission_notice_neet_ug_2025_1st_online_counsessling.pdf.pdf",
          "Provisional selection list of candidates, Round 1 (admission notice)"),
         # 2024: DME Assam's own files, kept by the Internet Archive (found 15 Dec 2026 by listing its captures of the folder;
         # Round 2's selection list was not kept: only its counselling notices)
         ("as_2024_R1", "R1", "wb20241108195504_admission_notice-1st_counseling_neet-ug2024.pdf",
          "Admission notice with the provisional selection list of candidates, 1st round of counselling, NEET-UG 2024"),
         ("as_2024_R3", "R3", "wb20250412131219_admission_notice-3rd_round_of_counselingneet_ug_24.pdf",
          "Admission notice with the selection list after the 3rd round of online counselling (21-10-2024)"),
         ("as_2024_STRAY", "STRAY", "wb20241226134742_stray_round_admission_notice_2.pdf",
          "Admission notice with the selection list after the Stray Round online counselling (29-10-2024)"),
         ("as_2024_STRAY2", "STRAY2", "wb20241226134726_extra_stray_round_admission_notice-neet-ug24.pdf",
          "Admission notice with the selection list after the extra Stray Round, NEET-UG 2024")]
WB = "https://web.archive.org/web/{ts}/"
OFFICIAL = "https://dme.assam.gov.in/sites/default/files/swf_utility_folder/departments/dme_lipl_in_oid_8/latest/"
ROUND_NAME = {"R1": "Round 1", "R2": "Round 2", "R3": "Round 3", "STRAY": "Stray Vacancy Round", "R5": "Round 5 (BDS)",
              "STRAY2": "Extra Stray Round"}
SEL = re.compile(r"(\d{3})\s+(\S+)\s+(.+)")


def read(tables_of, n_pages):
    """10 columns (Rounds 1-3, Stray) or 11 (2025 Round 5: PWD and char area apart, a remark after the college name)."""
    rows, odd = [], []
    for pno in range(n_pages):
        for t in tables_of(pno):
            carry = ""
            for raw in t:
                cs = [" ".join((c or "").split()) for c in raw]
                w = len(cs)
                head = re.match(r"Code Quota College Name( Remark)?\s*(.*)", cs[-1]) if w in (10, 11) else None
                if head:
                    # each page's first selection sits in the column's heading cell (below "Code Quota College Name")
                    carry = head.group(2).strip()
                if w not in (10, 11) or not cs[0].isdigit():
                    continue
                if w == 11:  # sr, reg, neet, app, srank, name, cat, sub, PWD, char area, selection + remark
                    cs = cs[:8] + [" ".join(x for x in cs[8:10] if x), cs[10]]
                if carry and cs[9] == "":
                    cs[9] = carry
                carry = ""
                remark = ""
                if w == 11 and cs[9] not in ("", "NA"):
                    m = re.fullmatch(r"(.+?)\s+(Newly Allot+ed|Retained|Upgraded)", cs[9])
                    if m:
                        cs[9], remark = m.group(1), m.group(2)
                    elif not SEL.fullmatch(cs[9]):  # 2024's 11-column lists print no remark
                        odd.append(f"page {pno + 1}: {cs[0]} remark not known {cs[9]!r}")
                        continue
                neet = cs[2].split()
                sel = SEL.fullmatch(cs[9]) if cs[9] not in ("", "NA") else None
                if sel:  # "EWS --> UR (112) UR -->EWS <college>": a reserved-category candidate on merit holds this seat as UR,
                    # and a UR seat of college 112 goes to that category (DME Assam's admission rules): the seat counts as UR
                    sel = {"code": sel.group(1), "quota": sel.group(2), "college": sel.group(3), "on_merit_from": ""}
                    m2 = re.match(r"-->\s*(\S+)\s+(.*)", sel["college"])
                    if m2:
                        sel.update(on_merit_from=sel["quota"], quota=m2.group(1), college=m2.group(2))
                    sel["college"] = re.sub(r"\s*\(\d{3}\)\s*\S+\s*-->\s*\S+", "", sel["college"]).strip()
                withheld = (not neet and cs[5] == "Withheld") or cs[2] == "Withheld"  # where the Board prints "Withheld" moves
                if withheld and not cs[4]:  # DME withheld this candidate's details: the seat counts, no rank
                    rows.append({"sr": int(cs[0]), "air": None, "score": None, "srank": None, "srank_printed": "", "cat": cs[6],
                                 "sub": cs[7], "special": cs[8], "code": sel["code"] if sel else "", "quota": sel["quota"] if sel else "",
                                 "college": sel["college"] if sel else "", "page": pno + 1, "withheld": True})
                    continue
                srank = re.fullmatch(r"(\d+)(-A)?", cs[4])  # "797-A": the Board's added rank after a revision, kept as printed
                if len(neet) != 3 or not neet[1].isdigit() or not srank or (cs[9] not in ("", "NA") and not sel):
                    odd.append(f"page {pno + 1}: {cs[0]} neet {cs[2]!r} srank {cs[4]!r} sel {cs[9]!r}")
                    continue
                rows.append({"sr": int(cs[0]), "air": int(neet[1]), "score": neet[2], "srank": int(srank.group(1)), "srank_printed": cs[4],
                             "cat": cs[6], "sub": cs[7],
                             "special": cs[8], "code": sel["code"] if sel else "", "quota": sel["quota"] if sel else "",
                             "college": sel["college"] if sel else "", "page": pno + 1, **({"remark": remark} if remark else {}),
                             **({"on_merit_from": sel["on_merit_from"]} if sel and sel["on_merit_from"] else {})})
    return rows, odd


def checks(rows):
    out = []
    if [r["sr"] for r in rows] != list(range(1, len(rows) + 1)):
        out.append("serials not 1..n")
    ranked = [r for r in rows if r["air"] is not None]  # a withheld candidate has no rank: counted, not compared
    if any(b["srank"] > a["srank"] and b["air"] < a["air"] for a, b in zip(ranked, ranked[1:])):
        out.append("a NEET rank falls as the state rank rises")
    if len({r["air"] for r in ranked}) != len(ranked):
        out.append("a NEET rank listed twice")
    return out


def a_tables(page):
    """PyMuPDF's table, its columns cut at the table's own column edges full height: a page's last row is drawn with vertical
    rulings that stop short (2024's lists), which the plain finder merges into one cell."""
    ts = mu_find(page)
    xs = sorted({round(x, 1) for t in ts for c in t.cells if c for x in (c[0], c[2])})
    if len(xs) < 2:
        return [t.extract() for t in ts]
    return [t.extract() for t in page.find_tables(vertical_strategy="explicit", vertical_lines=xs,
                                                  horizontal_strategy="lines").tables]


def do_read(only):
    d = db()
    sf = OUT / "summary.json"
    for _id, rnd, name, title in LISTS:
        if only and _id not in only:
            continue
        year = int(_id.split("_")[1])
        if year == 2026:
            f = MIRROR / f"ep_{name}"
            ref = {"name": f"DME Assam: {title}, 2026 (official file from the exampath.in mirror)", "url": BASE + name,
                   "via": "exampath.in mirror (dme.assam.gov.in does not answer from this server)"}
        else:
            f = OUT / "wb" / name
            ts, orig = name[2:16], name[17:]
            ref = {"name": f"DME Assam: {title}, session {year} (official file, Internet Archive copy)", "url": OFFICIAL + orig,
                   "via": WB.format(ts=ts) + OFFICIAL + orig}
        data = f.read_bytes()
        keep(d, _id, ref, "result", year, STATE, data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(lambda i: a_tables(doc[i]), len(doc))
        with pdfplumber.open(f) as pl:
            # pdfplumber's own vertical rulings stop short of a tall last row: the page's vertical edges are drawn full height
            def b_tables(p):
                xs = sorted({round(e["x0"]) for e in p.edges if e["orientation"] == "v"})
                if len(xs) < 2:  # a page without a ruled table (a notice)
                    return p.extract_tables()
                return p.extract_tables({"vertical_strategy": "explicit", "horizontal_strategy": "lines",
                                         "intersection_tolerance": 8, "explicit_vertical_lines": xs})
            b, odd_b = read(lambda i: plumb(pl, i, b_tables), len(pl.pages))
        # compared: every field the build uses (a wrapped sub-category cell spills into its neighbour in pdfplumber's cut)
        used = lambda rows: [{k: r.get(k) for k in ("sr", "air", "score", "srank", "code", "quota", "on_merit_from", "page")} for r in rows]
        same = used(a) == used(b) and len(a) > 0 and not odd_a and not odd_b
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as g:
            for row in a:
                g.write(json.dumps(row) + "\n")
        s = {"doc": _id, "round": rnd, "pages": len(doc), "rows": len(a), "rows_b": len(b), "reads_agree": same, "checks": checks(a),
             "odd_a": odd_a[:8], "odd_b": odd_b[:8], "diff": [(x, y) for x, y in zip(a, b) if x != y][:4]}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})", s["checks"], flush=True)


def build(dry):
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    bid = "as-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    summary = {s["doc"]: s for s in json.loads((OUT / "summary.json").read_text())}
    checks, problems = Counter(), Counter()
    cut, names, nr, years_of = {}, {}, Counter(), defaultdict(set)
    for _id, rnd, name, title in LISTS:
        s = summary.get(_id)
        if not s or not s["reads_agree"] or s["checks"]:
            problems[f"{_id}: reads not agreed / checks {s and s['checks']}"] += 1
            continue
        g = defaultdict(list)
        year = int(_id.split("_")[1])
        for r in (json.loads(x) for x in gzip.open(OUT / f"{_id}.jsonl.gz", "rt")):
            checks[f"{year} {rnd} rows"] += 1
            if r["code"]:
                names.setdefault(r["code"], r["college"])
                years_of[r["code"]].add(year)
                if r.get("on_merit_from"):
                    checks[f"{year} {rnd} seats counted UR on merit (printed '<category> --> UR')"] += 1
                if r["air"] is None:  # withheld: the seat counts on its group, its rank cannot
                    checks[f"{year} {rnd} seats held, rank withheld"] += 1
                    nr[(year, rnd, r["code"], r["quota"])] += 1
                    continue
                g[(r["code"], r["quota"])].append((r["air"], r["page"], r["sr"]))
        checks[f"{year} {rnd} seats held"] = sum(len(v) for v in g.values())
        for (code, q), v in g.items():
            lo, hi = min(v), max(v)
            cut[(year, rnd, code, q)] = {"open": lo[0], "close": hi[0], "n": len(v), "src": {"doc": _id, "page": hi[1], "sno": hi[2]}}
    print(bid, dict(checks), len(cut), "groups", sorted(names.items()))
    for k, v in list(problems.items())[:20]:
        print("  ", v, k)
    if dry:
        return
    course = {c: "BDS" if re.search(r"dental", n, re.I) else "MBBS" for c, n in names.items()}
    rows = [{"_id": f"{bid}:{year}:{rnd}:AS:{code}:{course[code]}:{q}", "build": bid, "authority": STATE, "year": year, "round": rnd,
             "round_name": ROUND_NAME[rnd], "version": "as published by DME Assam (" + (
                 "seat held after the round" if rnd not in ("STRAY", "STRAY2") else "seats given in the stray round") +
                 "; a seat printed '<category> --> UR' is a reserved-category candidate's on merit and counts as UR, as DME "
                 "Assam's admission rules say)",
             "stray": rnd in ("STRAY", "STRAY2"),
             "college": f"AS:{code}", "course": course[code], "quota": q, "cat": q, "open": v["open"], "close": v["close"],
             "held": v["n"] + nr[(year, rnd, code, q)], "held_no_rank": nr[(year, rnd, code, q)],
             "new": None, "rank_kind": "AIR", "source": "official", "src": v["src"]} for (year, rnd, code, q), v in cut.items()]
    d.wc_college_cutoffs.insert_many(rows, ordered=False)
    src = {"name": "DME Assam 2026 MBBS/BDS selection lists (official files, exampath.in mirror)", "url": "https://exampath.in/downloads/neet-ug/assam"}
    for code, n in names.items():
        put(d.wc_colleges, f"AS:{code}", {"name": n, "state": STATE, "authority": STATE, "build": bid, "years": sorted(years_of[code]),
                                          "type": "government", "courses": [course[code]]}, now)
    for q in sorted({r["quota"] for r in rows}):
        put(d.wc_college_categories, f"{STATE}:{q}", {"authority": STATE, "code": q, "plain": None, "source": src,
             "review": "DME Assam's seat quota code as printed in the selection column: prospectus to confirm"}, now)
    put(d.wc_college_notes, f"STATE:{STATE}:2024", {"state": STATE, "year": 2024, "kind": "year-source", "title": "Assam 2024: lists read",
         "text": "DME Assam's 2024 Round 1, 3rd round, Stray and extra Stray selection lists (its own files, Internet Archive "
                 "copies found by listing the Archive's captures of its upload folder) are read: both readers agree on every "
                 "row. Round 2's list was not kept (only its counselling notices).",
         "source": {"name": "DME Assam (Internet Archive)", "url": "https://web.archive.org/web/2024/https://dme.assam.gov.in/"}}, now)
    gaps = [g for g in ("2024 R2",) if not any(k[:2] == (2024, "R2") for k in cut)]
    for g_ in gaps:
        put(d.wc_college_notes, f"STATE:{STATE}:2024:R2", {"state": STATE, "year": 2024, "round": "R2", "kind": "round-missing",
             "title": "Assam 2024 R2: list not found", "text": "DME Assam's 2024 Round 2 selection list was not kept by the Internet "
             "Archive (its 2nd counselling notices of October 2024 were), and the site does not answer from this server.",
             "source": {"name": "DME Assam (Internet Archive)", "url": "https://web.archive.org/web/2024/https://dme.assam.gov.in/"}}, now)
    gaps += [g for g in ("2025 R1", "2025 R2", "2025 R3", "2025 R4", "2025 R5") if not any(k[:2] == (2025, g[5:]) for k in cut)]
    for g_ in ("2025 R1", "2025 R5"):  # found since first noted missing: the old note text stays in its history
        if g_ not in gaps:
            what = "Round 5 list (BDS vacant seats" if g_ == "2025 R5" else "Round 1 provisional selection list (162 pages"
            put(d.wc_college_notes, f"STATE:{STATE}:2025:{g_[5:]}", {"state": STATE, "year": 2025, "round": g_[5:], "kind": "round-source",
                 "title": f"Assam {g_}: list read", "text": f"DME Assam's 2025 {what}; Internet Archive copy of "
                 "the official file) is read: both readers agree on every row; seats held after the round.",
                 "source": {"name": "DME Assam (Internet Archive)", "url": "https://web.archive.org/web/2026/https://dme.assam.gov.in/"}}, now)
    for g_ in [g for g in gaps if g.startswith("2025")]:
        why = ("DME Assam's 2025 Round 5 list (BDS only, Internet Archive copy in data/as/wb) prints more columns (PWD, char area, "
               "remark) than the reader knows: kept, not yet read." if g_ == "2025 R5" else
               f"DME Assam's 2025 round {g_[-1]} selection list was not kept by the Internet Archive (its counselling notices were), "
               "and the site does not answer from this server.")
        put(d.wc_college_notes, f"STATE:{STATE}:2025:{g_[5:]}", {"state": STATE, "year": 2025, "round": g_[5:], "kind": "round-missing",
             "title": f"Assam {g_}: list not found" if g_ != "2025 R5" else "Assam 2025 R5: list kept, not read", "text": why,
             "source": {"name": "DME Assam (Internet Archive)", "url": "https://web.archive.org/web/2026/https://dme.assam.gov.in/"}}, now)
    ok = not problems and len(rows) > 0
    d.wc_college_builds.insert_one({"_id": bid, "authority": STATE, "at": now, "ok": bool(ok), "years": sorted({k[0] for k in cut}), "gaps": gaps,
                                    "checks": dict(checks), "problems": dict(problems), "colleges": len(names),
                                    "sources": "official (2026: mirror copy; 2025: Internet Archive copy)"})
    print(bid, "ok" if ok else "NOT ok", len(rows), "rows")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "build":
        build("dry" in a)
    else:
        do_read({x[4:] for x in a if x.startswith("doc=")})
