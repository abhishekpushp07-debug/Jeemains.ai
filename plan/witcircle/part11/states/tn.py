"""Phase 1.2 pocket 9: Tamil Nadu (Selection Committee, DME&R) MBBS/BDS allotment lists 2024-2026, read two ways.

Two layouts on tnmedicalselection.net:
 1. row-wise lists (Government Quota 92.5%, Management Quota incl. NRI / minority, most 7.5% rounds):
    SNO, GRANK, application no., name, community (GQ lists), T.MARK, ALLOTTED TO ("GQ_MBBS (Govt. Colleges)" over the
    college's name), CATEGORY (MQ's seat category; GQ's special seats such as "CMC 20%").
 2. college-wise lists (7.5% government-school Round 1 and the special categories): "COLLEGE : name", then SNO, RANK,
    application no., name, TOTAL MARKS, COMMUNITY.
 3. 2025's special-category lists: SNO, RANK, application no., name, TOTAL MARKS, COMMUNITY, COLLEGE ALLOTTED.
Names and application numbers are read past and never stored. Ranks are Tamil Nadu's own merit ranks (GQ and MQ lists
are separate), not AIR; NEET marks are kept with them.

Read A: PyMuPDF's text lines (dict mode). Read B: PyMuPDF's single words. Both place fields by the bands the header
and the data fix (numbers left of the name, the allotment cell starting "XX_MBBS"/"XX_BDS", the college on the lines
below at that same edge, the category at the right). They must agree row for row.
Rounds: Tamil Nadu's titles rarely name the round; each list's date is matched to the round windows of that year's own
counselling-schedule notices (ROUND_STARTS below, each from the notices on the same site).

Run: python3 tn.py [again | differ | doc=<id> ...]   (rows in data/tn/, summary in data/tn/summary.json)
"""
import datetime as dt
import gzip
import json
import re
import sys
from html import unescape
from pathlib import Path
from urllib.parse import urljoin

import pymupdf
import requests
import urllib3

urllib3.disable_warnings()
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from readhelp import again_stored  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "tn"
SITE = "https://tnmedicalselection.net/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
NOT_UG = r"P\.?G\b|M\.?D\b|M\.?S\.?,|NURSING|DIPLOMA|ALLIED|PARAMEDICAL|BAMS|BSMS|BHMS|BUMS|AYUSH|SIDDHA|HOMOEO|ORDER|ATTENTION|VACANCY|SCHEDULE"
# Round windows from each year's schedule notices (tnmedicalselection.net): a list belongs to the last round started on or
# before its date. 2024: special categories 23.08, R1 29-30.08, R2 25-26.09, R3 17-18.10, stray 30.10, special stray 25.12.
# 2025: special categories 30.07, R1 18.08, R2 24.09, R3 03.11 (after the extension notice of 23.10), stray 17.11 (schedule
# 10.11), special stray Dec 2025 - Jan 2026. 2026: special categories 14.08, R1 27.08, R2 15.09, R3 12.10, stray 22.10
# (schedule 17.10), special stray 11.11 (schedule 03.11), special stray II 23.11 (BDS schedule 18.11) and Dec (MBBS 09.12).
ROUND_STARTS = {
    2024: [("SPECIAL", "2024-07-01"), ("R1", "2024-08-27"), ("R2", "2024-09-20"), ("R3", "2024-10-10"), ("STRAY", "2024-10-25"), ("SSTRAY", "2024-11-20")],
    2025: [("SPECIAL", "2025-07-01"), ("R1", "2025-08-10"), ("R2", "2025-09-20"), ("R3", "2025-10-25"), ("STRAY", "2025-11-10"), ("SSTRAY", "2025-12-01"), ("SSTRAY2", "2026-01-01")],
    2026: [("SPECIAL", "2026-07-01"), ("R1", "2026-08-20"), ("R2", "2026-09-10"), ("R3", "2026-10-05"), ("STRAY", "2026-10-18"), ("SSTRAY", "2026-11-01"), ("SSTRAY2", "2026-11-18")],
}
COMMUNITIES = {"OC", "BC", "BCM", "MBC&DNC", "MBC", "SC", "SCA", "ST", "MBC/DNC"}


def links():
    """Every MBBS/BDS allotment list linked from the site now, or in its Wayback snapshots since July 2024."""
    pages = [(SITE, S.get(SITE, timeout=60, verify=False).text)]
    cdx = S.get("http://web.archive.org/cdx/search/cdx", params={"url": "tnmedicalselection.net/", "output": "json",
                "from": "202407", "filter": "statuscode:200"}, timeout=90).json()[1:]
    for x in cdx:
        try:
            pages.append((SITE, S.get(f"http://web.archive.org/web/{x[1]}id_/{SITE}", timeout=90).text))
        except requests.RequestException:
            continue
    out = {}
    for base, h in pages:
        for a, t in re.findall(r'href=["\']([^"\']+)["\'][^>]*>((?:(?!</a>)[\s\S]){0,400})</a>', h):
            t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", unescape(t))).strip()
            f = a.split("/")[-1]
            if (re.search(r"M\.?B\.?B\.?S|B\.?D\.?S", t, re.I) and re.search(r"allot", t, re.I) and f.lower().endswith(".pdf")
                    and re.match(r"\d{14}\.pdf$", f) and not re.search(NOT_UG, t, re.I)):
                # absolute links as the site gives them (since late 2026 its files sit on its own blob storage);
                # relative ones ("news/x.pdf", "x.pdf") are the site's news folder
                url = a if a.startswith("http") else urljoin(SITE + "news/", f)
                out.setdefault(f, {"file": f, "title": t, "url": url})
    return list(out.values())


def classify(o):
    t, f = o["title"], o["file"]
    day = dt.date(int(f[4:8]), int(f[2:4]), int(f[0:2]))
    m = re.search(r"(20\d\d)\s*-\s*20\d\d", t)
    year = int(m.group(1)) if m else (day.year if day.month >= 6 else day.year - 1)
    rnd = None
    for name, start in ROUND_STARTS.get(year, []):
        if day.isoformat() >= start:
            rnd = name
    u = t.upper()
    if re.search(r"SPORTS", u):
        quota = "SPORTS"
    elif re.search(r"EX-?SERVICE", u):
        quota = "EXS"
    elif re.search(r"\bPWD\b", u):
        quota = "PWD"
    elif re.search(r"SPECIAL CATEGORY", u):
        quota = "SPECIALCAT"
    elif re.search(r"7\.5", u):
        quota = "GQ7.5"
    elif "MANAGEMENT" in u and "GOVERNMENT" not in u:
        quota = "MQ"
    elif "GOVERNMENT" in u and "MANAGEMENT" in u:
        quota = "GQMQ"
    else:
        quota = "GQ"
    if quota == "GQ7.5" and rnd == "SPECIAL":
        rnd = "R1"  # the 7.5% government-school Round 1 runs with the special categories, before the GQ Round 1
    stage = "final" if re.search(r"\bFINAL\b", u) else "provisional"
    return {**o, "year": year, "round": rnd, "quota": quota, "stage": stage, "date": day.isoformat()}


def layout(doc):
    for p in doc:
        words = pwords(p)
        w = {x[4] for x in words}
        if "GRANK" in w:
            return 1
        h = heads(words) or {}
        if "COLLEGE" in h and "ALLOTTED" in h and "RANK" in h:
            return 3
        if "COLLEGE" in w and ":" in w and "RANK" in w:
            return 2
    return 0


def heads(words):
    """Header word positions: {"SNO": (x0, x1), ...}, from the header row (the row holding SNO and NAME). Lists from
    Round 2 on have two allotment columns, "ALLOTTED FROM" (the seat held before the round) and "ALLOTTED TO":
    the first is kept as "ALLOTTED_FROM"."""
    sno = next((w for w in words if w[4] == "SNO"), None)
    if not sno:
        return None
    h = {}
    for w in sorted((w for w in words if abs(w[1] - sno[1]) < 4), key=lambda w: w[0]):
        if w[4] == "ALLOTTED" and "ALLOTTED" in h:
            h["ALLOTTED_FROM"] = h["ALLOTTED"]
        h[w[4]] = (w[0], w[2])
    return h


def blank():
    return {"sno": None, "rank": None, "marks": None, "comm": "", "allot": "", "college": "", "cat": "",
            "from": "", "from_college": "", "status": ""}


COMM_WORDS = {"OC", "BC", "BCM", "MBC&DNC", "MBC&", "DNC", "MBC", "SC", "SCA", "ST", "&DNC", "MBC/DNC"}
RK = re.compile(r"^\d+[A-Z]?$")  # Tamil Nadu marks tied ranks with a letter: 249, 249A, 250
# an allotment cell: "GQ_MBBS (Govt. Colleges)", "NRI_Lapsed_MBBS (SF Colleges)", or the 7.5% lists' "MBBS (Govt. Colleges)"
ALLOT = re.compile(r"^(?:[A-Za-z0-9.]+_)*(?:MBBS|BDS)\b")


def pwords(p):
    """The page's words where the page shows them (2026's stray lists are quarter-turned pages)."""
    ws = p.get_text("words")
    if not p.rotation:
        return ws
    m = p.rotation_matrix
    return [tuple(pymupdf.Rect(w[:4]) * m) + tuple(w[4:]) for w in ws]


def comm(tokens):
    """Only community words (a long name can run into the column); a wrapped "MBC& DNC" is one community."""
    t = " ".join(x for x in " ".join(tokens).split() if x in COMM_WORDS)
    return re.sub(r"MBC\s*&\s*DNC|MBC\s+&DNC", "MBC&DNC", t)


def lines_of(p):
    """Read A's text lines (dict mode) as (y, x0, text, x1), page footers left out; text printed twice on the same spot
    (2024 lists draw some cells twice for bold) counts once."""
    out, seen = [], set()
    m = p.rotation_matrix if p.rotation else None
    for blk in p.get_text("dict")["blocks"]:
        for ln in blk.get("lines", []):
            # a line breaks where a wide blank span separates two cells ("CMC General", " ", "Retained" in 2026's lists)
            pieces = [[]]
            for s in ln["spans"]:
                if not s["text"].strip() and s["bbox"][2] - s["bbox"][0] > 4:
                    pieces.append([])
                else:
                    pieces[-1].append(s)
            for sp in pieces:
                txt = "".join(s["text"] for s in sp).strip()
                if not txt:
                    continue
                r = pymupdf.Rect(sp[0]["bbox"]) | pymupdf.Rect(sp[-1]["bbox"])
                bb = r * m if m else r
                k = (txt, round(bb.x0), round(bb.y0))
                if not txt.startswith("Page-") and k not in seen:
                    seen.add(k)
                    out.append((bb.y0, bb.x0, txt, bb.x1))
    return sorted(out)


def words_of(p):
    """Read B's words, page footers left out; a word printed twice on the same spot counts once."""
    words, seen = [], set()
    for w in pwords(p):
        k = (w[4], round(w[0]), round(w[1]))
        if k not in seen:
            seen.add(k)
            words.append(w)
    foot = [w[1] for w in words if w[4].startswith("Page-")]
    return sorted((w for w in words if not any(abs(w[1] - f) < 3 for f in foot)), key=lambda w: (w[1], w[0]))


# ---------- layout 1 ----------

def bands1(h):
    tm = h.get("T.MARK")
    cm = h.get("COMMUNITY") or h.get("COMM")
    cat = h.get("CATEGORY") or h.get("SELCAT")  # 2024 MQ lists say SELCAT; some lists (7.5% rounds) have no category column
    st = h.get("Status")
    fr, to = h.get("ALLOTTED_FROM"), h.get("ALLOTTED")
    # "ALLOTTED FROM" / "ALLOTTED TO": cells start well left of their headers; the edge between them is half-way back
    # from the TO header to the FROM header
    edge = to[0] - (to[0] - fr[0]) / 2 if fr else None
    g = h["GRANK"]  # ranks sit under GRANK (right-aligned, so a long one starts a little left of it); serials before
    return {"rank": (g[0] - 15, g[1] + 25), "marks": (tm[0] - 20, tm[1] + 8), "comm": (cm[0] - 25, tm[0] - 2) if cm else None,
            "cat": cat[0] - 40 if cat else 1e9, "status": st[0] - 15 if st else 1e9, "to": edge, "after_marks": tm[1]}


def allot_cells(cells, b):
    """cells: (y, x0, text) runs of one row -> {"allot", "college", "from", "from_college", "cat", "status"}."""
    out = {}
    starts = [c for c in cells if ALLOT.match(c[2]) and c[1] < b["cat"]]
    if not starts and b["to"] is None:  # a row printing only the college's name after the marks (2026 7.5% special stray)
        out["college"] = " ".join(" ".join(t.split()) for y, x, t in sorted(cells)
                                  if b["after_marks"] <= x < b["cat"] and not t.isdigit())
    for c in starts:
        side = "from" if b["to"] is not None and c[1] < b["to"] else "allot"
        if side in out:
            continue
        out[side] = " ".join(c[2].split())
        out[side.replace("allot", "college") if side == "allot" else "from_college"] = " ".join(
            " ".join(t.split()) for y, x, t in cells if abs(x - c[1]) < 3 and y > c[0] + 2 and x < b["cat"])
    out["cat"] = " ".join(" ".join(t.split()) for y, x, t in cells if b["cat"] <= x < b["status"])
    out["status"] = " ".join(" ".join(t.split()) for y, x, t in cells if x >= b["status"])
    return out


def rows1_a(p, h):
    b = bands1(h)
    lines = lines_of(p)
    hy = next(y for y, x, t, _ in lines if t.startswith("SNO"))
    # a row starts at its serial number (sometimes one text line with the rank: "236 249")
    starts = [(y, x, t) for y, x, t, _ in lines if x < b["rank"][0] and y > hy + 4 and t.split()[0].isdigit()]
    out = []
    for i, (y, _, sno) in enumerate(starts):
        y2 = starts[i + 1][0] if i + 1 < len(starts) else 1e9
        mine = [ln for ln in lines if y - 2 <= ln[0] < y2 - 2]
        r = blank()
        first = sno.split()
        r["sno"] = int(first[0])
        r["rank"] = first[1] if len(first) > 1 and RK.match(first[1]) else next(
            (lt.split()[0] for ly, lx, lt, _ in mine if b["rank"][0] <= lx < b["rank"][1] and RK.match(lt.split()[0])), None)  # "1009A 26UG8..." too
        r["marks"] = next((int(lt) for ly, lx, lt, _ in mine if b["marks"][0] <= lx < b["marks"][1] and lt.isdigit()), None)
        if b["comm"]:
            # lines starting in the column, and the end of a name line that runs into it ("... R MBC&")
            toks = []
            for ly, lx, lt, lx1 in mine:
                if b["comm"][0] <= lx < b["comm"][1]:
                    toks.append(lt)
                elif lx < b["comm"][0] < lx1:
                    tail = []
                    for t in reversed(lt.split()):
                        if t not in COMM_WORDS:
                            break
                        tail.insert(0, t)
                    toks += tail
            r["comm"] = comm(toks)
        r.update(allot_cells([(ly, lx, lt) for ly, lx, lt, _ in mine], b))
        out.append(r)
    return out


def rows1_b(p, h):
    b = bands1(h)
    words = words_of(p)
    hdr_y = next(w[1] for w in words if w[4] == "SNO")
    below = [w for w in words if w[1] > hdr_y + 4]
    starts = [w for w in below if w[0] < b["rank"][0] and w[4].isdigit()
              and any(b["rank"][0] <= v[0] < b["rank"][1] and abs(v[1] - w[1]) < 3 and RK.match(v[4]) for v in below)]
    out = []
    for i, s0 in enumerate(starts):
        y, y2 = s0[1], (starts[i + 1][1] if i + 1 < len(starts) else 1e9)
        mine = [w for w in words if y - 2 <= w[1] < y2 - 2]
        r = blank()
        r["sno"] = int(s0[4])
        r["rank"] = next((w[4] for w in mine if b["rank"][0] <= w[0] < b["rank"][1] and RK.match(w[4])), None)
        r["marks"] = next((int(w[4]) for w in mine if b["marks"][0] <= w[0] < b["marks"][1] and w[4].isdigit()), None)
        if b["comm"]:
            r["comm"] = comm(w[4] for w in mine if b["comm"][0] <= w[0] < b["comm"][1])
        # each printed line in runs of words (a gap over 10 points ends a run): a long college name running past the
        # category column's edge stays one run with its college
        runs = []
        cols = [w[0] for w in mine if ALLOT.match(w[4])]  # where this row's allotment cells start
        for w in sorted(mine, key=lambda w: (round(w[1]), w[0])):
            # a run also ends at the Status column's edge ("CMC 20%" then "Retained") and where an allotment cell starts
            # (a long FROM college name runs up to the TO college on the same line)
            if (runs and abs(runs[-1]["y"] - w[1]) < 3 and w[0] - runs[-1]["x1"] <= 10 and not (runs[-1]["x0"] < b["status"] <= w[0])
                    and not any(abs(w[0] - c) < 3 for c in cols)):
                runs[-1]["t"].append(w[4])
                runs[-1]["x1"] = w[2]
            else:
                runs.append({"y": w[1], "x0": w[0], "x1": w[2], "t": [w[4]]})
        r.update(allot_cells([(u["y"], u["x0"], " ".join(u["t"])) for u in runs], b))
        out.append(r)
    return out


# ---------- layout 2 ----------

def bands2(h):
    tm = h.get("TOTAL")  # some special-category lists print no marks
    cm = h.get("COMMUNITY") or h.get("COMM")
    return {"rank": (h["RANK"][0] - 15, h["RANK"][1] + 15), "marks": (tm[0] - 5, h.get("MARKS", tm)[1] + 5) if tm else (0, 0),
            "comm": (cm[0] - 25, cm[1] + 25)}


def college2(lines):
    """The page's "COLLEGE : name" heading, from text lines (the heading can be one line or several on one row)."""
    c = next(((y, x) for y, x, t, _ in lines if t.startswith("COLLEGE")), None)
    if not c:
        return ""
    t = " ".join(lt for ly, lx, lt, _ in sorted(lines, key=lambda l: l[1]) if abs(ly - c[0]) < 3 and lx >= c[1])
    return " ".join(re.sub(r"^COLLEGE\s*:?", "", t).strip(" :").split())


def rows2_a(p, h):
    b = bands2(h)
    lines = lines_of(p)
    col = college2(lines)
    sx = h["SNO"][0]
    starts = [(y, x, t) for y, x, t, _ in lines if abs(x - sx) < 12 and t.isdigit()]
    out = []
    for i, (y, _, sno) in enumerate(starts):
        y2 = starts[i + 1][0] if i + 1 < len(starts) else 1e9
        mine = [(ly, lx, lt) for ly, lx, lt, _ in lines if y - 4 <= ly < y2 - 4]
        r = blank()
        r["sno"], r["college"] = int(sno), col
        r["rank"] = next((lt for ly, lx, lt in mine if b["rank"][0] <= lx < b["rank"][1] and RK.match(lt)), None)
        r["marks"] = next((int(lt) for ly, lx, lt in mine if b["marks"][0] <= lx < b["marks"][1] and lt.isdigit()), None)
        r["comm"] = comm(lt for ly, lx, lt in mine if b["comm"][0] <= lx < b["comm"][1])
        out.append(r)
    return out


def rows2_b(p, h):
    b = bands2(h)
    words = words_of(p)
    hdr_y = next(w[1] for w in words if w[4] == "SNO")
    cw = [w for w in words if w[1] < hdr_y]
    i = next((k for k, w in enumerate(cw) if w[4] == "COLLEGE" and k + 1 < len(cw) and cw[k + 1][4] == ":"), None)
    col = " ".join(w[4] for w in cw[i + 2:] if abs(w[1] - cw[i][1]) < 3) if i is not None else ""
    sx = h["SNO"][0]
    starts = [w for w in words if w[1] > hdr_y + 4 and abs(w[0] - sx) < 12 and w[4].isdigit()]
    out = []
    for k, s0 in enumerate(starts):
        y, y2 = s0[1], (starts[k + 1][1] if k + 1 < len(starts) else 1e9)
        mine = [w for w in words if y - 4 <= w[1] < y2 - 4]
        r = blank()
        r["sno"], r["college"] = int(s0[4]), col
        r["rank"] = next((w[4] for w in mine if b["rank"][0] <= w[0] < b["rank"][1] and RK.match(w[4])), None)
        r["marks"] = next((int(w[4]) for w in mine if b["marks"][0] <= w[0] < b["marks"][1] and w[4].isdigit()), None)
        r["comm"] = comm(w[4] for w in mine if b["comm"][0] <= w[0] < b["comm"][1])
        out.append(r)
    return out


# ---------- layout 3 ----------
# 2025's special-category lists: SNO, RANK, APP_NO, NAME, TOTAL MARKS, COMMUNITY, "COLLEGE ALLOTTED" (the college's
# name, left-aligned well before its centred header). The college starts where the COMMUNITY header ends.

def rows3_a(p, h):
    b = bands2(h)
    edge = h["COMMUNITY"][1] - 5
    lines = lines_of(p)
    sx = h["SNO"][0]
    hy = next(w[1] for w in pwords(p) if w[4] == "SNO")
    starts = [(y, x, t) for y, x, t, _ in lines if y > hy + 4 and abs(x - sx) < 12 and t.isdigit()]
    out = []
    for i, (y, _, sno) in enumerate(starts):
        y2 = starts[i + 1][0] if i + 1 < len(starts) else 1e9
        mine = [(ly, lx, lt) for ly, lx, lt, _ in lines if y - 4 <= ly < y2 - 4]
        r = blank()
        r["sno"] = int(sno)
        r["rank"] = next((lt for ly, lx, lt in mine if b["rank"][0] <= lx < b["rank"][1] and RK.match(lt)), None)
        r["marks"] = next((int(lt) for ly, lx, lt in mine if b["marks"][0] <= lx < b["marks"][1] and lt.isdigit()), None)
        r["comm"] = comm(lt for ly, lx, lt in mine if b["comm"][0] <= lx < edge)
        r["college"] = " ".join(" ".join(lt for ly, lx, lt in sorted(mine) if lx >= edge).split())
        out.append(r)
    return out


def rows3_b(p, h):
    b = bands2(h)
    edge = h["COMMUNITY"][1] - 5
    words = words_of(p)
    hdr_y = next(w[1] for w in words if w[4] == "SNO")
    sx = h["SNO"][0]
    starts = [w for w in words if w[1] > hdr_y + 4 and abs(w[0] - sx) < 12 and w[4].isdigit()]
    out = []
    for k, s0 in enumerate(starts):
        y, y2 = s0[1], (starts[k + 1][1] if k + 1 < len(starts) else 1e9)
        mine = [w for w in words if y - 4 <= w[1] < y2 - 4]
        r = blank()
        r["sno"] = int(s0[4])
        r["rank"] = next((w[4] for w in mine if b["rank"][0] <= w[0] < b["rank"][1] and RK.match(w[4])), None)
        r["marks"] = next((int(w[4]) for w in mine if b["marks"][0] <= w[0] < b["marks"][1] and w[4].isdigit()), None)
        r["comm"] = comm(w[4] for w in mine if b["comm"][0] <= w[0] < edge)
        r["college"] = " ".join(w[4] for w in sorted(mine, key=lambda w: (round(w[1]), w[0])) if w[0] >= edge)
        out.append(r)
    return out


def read(doc, kind, which):
    rows = []
    for p in doc:
        words = pwords(p)
        h = heads(words)
        if not h:
            continue
        if kind == 1 and "GRANK" in h:
            got = (rows1_a if which == "a" else rows1_b)(p, h)
        elif kind == 2 and "RANK" in h:
            got = (rows2_a if which == "a" else rows2_b)(p, h)
        elif kind == 3 and "COMMUNITY" in h:
            got = (rows3_a if which == "a" else rows3_b)(p, h)
        else:
            continue
        rows += [{**r, "page": p.number + 1} for r in got]
    return rows


def fetch(o):
    for _ in range(3):  # the live site is slow at times
        try:
            r = S.get(o["url"], timeout=180, verify=False)
            if r.content[:4] == b"%PDF":
                return r.content, o["url"]
            break
        except requests.RequestException:
            continue
    cdx = S.get("http://web.archive.org/cdx/search/cdx", params={"url": o["url"], "output": "json", "filter": "statuscode:200"}, timeout=90).json()[1:]
    for x in cdx[::-1]:
        a = S.get(f"http://web.archive.org/web/{x[1]}id_/{o['url']}", timeout=180)
        if a.content[:4] == b"%PDF":
            return a.content, f"http://web.archive.org/web/{x[1]}/{o['url']}"
    raise RuntimeError(f"not a PDF: {o['url']}")


def main():
    d = db()
    again = "again" in sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    lj = OUT / "lists.json"
    if lj.exists() and "relist" not in sys.argv[1:]:
        found = json.loads(lj.read_text())  # the site and its snapshots were scanned already ("relist" scans again)
    else:
        found = [classify(o) for o in links()]
        lj.write_text(json.dumps(found, indent=1))
    summary = []
    if "stored" in sys.argv[1:]:  # each row's page, from the kept copies (rows must stay the same)
        use = lambda r: {k: v for k, v in r.items() if k != "from_college"}  # noqa: E731
        return again_stored(d, OUT, json.loads((OUT / "summary.json").read_text()),
                            lambda doc: (read(doc, layout(doc), "a"), read(doc, layout(doc), "b")), save,
                            agree=lambda a, b: [use(x) for x in a] == [use(y) for y in b])
    redo = set()
    if "differ" in sys.argv[1:] and (OUT / "summary.json").exists():  # read again only the lists whose reads differed
        redo = {s["doc"] for s in json.loads((OUT / "summary.json").read_text()) if not s["reads_agree"]}
    redo |= {a[4:] for a in sys.argv[1:] if a.startswith("doc=")}  # or named lists: doc=tn_2026_...
    for o in sorted(found, key=lambda o: o["file"][4:8] + o["file"][2:4] + o["file"][0:2]):
        if not o["round"]:
            continue
        _id = f"tn_{o['year']}_{o['round']}_{o['quota']}_{o['stage']}_{o['file'][:8]}"
        path = OUT / f"{_id}.jsonl.gz"
        if path.exists() and not again and _id not in redo:
            continue
        try:
            data, src = fetch(o)
        except (requests.RequestException, RuntimeError) as e:
            print(_id, "NOT FETCHED", str(e)[:80], flush=True)  # tried again on the next run
            continue
        keep(d, _id, {"name": o["title"], "url": src}, "result", o["year"], "Tamil Nadu", data)
        doc = pymupdf.open(stream=data)
        kind = layout(doc)
        a, b = read(doc, kind, "a"), read(doc, kind, "b")
        # every field the results use must agree; the college held before the round (shown, never used for a cutoff)
        # is compared and counted apart: in some 2024 lists its long name overlaps the new college's on the same line
        use = lambda r: {k: v for k, v in r.items() if k != "from_college"}  # noqa: E731
        same = [use(x) for x in a] == [use(y) for y in b]
        diff = [(x, y) for x, y in zip(a, b) if use(x) != use(y)][:10]
        from_diff = sum(1 for x, y in zip(a, b) if x["from_college"] != y["from_college"])
        with gzip.open(path, "wt") as f:
            for r in a:
                f.write(json.dumps(r) + "\n")
        s = {"doc": _id, **{k: o[k] for k in ("year", "round", "quota", "stage", "date", "title", "file")}, "src": src,
             "layout": kind, "pages": len(doc), "rows": len(a), "rows_b": len(b), "reads_agree": same and len(a) > 0, "diff": diff,
             "from_college_differs": from_diff}
        summary.append(s)
        print(_id, "layout", kind, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER {len(diff)} (b {len(b)})", flush=True)
        save(summary)  # after every list: a stopped run loses nothing


def save(summary):
    old = json.loads((OUT / "summary.json").read_text()) if (OUT / "summary.json").exists() else []
    seen = {s["doc"] for s in summary}
    (OUT / "summary.json").write_text(json.dumps([s for s in old if s["doc"] not in seen] + summary, indent=1))


if __name__ == "__main__":
    main()
