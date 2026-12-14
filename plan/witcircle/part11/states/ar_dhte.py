"""Arunachal Pradesh: DHTE Itanagar's own PCB-group state-quota lists, 2024-2026 (apdhte.nic.in, JEE_dhe_24/25/26.htm),
kept in data/ar/dhte/<yy>. Entries: tabstate.CFG["ar"]["official"] (reader "ar_dhte").

Text lists: read A PyMuPDF find_tables, read B pdfplumber (columns by position, CFG "layout"); they must agree. A section
heading above a table ("Category -I" / "Category - II") gives the category where the list has no column for it.
Scans: Claude reads only the pages tesseract shows to hold an MBBS / BDS seat, twice (a third time where the two differ).
Every row is tied to the year's state merit list (Cat-I = APST, Cat-II = Non-APST; text PDFs, both readers agree):
by AIR (its merit no. and marks must be the printed ones), or by merit no. where the list prints no AIR (2025 Round 2: its
marks must agree). The merit list gives the category and PWD status. A merit no. with a decimal or "(A)" ("16.1", "182(A)")
is a candidate added after the merit list: category from the section, PWD unknown (not PWD).
Short or town names ("RIMS", "Raigarh", "Lucknow"): tabstate.ar_college; each must be a college the same year's lists
print in full for that course.
Writes data/ar/<id>.jsonl.gz and its entry in data/ar/summary.json (tabstate's form); then: tabstate.py ar build.
Names and roll numbers are never stored.
Run: python3 ar_dhte.py [doc=<id> ...]"""
import gzip
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402
import tabstate as T  # noqa: E402

OUT = Path(__file__).parent / "data" / "ar"
C = T.CFG["ar"]
MERIT = {2024: {"APST": "24/Cat-I.pdf", "NON-APST": "24/Cat-II.pdf"}, 2025: {"APST": "25/Cat-I.pdf", "NON-APST": "25/Cat-II.pdf"},
         2026: {"APST": "26/Merit_APST.pdf", "NON-APST": "26/Merit_Non-APST.pdf"}}
MERIT_LAYOUT = {2024: ["sno", None, None, "ccat", "sub", "score", "rank"], 2025: ["sno", None, None, "ccat", "sub", "score", "rank"],
                2026: ["sno", None, None, "ccat", "score", "rank"]}
SNO = re.compile(r"^\d+(\.\d+)?(\s*\(A\))?$")
HEAD = re.compile(r"^\s*Category\s*[–-]\s*(I{1,2})\s*$", re.I)
NOT_A_LIST = re.compile(r"certi|scrutiny|reporting|migration|marksheet|security deposit", re.I)  # documents to bring, where to report
PWD = re.compile(r"^(pwd\*?|yes|y)$", re.I)
CONSOLIDATED = {2026: "26/Merit_Consolidated.pdf"}  # 2026's later lists number candidates on the one merit list of both categories
# candidates registered after the merit list, for the 2024 spot round ("124(A)": merit no., marks, AIR)
ADDITIONAL = {2024: {"APST": "24/C-I_Additional.pdf", "NON-APST": "24/C-II_Additional.pdf"}}
# seats added after Round 2, named only in a scanned circular: (file, [(course, words tesseract must show on it)])
ADDED_SEATS = {2025: ("25/Additional Seats-1.pdf", [("MBBS", "Lakhiram"), ("MBBS", "J. N. M Medical College, Raipur"),
                                                    ("BDS", "K.G. Dental College, Lucknow"), ("BDS", "R. Ahmed Dental College"),
                                                    ("BDS", "Government Dental College, Raipur")])}


def cell(c):  # the "ti" ligature: PyMuPDF "Ɵ", pdfplumber "(cid:415)"; pdfplumber's "B . Sc." spacing
    return re.sub(r"\s+\.", ".", " ".join((c or "").replace("Ɵ", "ti").replace("(cid:415)", "ti").replace("Ō", "ft").split()))


def sno_of(s):
    return int(s) if s.isdigit() else s


def tables_a(doc):
    for i, p in enumerate(doc):
        heads = [(ln["bbox"][1], HEAD.match("".join(s["text"] for s in ln["spans"])))
                 for b in p.get_text("dict")["blocks"] for ln in b.get("lines", [])]
        yield i + 1, [(t.bbox[1], t.extract()) for t in p.find_tables().tables], [(y, m.group(1)) for y, m in heads if m]


def tables_b(pl):
    for i, p in enumerate(pl.pages):
        try:
            heads = [(ln["top"], HEAD.match(ln["text"])) for ln in p.extract_text_lines()]
            yield i + 1, [(t.bbox[1], t.extract()) for t in p.find_tables()], [(y, m.group(1)) for y, m in heads if m]
        finally:
            p.close()


def read(pages, layout):
    """Rows of every table of the list's own columns; the category heading above a table (carried to the next page).
    A row printed twice in a row (2025 Round 1, state rank 513) is kept once."""
    rows, odd, cat = [], [], None
    for pno, tables, heads in pages:
        for top, t in tables:
            for y, h in heads:
                if y < top:
                    cat = {"I": "APST", "II": "NON-APST"}[h.upper()]
            if NOT_A_LIST.search(" ".join(cell(c) for r in t[:2] for c in r)):
                continue
            for raw in t:
                cs = [cell(c) for c in raw]
                if not cs or not SNO.match(cs[0]):
                    continue
                if len(cs) != len(layout):
                    odd.append(f"page {pno}: numbered row of {len(cs)} cells, list has {len(layout)}")
                    continue
                r = {f: "" for f in T.FIELDS}
                for f, c in zip(layout, cs):
                    if f:
                        r[f] = c
                r["sno"], r["page"], r["_cat"] = sno_of(cs[0]), pno, cat
                if rows and r == rows[-1]:
                    odd.append(f"page {pno}: serial {r['sno']} printed twice (kept once)")
                    continue
                rows.append(r)
        heads.clear()
    return rows, [o for o in odd if "printed twice" not in o], [o for o in odd if "printed twice" in o]


def both(path, layout):
    doc = pymupdf.open(path)
    a, odd_a, twice = read(tables_a(doc), layout)
    with pdfplumber.open(path) as pl:
        b, odd_b, _ = read(tables_b(pl), layout)
    return a, b, odd_a, odd_b, len(doc), twice


def merit(year):
    """{category: ({AIR: row}, {merit no.: row})}, {AIR: number on the consolidated list}, problems."""
    out, bad = {}, []
    for cat, f in MERIT[year].items():
        a, b, oa, ob, _, _ = both(OUT / "dhte" / f, MERIT_LAYOUT[year])
        if a != b or oa or ob or not a:
            bad.append(f"merit list {f}: reads differ / odd {oa[:2]} {ob[:2]}")
        if [r["sno"] for r in a] != list(range(1, len(a) + 1)):
            bad.append(f"merit list {f}: serials not 1..n")
        if any(int(x["rank"]) >= int(y["rank"]) for x, y in zip(a, a[1:])):
            bad.append(f"merit list {f}: AIR not rising")
        out[cat] = ({int(r["rank"]): r for r in a}, {r["sno"]: r for r in a})
    for cat, f in ADDITIONAL.get(year, {}).items():
        a, b, oa, ob, _, _ = both(OUT / "dhte" / f, ["sno", None, None, "score", "rank"])
        if a != b or oa or ob or not a or any("(A)" not in str(r["sno"]) for r in a):
            bad.append(f"additional list {f}: reads differ / odd {oa[:2]} {ob[:2]} / a number without (A)")
        if any(int(r["rank"]) in out[cat][0] for r in a):
            bad.append(f"additional list {f}: a candidate already on the merit list")
        out[cat][0].update({int(r["rank"]): r for r in a})
        out[cat][1].update({r["sno"]: r for r in a})
    cons = {}
    if year in CONSOLIDATED:
        a, b, oa, ob, _, _ = both(OUT / "dhte" / CONSOLIDATED[year], MERIT_LAYOUT[year])
        cons = {int(r["rank"]): r["sno"] for r in a}
        if a != b or oa or ob or set(cons) != set(out["APST"][0]) | set(out["NON-APST"][0]):
            bad.append(f"merit list {CONSOLIDATED[year]}: reads differ / not the two category lists together")
    return out, cons, bad


def tie(rows, e, m, cons, seat_pwd):
    """Each row to its candidate on the merit list: category, PWD, AIR (where not printed); what disagrees.
    PWD: the list's own column where printed (the seat: 2025 Round 1 prints none for two PWD candidates holding general
    seats in merit order); else the candidate's Round 1 seat; else the merit list."""
    bad, added, info = [], 0, []
    for r in rows:
        sec = r.pop("_cat", None)
        own = T.ar_category({"ccat": r["ccat"], "acat": "", "sub": ""}) if r["ccat"] else None
        c0 = e.get("cat") or sec or own
        cats = [c0] if c0 else ["APST", "NON-APST"]
        rank = int(r["rank"]) if str(r["rank"]).isdigit() else None
        hit = next(((c, m[c][0][rank]) for c in cats if rank in m[c][0]), None) if rank else \
            next(((c, m[c][1][r["sno"]]) for c in cats if r["sno"] in m[c][1]), None)
        where = f"p{r['page']} #{r['sno']}"
        if hit is None and rank and isinstance(r["sno"], int):  # the AIR printed is not the merit list's at that merit no.
            at = [(c, m[c][1][r["sno"]]) for c in cats if r["sno"] in m[c][1]]
            if len(at) == 1:
                r.update(rank=rank, acat=at[0][0], sub="",
                         hold=f"AIR {rank} printed; the merit list has AIR {at[0][1]['rank']} at merit no. {r['sno']}")
                info.append(f"{where}: held: {r['hold']}")
                continue
        if hit is None:
            if rank and not isinstance(r["sno"], int) and len(cats) == 1:  # "16.1": added after the merit list
                added += 1
                r.update(rank=rank, acat=cats[0], sub="")
            else:
                bad.append(f"{where}: AIR {rank} / merit no. not on the merit list")
            continue
        cat, mr = hit
        want = cons.get(int(mr["rank"]), mr["sno"]) if e.get("merit_no") == "consolidated" else mr["sno"]
        if rank and want != r["sno"]:
            bad.append(f"{where}: AIR {rank} is merit no. {want} on the merit list")
        if r["score"] and r["score"] != mr["score"]:
            bad.append(f"{where}: marks {r['score']} vs merit list {mr['score']}")
        if own and own != cat:
            bad.append(f"{where}: category {r['ccat']} vs merit list {cat}")
        if e.get("layout") and "sub" in e["layout"]:
            pwd = bool(PWD.match(r["sub"]))
            if pwd != bool(PWD.match(mr["sub"])):
                info.append(f"{where}: PWD on the list {r['sub']!r}, on the merit list {mr['sub']!r}")
        else:
            pwd = seat_pwd.get(int(mr["rank"]), bool(PWD.match(mr["sub"])))
        r.update(rank=int(mr["rank"]), acat=cat, sub="PWD" if pwd else "", score=r["score"] or mr["score"])
    return bad, added, info


def seats_only(r):
    """A Round 2 cell that names no seat ("Reported" = the Round 1 seat kept, "Option Not available")."""
    for k in ("course", "u_course"):
        if re.match(r"^(reported|option not|choice not|no option|no seat|already allotted)", r[k], re.I):
            r[k] = ""
    if re.match(r"^W/?L", r["inst"], re.I):  # "W/L-1": a waiting-list place, no seat
        r["status"] = (r["status"] + " waiting list").strip()


def scan(data, e, n_pages):
    """Pages tesseract shows to hold an MBBS / BDS seat (a list of one or two pages: every page), each read by Claude twice
    (a third time if they differ). A settled page's reading is kept (data/ar/scan_reads): asked again only if the file,
    the columns or the hint change."""
    import hashlib
    import subprocess
    from claude import read_page
    pages, rows, unsettled, calls = [], [], [], 0
    doc = pymupdf.open(stream=data)
    key = hashlib.sha256(data + json.dumps([e["cols"], e["hint"]]).encode()).hexdigest()[:16]
    for p in range(1, n_pages + 1):
        pix = doc[p - 1].get_pixmap(matrix=pymupdf.Matrix(300 / 72, 300 / 72), colorspace=pymupdf.csGRAY)
        pix.set_dpi(300, 300)
        txt = subprocess.run(["tesseract", "stdin", "stdout", "--psm", "6"], input=pix.tobytes("png"), capture_output=True).stdout.decode()
        if n_pages <= 2 or re.search(r"\bM\.?\s?B\.?\s?B\.?\s?S\b|\bB\.?\s?D\.?\s?S\b", txt):
            pages.append(p)
    for p in pages:
        kept = OUT / "scan_reads" / f"{e['id']}_p{p}_{key}.json"
        if kept.exists():
            rows += json.loads(kept.read_text())
            continue
        def once():
            out = []
            for x in read_page(data, p, e["cols"], hint=e["hint"] + " Candidates' names and roll numbers are not needed."):
                r = {f: "" for f in T.FIELDS}
                r.update({k: cell(str(x.get(k) or "")) for k in e["cols"]})
                r["sno"], r["page"] = sno_of(r["sno"].rstrip(".")), p
                r["rank"] = int(r["rank"]) if r["rank"].isdigit() else r["rank"]
                out.append(r)
            return out
        a, b = once(), once()
        calls += 2
        if a != b:
            t = once()
            calls += 1
            a = a if t == a else b if t == b else None
        if a is None:
            unsettled.append(p)
        else:
            kept.parent.mkdir(exist_ok=True)
            kept.write_text(json.dumps(a))
            rows += [dict(r) for r in a]
    return pages, rows, unsettled, calls


def main(only):
    d = db()
    sf = OUT / "summary.json"
    merits = {}
    for y in MERIT:
        merits[y] = merit(y)
        for cat, f in MERIT[y].items():
            keep(d, f"ar_{y}_MERIT_{cat}", {"name": f"DHTE Arunachal Pradesh: state merit list {y}, {cat} (official file)",
                                             "url": {2024: T._D24, 2025: T._D25, 2026: T._D26}[y] + T.quote(f.split("/")[1])},
                 "merit", y, C["state"], (OUT / "dhte" / f).read_bytes())
        print("merit", y, {c: len(v[0]) for c, v in merits[y][0].items()}, merits[y][2] or "ok", flush=True)
    full, seat_pwd = {}, {}  # (year, course) -> the colleges of the year's R1 / R2 lists; year -> {AIR: PWD seat in Round 1}
    for e in T.entries(C):
        if e["round"] not in ("R1", "R2"):
            continue
        if e["carry"]:
            rows = [json.loads(x) for x in gzip.open(OUT / f"{e['id']}.jsonl.gz", "rt")]
        else:
            rows, *_ = both(OUT / e["file"], e["layout"])
        for r in rows:
            if e["round"] == "R1" and "sub" in (e.get("layout") or []):
                seat_pwd.setdefault(e["year"], {})[int(r["rank"])] = bool(PWD.match(r["sub"]))
            for a, cs in (("inst", "course"), ("u_inst", "u_course")):
                got = T.ar_college(r[a], r[cs].upper()) if r[cs].upper() in ("MBBS", "BDS") else None
                if got:
                    full.setdefault((e["year"], r[cs].upper()), set()).add(got[0])
    import subprocess
    for y, (f, seats) in ADDED_SEATS.items():  # seats added later, named in a scanned circular: each name must be on it (tesseract)
        pix = pymupdf.open(OUT / "dhte" / f)[0].get_pixmap(matrix=pymupdf.Matrix(300 / 72, 300 / 72), colorspace=pymupdf.csGRAY)
        pix.set_dpi(300, 300)
        txt = re.sub(r"\s+", " ", subprocess.run(["tesseract", "stdin", "stdout", "--psm", "6"], input=pix.tobytes("png"),
                                                 capture_output=True).stdout.decode())
        for course, words in seats:
            seen = words.lower() in txt.lower()
            print("added seats", y, course, words, "seen" if seen else "NOT SEEN by tesseract", flush=True)
            if seen:
                full.setdefault((y, course), set()).add(T.ar_college(words, course)[0])
    for e in T.entries(C):
        if e.get("reader") != "ar_dhte" or (only and e["id"] not in only):
            continue
        data = (OUT / e["file"]).read_bytes()
        keep(d, e["id"], {"name": e["name"], "url": e["url"]}, "result", e["year"], C["state"], data)
        m, cons, mbad = merits[e["year"]]
        twice = []
        if e.get("hint"):
            pages, a, unsettled, calls = scan(data, e, len(pymupdf.open(stream=data)))
            b, odd_a, odd_b, same = a, [f"pages not settled: {unsettled}"] if unsettled else [], [], not unsettled
            n = len(pymupdf.open(stream=data))
        else:
            a, b, odd_a, odd_b, n, twice = both(OUT / e["file"], e["layout"])
            same, pages, calls = a == b and not odd_a and not odd_b, list(range(1, n + 1)), 0
        diff = [(dict(x), dict(y)) for x, y in zip(a, b) if x != y][:4]
        bad, added, info = tie(a, e, m, cons, seat_pwd.get(e["year"], {}))
        for r in a:
            seats_only(r)
        towns = []  # after Round 2 a list may name a college short or by its town: it must be one of the year's R1 / R2 colleges
        for r in a:
            for k, cs in (("inst", "course"), ("u_inst", "u_course")):
                course = r[cs].upper()
                if r[k] and course in ("MBBS", "BDS") and e["round"] not in ("R1", "R2") and "waiting" not in r["status"]:
                    got = T.ar_college(r[k], course)
                    towns.append((r[k], course, got and got[0]))
                    if not got or got[0] not in full.get((e["year"], course), set()):
                        bad.append(f"p{r['page']} #{r['sno']}: {r[k]!r} ({course}) is no college of the year's lists")
        nums = [float(re.sub(r"\s*\(A\)", ".5", str(r["sno"]))) for r in a]
        cats = [r["acat"] for r in a]  # merit numbers rise down the list (within each section of a list in sections)
        if any(x >= y and c1 == c2 for x, y, c1, c2 in zip(nums, nums[1:], cats, cats[1:])):
            bad.append("merit numbers not rising down the list")
        with gzip.open(OUT / f"{e['id']}.jsonl.gz", "wt") as g:
            for r in a:
                g.write(json.dumps(r) + "\n")
        s = {"doc": e["id"], "year": e["year"], "round": e["round"], "pages": n, "pages_read": pages, "rows": len(a), "rows_b": len(b),
             "reads_agree": bool(same and a), "checks": (mbad + bad)[:20], "scanned": bool(e.get("hint")), "claude_calls": calls,
             "odd_a": odd_a[:8], "odd_b": odd_b[:8], "diff": diff,
             "added_after_merit_list": added, "short_names": sorted(set(towns)), "printed_twice": twice, "info": info[:20]}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != e["id"]] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        mb = sum(1 for r in a if r["course"].upper() in ("MBBS", "BDS") or r["u_course"].upper() in ("MBBS", "BDS"))
        print(e["id"], n, "pages", pages if e.get("hint") else "", len(a), "rows", mb, "MBBS/BDS", "agree" if s["reads_agree"] else
              f"DIFFER (b {len(b)}, odd {odd_a[:2]}/{odd_b[:2]})", s["checks"], "added", added, sorted(set(towns)), twice, info[:4], flush=True)


if __name__ == "__main__":
    main({x[4:] for x in sys.argv[1:] if x.startswith("doc=")})
