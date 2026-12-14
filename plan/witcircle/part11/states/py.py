"""Phase 1.2 pocket 23: Puducherry (CENTAC, Centralised Admission Committee) MBBS/BDS counselling 2024-2026: provisional
allotment lists, read two ways.

Sources: centacpuducherry.in's home page (live, and its Internet Archive copies Sep 2024 - Feb 2026) links every UG NEET
list: data/py/ug_lists_wb.json, data/py/ug_lists_2026.json. 2024 Round 1-3, Stray and 2025 Round 1 are CENTAC HTML pages
(kept in data/py/html/) that link one Google Drive PDF per quota (Government Quota overall, Management Quota overall,
Christian Minority, Telugu Minority, NRI; 2024 Stray: existing and fresh candidates); the other rounds are one Drive PDF
each. A list prints, page by page, one section "QUOTA - [U.T. / minority] - College, Place - [Course]" with SL NO | APP NO
| NAME | NEET ALL INDIA RANK | NEET SCORE | RESIDENCE | APPLIED CATEGORY | ALLOTTED CATEGORY | STATUS. The lists hold
MBBS, BDS, BAMS and B.V.Sc. sections: MBBS / BDS rows only are kept. Application numbers and names are read past (an
application no. is used in memory only, to find a candidate listed twice).
Notices: 2026 Round 2 additional list (5 seats withheld in Rounds 1-2 for W.A. 2674/2026, released 05 Oct 2026; a table
with college short name, course and round): read the same two ways, each row into its round. 2024 Round 1 additional
(one withheld UGE/MSP seat at MGPGIDS released), 2024 Stray one vacant seat (SVDC management quota) and 2026 Stray
additional (one candidate, Government Quota, court order): print no rank / no college: kept as sources, noted.
Read A: PyMuPDF's table finder, section from PyMuPDF's page text. Read B: pdfplumber's tables, section from its page
text. They must agree row for row.

Run: python3 py.py [again] [doc=<id>]   (rows in data/py/, summary in data/py/summary.json)
"""
import gzip
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pymupdf
import requests

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "py"
CACHE = OUT / "pdf"
HOME = "https://centacpuducherry.in/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
HTML = {(2024, "R1"): "2024_UG-NEET_first_round_final_allotment_01_09_2024.html",  # (the pages are kept in data/py/html/)
        (2024, "R2"): "2024_UG-NEET_second_round_provisional_allotment_list.html",
        (2024, "R3"): "2024_UG-NEET_round_three_provisional_allotment_list.html",
        (2024, "STRAY"): "2024_UG-NEET_stray_round_provisional_allotment_list.html",
        (2025, "R1"): "2025_UGNEET_Round_1_provisional_list.html"}
# (id, year, round, Drive file id, title); "-FIRST": superseded by a revised list of the same part (read, kept, not used)
LISTS = [
    ("py_2024_R1_GQ", 2024, "R1", "1WQ-lCTxbKcj6qszcb1rJSGIwT8ElcKYt", "Round 1 provisional allotment: Government Quota - overall"),
    ("py_2024_R1_MQ", 2024, "R1", "1n0-UvA8ehGhD2OOBDcEnGluiZCJt1qfF", "Round 1 provisional allotment: Management Quota - overall"),
    ("py_2024_R1_CM", 2024, "R1", "1JmJhRpl1sgH2JrlNwzmnLugSW_mnGAMM", "Round 1 provisional allotment: Christian Minority"),
    ("py_2024_R1_TM", 2024, "R1", "1oFsmjAtjLf7BDKLNb17ITFxeV5GABnnf", "Round 1 provisional allotment: Telugu Minority"),
    ("py_2024_R1_NRI", 2024, "R1", "15RL4OZUTaN0_GZDkDLW6utNzTkBz8IFx", "Round 1 provisional allotment: NRI"),
    ("py_2024_R2_GQ", 2024, "R2", "1WsxW_oF6WEkmWq3wPYpgqhyTR_fDdYj6", "Round 2 provisional allotment: Government Quota - overall"),
    ("py_2024_R2_MQ", 2024, "R2", "1kI0PXIuw1Zu8Ee89DWXJrvhSChQfoy26", "Round 2 provisional allotment: Management Quota - overall"),
    ("py_2024_R2_CM_FIRST", 2024, "R2-FIRST", "1CUib4Yut09Rp4KrnT-Z2wnCDFWMhepK6", "Round 2 provisional allotment: Christian Minority"),
    ("py_2024_R2_CM", 2024, "R2", "1GG6SdpBSorh0c6IR9a8Ce3M1uH8Lu0Z7", "Round 2 provisional allotment: Christian Minority - Revised"),
    ("py_2024_R2_TM", 2024, "R2", "1Qrn6kEAv44ZMEcJhDZNnC9XotniGZ-lO", "Round 2 provisional allotment: Telugu Minority"),
    ("py_2024_R2_NRI", 2024, "R2", "1c4RppaZztQQX2cnZRzhkVTV1jgRSUQEY", "Round 2 provisional allotment: NRI"),
    ("py_2024_R3_GQ", 2024, "R3", "1qNqrloLY8fP3WBQSauEbsekWBIWcPShB", "Round 3 provisional allotment: Government Quota - overall"),
    ("py_2024_R3_MQ", 2024, "R3", "1fHybevlCwKkWG5XOxbiWqqvTCQFOxLMt", "Round 3 provisional allotment: Management Quota - overall"),
    ("py_2024_R3_CM", 2024, "R3", "1dwNPTzzqGcy_utyLeJDY-RJTESIAadWN", "Round 3 provisional allotment: Christian Minority"),
    ("py_2024_R3_TM", 2024, "R3", "1ftzvEPHTkcPtF6zjWAcsxzQy2v82TluK", "Round 3 provisional allotment: Telugu Minority"),
    ("py_2024_R3_NRI", 2024, "R3", "1znqzNFLm2992deLFvSDzQZI6TSi-3a2p", "Round 3 provisional allotment: NRI"),
    ("py_2024_R3_NRI_FRESH", 2024, "R3", "1QORb7kLDtN20ZY9g-UQ0Cq0YFQKnCDo1", "Round 3 provisional allotment: NRI quota - fresh candidates (MBBS)"),
    ("py_2024_STRAY_GQ", 2024, "STRAY", "1kpswgZSYJAPziqtpNeum3VHU8j7KwQWs", "Stray round provisional allotment: Government Quota - existing candidates"),
    ("py_2024_STRAY_MQ", 2024, "STRAY", "18Y7gX4A9cJLyUX8-wPTd7ZOEXUMLN1iv", "Stray round provisional allotment: Management Quota - existing candidates (Revised)"),
    ("py_2024_STRAY_NRI", 2024, "STRAY", "1LO8E6EbAUOv17Zk7LMqqxvKxi4txlazb", "Stray round provisional allotment: NRI - existing candidates"),
    ("py_2024_STRAY_GQ_FRESH", 2024, "STRAY", "1gnCvsKh1RyhwyQnMyqb-2huhFe3eKyE9", "Stray round provisional allotment: Government Quota - fresh candidates"),
    ("py_2024_STRAY_MQ_FRESH", 2024, "STRAY", "1cRqP8sr1ADAIX_Exxqmj5Pj89w1teOaw", "Stray round provisional allotment: Management Quota - fresh candidates"),
    ("py_2024_SSTRAY", 2024, "SSTRAY", "1vsbAAkfkItqPyi8R2Be-4CfmPHumdiXp", "[04-12-2024] Special stray round provisional allotment list - Medical"),
    ("py_2025_R1_GQ", 2025, "R1", "1oz0E4fjasjlz_uViUuctS9BjkQMyoWM9", "Round 1 provisional allotment: Government Quota - overall"),
    ("py_2025_R1_MQ", 2025, "R1", "1DqR3P5vwPIxEnX8CzBncwmJM6NaWwfbZ", "Round 1 provisional allotment: Management Quota - overall"),
    ("py_2025_R1_TM", 2025, "R1", "1RA27leGzspZttHTqng50vNkX47JHF2tU", "Round 1 provisional allotment: Telugu Minority"),
    ("py_2025_R1_CM", 2025, "R1", "1HdmAHl1Bg6lzvUeVJS7zQ_xF7QKzQgIp", "Round 1 provisional allotment: Christian Minority"),
    ("py_2025_R1_NRI", 2025, "R1", "1j9SA4WKgKOpncJJHCLi51UQLRZCbPW-l", "Round 1 provisional allotment: NRI"),
    ("py_2025_R2", 2025, "R2", "1jasExH-Wao_o1XsO_Nh5MDITzLsF5IjD", "[23-09-2025] Round 2 provisional allotment list"),
    ("py_2025_R3", 2025, "R3", "1PGFJ585aUzs_elSGEc7ny5Uj2Ms2olwP", "[04-11-2025] Round 3 provisional allotment list"),
    ("py_2025_STRAY", 2025, "STRAY", "1J4t_9_nmhcgyIGmbbrg8dRNU9IC2_RzI", "[19-11-2025] Stray round provisional allotment list - existing candidates"),
    ("py_2025_STRAY_FRESH", 2025, "STRAY", "1GR-wefB9RJVmuakFfL9xjCu5JqXeGMKh", "[19-11-2025] Stray round provisional allotment list - Dental / BAMS - fresh candidates"),
    ("py_2025_SSTRAY2", 2025, "SSTRAY2", "1sLxVKriabEwrgJZxwo_qnnkjnZBypebF", "[09-12-2025] Special stray 2 provisional allotment list"),
    ("py_2026_R1", 2026, "R1", "1iAWxPaKbOcZlWJfzqsbsStstcxtbzYLN", "[03-09-2026] Round 1 provisional allotment list"),
    ("py_2026_R2", 2026, "R2", "1fFxGO86-9cZW77UzpSAIhutPikcR3DKl", "[13-09-2026] Round 2 provisional allotment list"),
    ("py_2026_R2_ADDL", 2026, "ADDL", "1Re1QVmQ--2Kt6BJGWSyCkrlF1fePDazU", "[05-10-2026] Round 2 - additional provisional allotment list (notice)"),
    ("py_2026_R3", 2026, "R3", "1YsZpbj7YGEv1rqj5ip1fITGTZMbMcIyk", "[12-10-2026] Round 3 provisional allotment list"),
    ("py_2026_STRAY", 2026, "STRAY", "1MgtwCYUA0kuXNU8ZKv-hQXstxTOkPBGT", "[24-10-2026] Stray round provisional allotment list - existing candidates"),
    ("py_2026_STRAY_FRESH", 2026, "STRAY", "1XmSOd7drQbgHpRNDfhKxax1i-4zDlDZZ", "[24-10-2026] Stray round provisional allotment list - fresh candidates"),
    ("py_2026_STRAY2", 2026, "STRAY2", "1553p88CZIzvBm8SDQh5fSyCdAmkQUJzM", "[06-11-2026] Stray two provisional allotment list"),
    ("py_2026_SSTRAY", 2026, "SSTRAY", "1ViTEDmE-_HTDEmUNouKyONERZ0OfWzrC", "[13-11-2026] Special stray provisional allotment list - Medical / Dental"),
    ("py_2026_SSTRAY2", 2026, "SSTRAY2", "1lanfYf8HF0m3hi3zAvjP0Q0JJUkK_V5J", "[26-11-2026] Special stray two provisional allotment list - Dental"),
]
NOTICES = [  # no rank / college printed: sources only
    ("py_2024_R1_ADDL", 2024, "1xR6KotJQhMajAPAQ5Y_-CBc4pAJ56oDT",
     "[02-09-2024] Round 1 additional list: the one UGE/MSP seat withheld at MGPGIDS (W.P. 19853/2024) released"),
    ("py_2024_STRAY_ADDL", 2024, "1W1vFOfuXwyLVpOWiF7n6akukw_5I2Oa4",
     "[05-11-2024] Stray round: one vacant management quota seat at SVDC allotted to the next candidate (BDS MQ fresh merit)"),
    ("py_2026_STRAY_ADDL", 2026, "1bvPYNXZOtDsNRPzAzU4zxSyj2eU9HJYE",
     "[29-10-2026] Stray round additional: one candidate's Government Quota allotment released (W.P. 38666/2026)"),
]
SECTION = re.compile(r"^(GOVERNMENT QUOTA|MANAGEMENT QUOTA|NRI / NRI SPONSORED / OCI / PIO / FN)\s*-\s*(.+?)\s*-\s*\[(.+)\]$")  # "[B.D.S. [SS] - Dental]"
SECTION_START = re.compile(r"^(GOVERNMENT QUOTA|MANAGEMENT QUOTA|NRI / NRI SPONSORED / OCI / PIO / FN) - .*\[[^\]]*$")
FIELDS = ["sno", "app", "air", "score", "res", "ccat", "acat", "status", "inst", "course", "rnd"]
APP = re.compile(r"^6\d{7}$")
STATUS = {"FRESH", "RETAINED", "FIRST", "UPGRADED", "TRANSFER"}
LINE = re.compile(r"^(\d+) (6\d{7}) (.*)$")


def section(text):
    """A section line: (quota words, middle (U.T. / minority / college), course) or None."""
    line = " ".join(text.split())
    line = re.sub(r"\s*DATE\s*:.*$", "", line)
    m = SECTION.match(line)
    return (m.group(1), m.group(2), " ".join(m.group(3).split())) if m else None


def cats_of(ws, two):
    """Category words -> (applied, allotted). "MBC/ GSS" is one category. Two expected, one printed: the applied
    category is blank (an NRI-resident candidate on a management seat), the allotted one printed."""
    cats = []
    for w in ws:
        if cats and (cats[-1].endswith("/") or w.startswith("/")):
            cats[-1] += w
        else:
            cats.append(w)
    if two and len(cats) == 1:
        return "", cats[0]
    if len(cats) != (2 if two else 1):
        return None
    return (cats[0], cats[1]) if two else ("", cats[0])


def read(pages):
    """Read A: PyMuPDF's page text, one cell per line. A section line sets the section (a page can hold several); the
    heading's words say which columns it prints (APPLIED / ALLOTTED category; COLLEGE, COURSE, ROUND in the additional
    list); a row: SL NO line, APP NO line, the name's lines, AIR, score, residence, categories, status (or college,
    course, round)."""
    rows, odd = [], []
    for pno, text in enumerate(pages):
        ls = []
        for x in text.split("\n"):  # PyMuPDF sometimes prints "62605163 NAME" or "1 62602766 NAME" on one line
            x = " ".join(x.split())
            m = re.match(r"^(\d{1,4}) (6\d{7})(?: (.*))?$", x) or re.match(r"^()(6\d{7}) (.*)$", x)
            ls += [y for y in m.groups() if y] if m else [x] if x else []
        sec, cols, i = None, set(), 0
        while i < len(ls):
            s = section(ls[i]) or (section(ls[i] + " " + ls[i + 1]) if i + 1 < len(ls) else None)  # a title on two lines
            if s:
                sec, cols, i = s, set(), i + (1 if section(ls[i]) else 2)
                continue
            cols |= set(ls[i].split()) & {"APPLIED", "ALLOTTED", "COLLEGE", "COURSE", "ROUND"}
            if not (ls[i].isdigit() and i + 1 < len(ls) and APP.match(ls[i + 1])):
                i += 1
                continue
            sno, app, j = int(ls[i]), ls[i + 1], i + 2
            while j < len(ls) and not ls[j].isdigit():
                j += 1
            if j + 2 >= len(ls) or not ls[j + 1].isdigit():
                odd.append(f"page {pno + 1}: row {sno}: no AIR / score")
                i = j
                continue
            r = {f: "" for f in FIELDS}
            r.update(sno=sno, app=app, air=int(ls[j]), score=int(ls[j + 1]), res=ls[j + 2], rnd=None)
            k = j + 3
            if "COLLEGE" in cols:
                if k + 4 >= len(ls) or not ls[k + 4].isdigit():
                    odd.append(f"page {pno + 1}: row {sno}: {ls[k:k + 5]}")
                    i = k
                    continue
                r.update(ccat=ls[k], acat=ls[k + 1], inst=ls[k + 2], course=ls[k + 3], rnd=int(ls[k + 4]))
                i = k + 5
            else:
                e = k
                while e < len(ls) and ls[e] not in STATUS and e < k + 4:
                    e += 1
                c = cats_of(" ".join(ls[k:e]).split(), "APPLIED" in cols) if e < len(ls) and ls[e] in STATUS else None
                if c is None:
                    odd.append(f"page {pno + 1}: row {sno}: categories / status {ls[k:e + 1]}")
                    i = e
                    continue
                r["ccat"], r["acat"], r["status"] = c[0], c[1], ls[e]
                i = e + 1
            if not sec and not r["inst"]:
                odd.append(f"page {pno + 1}: no section heading")
            r["section"] = list(sec) if sec else None
            r["page"] = pno + 1
            rows.append(r)
    return rows, odd


def read_text(pages):
    """Read B: pdfplumber's text lines. A section line sets the section; a heading's words say which columns the
    section prints (APPLIED / ALLOTTED category; COLLEGE COURSE ROUND in the additional list); a row line is
    SL NO, APP NO, name, AIR, score, residence, categories ("MBC/ GSS" one category), status (or college, course, round)."""
    rows, odd = [], []
    for pno, text in enumerate(pages):
        sec, cols, prev = None, set(), ""
        for line in text.split("\n"):
            s = section(line) or (section(prev + " " + line) if SECTION_START.match(prev) else None)  # a title on two lines
            prev = line
            if s:
                sec, cols = s, set()
                continue
            words = set(line.split())
            if words & {"SL", "SNO", "APPLIED", "ALLOTTED", "COLLEGE"}:
                cols |= words
                continue
            m = LINE.match(line)
            if not m:
                continue
            sno, app, rest = int(m.group(1)), m.group(2), m.group(3).split()
            i = next((j for j, w in enumerate(rest) if w.isdigit()), None)
            if i is None or i + 2 >= len(rest) or not rest[i + 1].isdigit():
                odd.append(f"page {pno + 1}: row {sno}: no AIR / score")
                continue
            r = {f: "" for f in FIELDS}
            r.update(sno=sno, app=app, air=int(rest[i]), score=int(rest[i + 1]), res=rest[i + 2], rnd=None)
            tail = rest[i + 3:]
            if "COLLEGE" in cols:  # the additional list: categories, college, course, round
                if len(tail) < 5 or not tail[-1].isdigit():
                    odd.append(f"page {pno + 1}: row {sno}: {tail}")
                    continue
                r.update(ccat=tail[0], acat=tail[1], inst=" ".join(tail[2:-2]), course=tail[-2], rnd=int(tail[-1]))
            else:
                c = cats_of(tail[:-1], "APPLIED" in cols) if tail and tail[-1] in STATUS else None
                if c is None:
                    odd.append(f"page {pno + 1}: row {sno}: categories / status {tail}")
                    continue
                r["ccat"], r["acat"], r["status"] = c[0], c[1], tail[-1]
            if not sec and not r["inst"]:
                odd.append(f"page {pno + 1}: no section heading")
            r["section"] = list(sec) if sec else None
            r["page"] = pno + 1
            rows.append(r)
    return rows, odd


def fetch(drive_id):
    f = CACHE / f"{drive_id}.pdf"
    if f.exists() and f.stat().st_size:
        return f.read_bytes()
    r = S.get("https://drive.google.com/uc", params={"export": "download", "id": drive_id}, timeout=200)
    data = r.content
    if data[:4] != b"%PDF":
        c = re.search(r'name="confirm" value="([^"]+)"', r.text)
        u = re.search(r'name="uuid" value="([^"]+)"', r.text)
        if c:
            data = S.get("https://drive.usercontent.google.com/download", timeout=250,
                         params={"id": drive_id, "export": "download", "confirm": c.group(1), "uuid": u.group(1) if u else ""}).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def checks(rows):
    """Serials 1..n within each section (a section's rows run on across pages); AIR on every row; an application no.
    at most once per section."""
    out = []
    prev = None
    for r in rows:
        if r["sno"] != 1 and r["sno"] != (prev or 0) + 1:
            out.append(f"serial {r['sno']} after {prev} (page {r['page']})")
        prev = r["sno"]
    if any(r["air"] is None for r in rows):
        out.append(f"{sum(1 for r in rows if r['air'] is None)} rows without AIR")
    seen = {}
    for r in rows:
        k = (r["app"], tuple(r["section"] or ()), r["inst"])
        seen[k] = seen.get(k, 0) + 1
    if any(v > 1 for v in seen.values()):
        out.append("an application no. twice in one section")
    return out[:20]


def main():
    d = db()
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    OUT.mkdir(parents=True, exist_ok=True)
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    for _id, year, drive_id, title in NOTICES:
        data = fetch(drive_id)
        if data[:4] == b"%PDF":
            keep(d, _id, {"name": title, "url": f"https://drive.google.com/file/d/{drive_id}/view"}, "notice", year,
                 "Puducherry", data)
    for _id, year, rnd, drive_id, title in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(drive_id)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        url = f"https://drive.google.com/file/d/{drive_id}/view"
        keep(d, _id, {"name": title, "url": url}, "result", year, "Puducherry", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read([p.get_text() for p in doc])
        with pdfplumber.open(CACHE / f"{drive_id}.pdf") as pl:
            b, odd_b = read_text([p.extract_text() or "" for p in pl.pages])

        def flat(rs):
            """Text compared without spaces; pdfplumber drops the "ti" / "fi" / "fl" / "ff" ligatures of the section
            line ("Ins tute"): those letter pairs are left out of both reads' section text."""
            def lig(x):
                return re.sub(r"ti|fi|fl|ff", "", re.sub(r"[\s\x00]", "", x))
            return [{k: (re.sub(r"\s", "", v) if isinstance(v, str) else [lig(x) for x in v] if isinstance(v, list) else v)
                     for k, v in r.items()} for r in rs]
        fa, fb = flat(a), flat(b)
        same = fa == fb and len(a) > 0 and not odd_a and not odd_b
        diff = [({k: v for k, v in x.items() if x.get(k) != y.get(k) and k != "app"},
                 {k: v for k, v in y.items() if x.get(k) != y.get(k) and k != "app"}) for x, y in zip(fa, fb) if x != y][:6]
        own = checks(a)
        twice = sum(1 for app in {r["app"] for r in a} if sum(1 for r in a if r["app"] == app) > 1)
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps({k: v for k, v in dict(row, round=rnd).items() if k != "app"}) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "title": title, "url": url, "pages": len(doc), "rows": len(a),
             "rows_b": len(b), "reads_agree": same, "checks": own, "odd_a": odd_a[:10], "odd_b": odd_b[:10],
             "n_odd": [len(odd_a), len(odd_b)], "candidates_listed_twice": twice, "diff": diff}
        summary = [x for x in summary if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              own or "", flush=True)


if __name__ == "__main__":
    main()
