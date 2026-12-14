"""Phase 1.2 pocket 13: Bihar (BCECE Board, UGMAC) MBBS/BDS seat allotment results 2024-2026, read two ways.

Sources (bceceboard.bihar.gov.in, as its home page / NoticeBoard pages link them; list in LISTS below):
  2024: "Round wise allotted candidates list of UGMAC-2024" (pdf_Web/FINAL_ALT_UGMAC2024.pdf): five lists one after the
        other - Revised First Round, Second, Third, Stray Vacancy, Special Stray Vacancy - each with its own heading.
        The original First Round list (UGMAC2024_FALTM.pdf) is read too and kept as superseded by the revised one.
  2025: First, Second, Revised Third, Stray Vacancy, Revised Special Stray Vacancy round results (pdf_Result/).
  2026: Round 1-3, Stray Vacancy, Special Stray Vacancy round results (pdf_Result/). Special Stray Vacancy Round-2 was
        still running when read (notice Adv. BCECEB(UGMAC)-2026/21 dated 08.12.2026).
  Third look: the Board's own "Opening and Closing Rank" tables for 2026 R1-R5 (pdf_Web/UGMAC26_OCR_R*.pdf).
Table: UGMAC ID | NEET ROLL | NEET APL | NEET AIR | NEET SCORE | NAME | GENDER | CATEGORY | NEET CAT | UR RANK | CAT RANK |
RCG RANK | DQ RANK | INSTITUTE | COURSE | ALLOTTED CAT | SEAT TYPE | REMARK | STATUS (some lists leave out roll, score,
NEET CAT or STATUS; the order moves a little year to year). Ranks after Round 1 carry the round's merit list number
("3.UR- 91"): Bihar draws a fresh state merit list for each round, so state ranks are only comparable inside one round;
NEET AIR is the same everywhere. IDs, roll and application numbers and names are read past and never stored.
Placing cells: digits under NEET AIR / SCORE by the header; GENDER, CATEGORY, NEET CAT codes under their header;
rank cells by their own labels (UR-, BC-, EBC-, EWS-, SC-, ST-, RCG-, DQ-); institute = the words between the rank columns
and the course column, course = M.B.B.S. / B.D.S. / B.V.Sc. & A.H., then the allotted category, "<GENERAL|FEMALE> SEAT",
the remark, and the status beyond the remark column. A row is the band around its UGMAC ID line (wrapped cells sit
above and below it).
Read A: PyMuPDF's characters (rawdict) joined into words at spaces. Read B: its single words. They must agree row for row.

Run: python3 br.py [again] [doc=<id>]   (rows in data/br/, summary in data/br/summary.json)
"""
import gzip
import json
import re
import sys
from pathlib import Path

import pymupdf
import requests
import urllib3

urllib3.disable_warnings()
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "br"
CACHE = OUT / "pdf"  # the official PDFs as fetched (also kept in object storage by keep())
B = "https://bceceboard.bihar.gov.in/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
# (id, year, round, title as linked, path); round None = the file holds several rounds, each with its own heading
LISTS = [
    ("br_2024_ALL", 2024, None, "Round wise allotted candidates list of UGMAC-2024", "pdf_Web/FINAL_ALT_UGMAC2024.pdf"),
    ("br_2024_R1_ORIG", 2024, "R1-ORIG", "First Round Allotted Candidate List of UGMAC-2024", "pdf_Web/UGMAC2024_FALTM.pdf"),
    ("br_2025_R1", 2025, "R1", "First Round Seat Allotment Result of UGMAC-2025", "pdf_Result/UGMAC25_FALT.pdf"),
    ("br_2025_R2", 2025, "R2", "Second Round Seat Allotment Result of UGMAC-2025", "pdf_Result/UGMAC25_SALT.pdf"),
    ("br_2025_R3", 2025, "R3", "Revised Third Round Seat Allotment Result of UGMAC-2025", "pdf_Result/REV_UGMAC25_TALT.pdf"),
    ("br_2025_STRAY", 2025, "STRAY", "Stray Vacancy Round Seat Allotment Result of UGMAC-2025", "pdf_Result/UGMAC25_SVR_ALT.pdf"),
    ("br_2025_SSTRAY", 2025, "SSTRAY", "Revised Special Stray Vacancy Round Seat Allotment Result of UGMAC-2025",
     "pdf_Result/REV_UGMAC25_ALT_R5.pdf"),
    ("br_2026_R1", 2026, "R1", "First Round Seat Allotment Result of UGMAC-2026", "pdf_Result/UGMAC26_ALT_R1.pdf"),
    ("br_2026_R2", 2026, "R2", "Round-2 Seat Allotment Result of UGMAC-2026", "pdf_Result/UGMAC26_ALT_R2.pdf"),
    ("br_2026_R3", 2026, "R3", "Seat Allotment Result of UGMAC-2026 Round-3", "pdf_Result/UGMAC26_ALT_R3.pdf"),
    ("br_2026_STRAY", 2026, "STRAY", "Stray Vacancy Round Seat Allotment Result of UGMAC-2026", "pdf_Result/UGMAC26_ALT_R4.pdf"),
    ("br_2026_SSTRAY", 2026, "SSTRAY", "Special Stray Vacancy Round Seat Allotment Result of UGMAC-2026",
     "pdf_Result/UGMAC26_ALT_R5.pdf"),
]
OCR = [(f"br_2026_OCR_{r}", 2026, r, t, f"pdf_Web/UGMAC26_OCR_R{n}.pdf") for n, r, t in (
    (1, "R1", "First Round Opening and Closing Rank of UGMAC-2026"),
    (2, "R2", "Round-2 Opening and Closing Rank of UGMAC-2026"),
    (3, "R3", "Opening and Closing Rank of UGMAC-2026 Round-3"),
    (4, "STRAY", "Stray Vacancy Round Opening and Closing Rank of UGMAC-2026"),
    (5, "SSTRAY", "Special Stray Vacancy Round Opening and Closing Rank of UGMAC-2026"))]
HEADS = (  # header phrase (words) -> field; longest first where they share a start
    (("UGMAC", "ID"), "id"), (("UMGAC", "ID"), "id"), (("ROUND",), "rno"), (("NEET", "ROLL"), "roll"),
    (("NEET", "APL"), "apl"), (("NEE", "APL"), "apl"),
    (("NEET", "AIR"), "air"), (("NEET", "SCORE"), "score"), (("NEET", "MARKS"), "score"), (("NEET_SCORE",), "score"),
    (("NEET", "CAT"), "ncat"), (("UR", "RANK"), "ur"), (("CAT", "RANK"), "crank"), (("RCG", "RANK"), "rcg"),
    (("DQ", "RANK"), "dq"), (("ALLOTTED", "CATEGORY"), "acat"), (("ALLOTTED", "CAT"), "acat"),
    (("ALLOTTED", "REMARK"), "remark"), (("SEAT", "TYPE"), "stype"), (("ALLOT", "STATUS"), "status"),
    (("NAME",), "name"), (("GENDER",), "sex"), (("SEX",), "sex"), (("CATEGORY",), "cat"), (("CAT",), "cat"),
    (("INSTITUTE",), "inst"), (("COURSE",), "course"), (("REMARK",), "remark"), (("REMARKS",), "remark"),
    (("STATUS",), "status"))
VOCAB = {w for words_, _ in HEADS for w in words_} | {"TYPE"}
STATUS = {"Retained", "Upgraded", "New", "NEW", "Allotment"}
RANK = re.compile(r"^(?:(\d)\.)?(UR|BC|EBC|EWS|SC|ST|RCG|DQ)-(\d*)$")
COURSE = re.compile(r"^(M\.B\.B\.S\.|B\.D\.S\.|B\.V\.Sc\.|B\.F\.Sc\.|&|A\.H\.)$")
ROUND_OF = ((r"SPECIAL\s+STRAY", "SSTRAY"), (r"STRAY", "STRAY"), (r"THIRD", "R3"), (r"SECOND", "R2"), (r"FIRST", "R1"))
FIELDS = ("round", "list", "air", "score", "sex", "cat", "ncat", "ranks", "inst", "course", "acat", "stype", "remark",
          "status")


def header(words):
    """{field: (x0, x1)} from the page's column heading, and the heading's lower edge. The heading is the band holding
    INSTITUTE; stacked words (ALLOTTED over CATEGORY) are read top first."""
    ins = next((w for w in words if w[4] == "INSTITUTE"), None)
    if not ins:
        return None, None
    yc = (ins[1] + ins[3]) / 2
    # the heading's words share INSTITUTE's line or stack on it (ALLOTTED over CATEGORY, up to 6.5 pt off); a first row
    # just below shares none of them, but its "SEAT" is a heading word too: words on an ID's line are the row's
    rows = [(w[1] + w[3]) / 2 for w in words if re.fullmatch(r"\d{10,13}", w[4])]
    band = [w for w in words if abs((w[1] + w[3]) / 2 - yc) <= 6.5 and w[4] in VOCAB
            and all(abs((w[1] + w[3]) / 2 - y) > 2 for y in rows)]
    band.sort(key=lambda w: (round((w[0] + w[2]) / 8), w[1]))
    out, i, bottom = {}, 0, ins[3]
    while i < len(band):
        for words_, name in HEADS:
            n = len(words_)
            if tuple(w[4] for w in band[i:i + n]) == words_:
                out.setdefault(name, (min(w[0] for w in band[i:i + n]), max(w[2] for w in band[i:i + n])))
                bottom = max([bottom] + [w[3] for w in band[i:i + n]])  # only words that made a heading
                i += n
                break
        else:
            i += 1
    return out, bottom


def round_of(words, top):
    t = " ".join(w[4] for w in sorted(words, key=lambda w: w[0]) if w[3] <= top + 1).upper()
    return next((r for pat, r in ROUND_OF if re.search(pat, t)), None)


def overlaps(w, span, pad=6):
    return w[0] < span[1] + pad and w[2] > span[0] - pad


def parse_row(ws, h):
    """One row's words -> fields, or (row, problem)."""
    r = {"air": None, "score": None, "sex": "", "cat": "", "ncat": "", "ranks": {}, "list": None, "inst": "",
         "course": "", "acat": "", "stype": "", "remark": "", "status": ""}
    lines = {}
    for w in ws:
        lines.setdefault(round(w[1]), []).append(w)
    rest = []
    for y in sorted(lines):  # rank cells: "UR-" then its number, or "UR-11974"
        ln = sorted(lines[y], key=lambda w: w[0])
        i = 0
        while i < len(ln):
            m = RANK.match(ln[i][4])
            if m and ln[i][2] < h["inst"][0]:
                num = m.group(3)
                if not num and i + 1 < len(ln) and ln[i + 1][4].isdigit():
                    num, i = ln[i + 1][4], i + 1
                r["ranks"][m.group(2)] = int(num) if num else None
                if m.group(1):
                    r["list"] = int(m.group(1))
            else:
                rest.append(ln[i])
            i += 1
    ur0 = h["ur"][0]
    left = [w for w in rest if w[2] <= ur0 + 2]
    right = [w for w in rest if w[2] > ur0 + 2]
    for w in left:
        t = w[4]
        if re.fullmatch(r"\d{9,}", t):
            continue  # IDs, roll and application numbers
        if t.isdigit():  # NEET AIR, NEET score, or (2024's first list) the round number, which is not kept
            f = min((f for f in ("air", "score", "rno") if f in h), key=lambda f: abs((w[0] + w[2]) / 2 - sum(h[f]) / 2))
            if f == "rno":
                continue
            if r[f] is not None:
                return r, f"two numbers for {f}"
            r[f] = int(t)
            continue
        f = min((f for f in ("sex", "cat", "ncat") if f in h and overlaps(w, h[f])),
                key=lambda f: abs((w[0] + w[2]) / 2 - sum(h[f]) / 2), default=None)
        if f:
            r[f] = (r[f] + " " + t).strip()
        # else: the candidate's name, not kept
    course_ws = [w for w in right if COURSE.match(w[4]) and w[0] > h["inst"][0] - 80]
    main = [w for w in course_ws if w[4] in ("M.B.B.S.", "B.D.S.", "B.V.Sc.", "B.F.Sc.")]
    if not main and not any(re.search(r"M\.?B\.?B\.?S|B\.?D\.?S", w[4]) for w in ws):
        r["course"] = "other"  # e.g. "B.SC IN POULTRY PRODUCTION": not MBBS/BDS, not kept
        return r, None
    if len(main) != 1:
        return r, "course"
    c0 = main[0]
    cws = [w for w in course_ws if abs(w[1] - c0[1]) < 3 and w[0] >= c0[0] - 1 and w[0] < c0[2] + 40]
    c1 = max(w[2] for w in cws)
    r["course"] = " ".join(w[4] for w in sorted(cws, key=lambda w: w[0]))
    seat = [w for w in right if w[4] == "SEAT" and abs(w[1] - c0[1]) < 3]
    if len(seat) != 1:
        return r, "seat type"
    s1 = seat[0]
    kind = [w for w in right if abs(w[1] - c0[1]) < 3 and w[2] <= s1[0] + 1 and w[0] > c1]
    if not kind:
        return r, "seat type"
    k = max(kind, key=lambda w: w[0])
    r["stype"] = k[4] + " SEAT"
    stat0 = h["remark"][0] if "status" in h else 1e9
    take = lambda cond: " ".join(w[4] for w in sorted((w for w in right if cond(w)), key=lambda w: (round(w[1]), w[0])))
    status = lambda w: w[4] in STATUS and w[0] > stat0  # "Retained", "Upgraded", "New Allotment" (the remark says "upgraded")
    r["inst"] = take(lambda w: w[2] < c0[0] - 1)
    r["acat"] = take(lambda w: w[0] > c1 and w[2] < k[0] - 1)
    r["remark"] = take(lambda w: w[0] > s1[2] and not status(w))
    r["status"] = take(status)
    used = {id(w) for w in cws} | {id(s1), id(k)}
    for w in right:  # every word on the right has a place
        if id(w) not in used and not (w[2] < c0[0] - 1 or (w[0] > c1 and w[2] < k[0] - 1) or w[0] > s1[2]):
            return r, f"stray word {w[4]!r}"
    return r, None


def read(doc, words_of, fixed_round):
    rows, odd, h, rnd = [], [], None, fixed_round
    for pno, p in enumerate(doc):
        words = words_of(p)
        hh, top = header(words)
        if not hh:
            continue
        h = hh
        if fixed_round is None:
            rnd = round_of(words, top - 12) or rnd
        idx = h["id"]
        # a row's cells end on its UGMAC ID line; a wrapped cell's extra lines sit above it (bottom-aligned), so a row
        # runs from the line below the previous ID line down to its own ID line
        anchors = sorted({round(w[3], 1) for w in words if w[3] > top and re.fullmatch(r"\d{10,13}", w[4])
                          and w[0] < idx[1] + 4})
        ids = [w for w in words if re.fullmatch(r"\d{10,13}", w[4]) and w[0] < idx[1] + 4]
        if len(ids) != len(anchors):  # every UGMAC ID on the page is one row
            odd.append((pno + 1, f"{len(ids)} IDs, {len(anchors)} rows", ""))
        below = [w for w in words if anchors and w[3] > anchors[-1] + 1.5]
        if below:
            odd.append((pno + 1, "words below the last row", " ".join(w[4] for w in below)[:120]))
        for i, y in enumerate(anchors):
            y0 = top if i == 0 else anchors[i - 1] + 1.5
            ws = [w for w in words if y0 < w[3] <= y + 1.5 and w[3] > top + 1]
            r, bad = parse_row(ws, h)
            r["round"] = rnd
            r["page"] = pno + 1
            rows.append(r)
            if bad:
                odd.append((pno + 1, bad, " ".join(w[4] for w in ws if not re.fullmatch(r"\d{9,}", w[4]))[:120]))
    return rows, odd


def words_a(p):
    """Read A: each text line's own characters (rawdict), cut into words at spaces."""
    out = []
    for b in p.get_text("rawdict")["blocks"]:
        for ln in b.get("lines", []):
            cur = []
            for c in (c for s in ln["spans"] for c in s["chars"]):
                if c["c"].isspace():
                    if cur:
                        out.append(word(cur))
                    cur = []
                else:
                    cur.append(c)
            if cur:
                out.append(word(cur))
    return out


def word(cs):
    return (min(c["bbox"][0] for c in cs), min(c["bbox"][1] for c in cs), max(c["bbox"][2] for c in cs),
            max(c["bbox"][3] for c in cs), "".join(c["c"] for c in cs))


def words_b(p):
    return [tuple(w[:5]) for w in p.get_text("words")]


def fetch(path):
    f = CACHE / path.rsplit("/", 1)[1]
    if f.exists():
        return f.read_bytes()
    data = S.get(B + path, timeout=180, verify=False).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def norm(r):
    """Rounded positions can differ by a hair between the reads; compare what is kept."""
    return {k: r[k] for k in FIELDS} | {"page": r["page"]}


def main():
    d = db()
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    OUT.mkdir(parents=True, exist_ok=True)
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    for _id, year, rnd, title, path in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = fetch(path)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        keep(d, _id, {"name": title, "url": B + path}, "result", year, "Bihar", data)
        doc = pymupdf.open(stream=data)
        a, odd_a = read(doc, words_a, rnd)
        b, odd_b = read(doc, words_b, rnd)
        na, nb = [norm(x) for x in a], [norm(x) for x in b]
        same = na == nb and len(na) > 0 and not odd_a and not odd_b
        ug = [x for x in na if x["course"] in ("M.B.B.S.", "B.D.S.")]
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in ug:
                f.write(json.dumps(row) + "\n")
        rounds = sorted({x["round"] or "?" for x in na})
        s = {"doc": _id, "year": year, "title": title, "url": B + path, "pages": len(doc), "rows": len(na),
             "rows_b": len(nb), "mbbs_bds": len(ug), "rounds": rounds, "reads_agree": same,
             "odd_a": odd_a[:10], "odd_b": odd_b[:10], "n_odd": [len(odd_a), len(odd_b)],
             "diff": [(x, y) for x, y in zip(na, nb) if x != y][:10]}
        summary = [x for x in summary if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(na), "rows", len(ug), "MBBS/BDS", rounds,
              "agree" if same else f"DIFFER (b {len(nb)}, odd {len(odd_a)}/{len(odd_b)})", flush=True)
    for _id, year, rnd, title, path in OCR:
        data = fetch(path)
        if data[:4] == b"%PDF":
            keep(d, _id, {"name": title, "url": B + path}, "closing-ranks", year, "Bihar", data)


if __name__ == "__main__":
    main()
