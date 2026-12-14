"""Phase 1.2 pocket 7g: Gujarat (ACPUGMEC) 2026 MBBS/BDS merit-wise allotment lists, Rounds 1-4.

ACPUGMEC's own file host (medadmgujarat.ncode.in) does not answer from outside India (this server, the Internet
Archive and Claude's fetcher all fail), so the official files are taken from a public mirror that keeps them unchanged:
exampath.in/downloads/gujarat/ (the PDFs are ACPUGMEC's Crystal Reports originals: "Provisional Meritwise Allotment
List - Round - 0n"). Marked source "official file, unofficial host" (owner's rule of 14 Dec 2026).

Columns (by the heading's x positions): SR | student name (read past, never stored) | merit no. | category | category
merit | NEET score | admission category | college code ("AMED-GQ": college + quota GQ / MQ / NQ) | AIQ rank | user id
(read past) | admission round.
Read A: PyMuPDF words; read B: pdfplumber words; both cut into cells by the same column bounds. They must agree.

Run: python3 gj.py [again]   (rows in data/gj/, summary in data/gj/summary.json)
"""
import gzip
import json
import re
import sys
from collections import Counter
from pathlib import Path

import pdfplumber
import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "gj"
MIRROR = OUT / "mirror"
BASE = "https://exampath.in/assets/downloads/neet-ug/2026/state/gujarat/"
LISTS = [(f"gj_2026_R{n}", 2026, f"R{n}", f"allotment-2026-r{n}.pdf") for n in (1, 2, 3, 4)]
# Round 5 (special stray vacancy round): not on exampath; ACPUGMEC's Crystal Reports original as kept by omeducare.in
# (its Round 3 copy, 1791619787.pdf, is byte for byte exampath's Round 3: the host keeps the files unchanged)
OM = "https://omeducare.in/UG/images/"
LISTS += [("gj_2026_R5", 2026, "R5", "om:1794211789.pdf")]
# 2024-25: ACPUGMEC's own Crystal Reports files (host medadmgujarat.ncode.in unreachable, no Internet Archive copy) as kept,
# unchanged, by frenzet.com's uploads (found 14 Dec 2026); Rounds 4-6 (stray rounds) and Round 2's institute-wise file
# not found there. R1-INST: Round 1's institute-wise file, a second document of the same allotments (checked against
# the merit-wise Round 1, not used for cut-offs).
FZ = "https://frenzet.com/wp-content/uploads/2024/"
OFFICIAL24 = "https://medadmgujarat.ncode.in/web/UG2024/"
LISTS24 = [("gj_2024_R1", 2024, "R1", "08/r1_merit_wiseadm.pdf"), ("gj_2024_R2", 2024, "R2", "09/r2_merit_wiseadm.pdf"),
           ("gj_2024_R3", 2024, "R3", "10/r3_instwiseadm.pdf"), ("gj_2024_R1_INST", 2024, "R1-INST", "08/r1_instwiseadm.pdf")]
# institute-wise lists: the college is a heading line (code at the left margin + name); each row's cells by x
ICOLS = [("merit", 228, 268), ("cat", 268, 300), ("score", 320, 360), ("adm_cat", 360, 395), ("seat", 395, 425),
         ("round", 425, 455), ("aiq", 455, 505)]
# column bounds (x0 of a word), from the heading line of every list
COLS = [("merit", 228, 268), ("cat", 268, 300), ("score", 315, 341), ("adm_cat", 341, 372), ("college", 372, 440),
        ("aiq", 440, 520), ("user", 520, 555), ("round", 555, 600)]


def read(words_of, n_pages):
    """words_of(pno) -> [(x0, y0, text)]. One candidate = the line holding a college code; its SR is the number at the left
    margin within 3 points above or below."""
    rows, odd = [], []
    for pno in range(n_pages):
        ws = sorted(words_of(pno), key=lambda w: (w[1], w[0]))
        lines, cur, y0 = {}, None, None
        for x, y, t in ws:  # one line = words within 2.5 points of the line's first word (the SR sits 1 point lower)
            if y0 is None or y - y0 > 2.5:
                y0 = y
                cur = lines.setdefault(round(y, 1), [])
            cur.append((x, t))
        for y, ln in sorted(lines.items()):
            cells = {k: [] for k, _, _ in COLS}
            sr = [t for x, t in ln if x < 40 and t.isdigit()]
            for x, t in sorted(ln):
                glued = re.fullmatch(r"[A-Za-z.'()-]+?(\d+(?:\.\d+)?)", t)
                if glued and x < 268:  # pdfplumber joins a name's last word to the merit number ("SHUKLA1077")
                    cells["merit"].append(glued.group(1))
                    continue
                if 180 <= x < 228 and re.fullmatch(r"\d+(\.\d+)?", t):  # a long merit number starts left of its column
                    cells["merit"].append(t)
                    continue
                for k, a, b in COLS:
                    if a <= x < b:
                        cells[k].append(t)
            if not cells["college"] or not cells["aiq"] or not cells["aiq"][0].isdigit():
                continue
            r = {k: " ".join(v) for k, v in cells.items() if k != "user"}
            r["aiq"], r["nri_merit"] = cells["aiq"][0], " ".join(cells["aiq"][1:])  # NRI seats print "53395 NRI-1"
            r["sr"], r["page"] = (int(sr[0]) if len(sr) == 1 else None), pno + 1
            if r["sr"] is None:
                odd.append(f"page {pno + 1} y{y}: serial {sr} {r}")
            rows.append(r)
    return rows, odd


def lines_of(words):
    """[(y, [(x, text)])]: one line = words within 2.5 points of the line's first word (the SR sits 1 point lower)."""
    lines, cur, y0 = {}, None, None
    for x, y, t in sorted(words, key=lambda w: (w[1], w[0])):
        if y0 is None or y - y0 > 2.5:
            y0 = y
            cur = lines.setdefault(round(y, 1), [])
        cur.append((x, t))
    return sorted(lines.items())


def read_inst(words_of, n_pages):
    """Institute-wise list -> rows, odd, summary. Each college's block ends with ACPUGMEC's own count table (seat type
    rows GQ / MQ / NQ x allotted-category columns OP SC ST SE EW MQ ...): summary {(code, seat, cat): n}."""
    rows, odd, summ, code, head = [], [], {}, None, None
    for pno in range(n_pages):
        for y, ln in lines_of(words_of(pno)):
            ln = sorted(ln)
            texts = [t for _, t in ln]
            if ln[0][0] < 21 and re.fullmatch(r"[A-Z]{2,10}", ln[0][1]) and len(ln) > 1 and not any(t.isdigit() for t in texts):
                code, head = ln[0][1], None  # the college heading (repeated on every page of its block)
                continue
            body = [t for x, t in ln if not (x < 60 and t == code)]  # the count table's heading (the code sits beside it)
            if "OP" in body and "SC" in body and all(re.fullmatch(r"[A-Z]{2,8}|Total", t) for t in body):
                head = [(x, t) for x, t in ln if x >= 60]  # OP OPPH SC SCPH ... EWPH Total
                continue
            if head and ln[0][0] < 40 and ln[0][1] in ("GQ", "MQ", "NQ", "LQ"):
                for x, t in ln[1:]:
                    if t.isdigit():  # counts print right-aligned under their heading: the last heading starting left of it
                        col = max((h for h in head if h[0] <= x + 5), default=None)
                        if col and col[1] != "Total":
                            summ[(code, ln[0][1], col[1])] = summ.get((code, ln[0][1], col[1]), 0) + int(t)
                continue
            cells = {k: [] for k, _, _ in ICOLS}
            sr = [t for x, t in ln if x < 40 and t.isdigit()]
            for x, t in ln:
                for k, a, b in ICOLS:
                    if a <= x < b:
                        cells[k].append(t)
            if not (cells["seat"] and cells["seat"][0] in ("GQ", "MQ", "NQ", "LQ", "PH") and cells["aiq"] and cells["aiq"][0].isdigit()):
                continue
            r = {k: " ".join(v) for k, v in cells.items() if k != "seat"}
            # "PH" (seat type of the PwD seats): the merit-wise lists and the count table hold them under GQ (category ..PH)
            r["college"] = f"{code}-{'GQ' if cells['seat'][0] == 'PH' else cells['seat'][0]}"
            r["seat_printed"] = cells["seat"][0]
            r["aiq"], r["nri_merit"] = cells["aiq"][0], " ".join(cells["aiq"][1:])
            r["sr"], r["page"] = (int(sr[0]) if len(sr) == 1 else None), pno + 1
            if r["sr"] is None or not code:
                odd.append(f"page {pno + 1} y{y}: serial {sr} college {code} {r}")
            rows.append(r)
    return rows, odd, summ


def checks_inst(rows, summ):
    """Serials 1..n within each college block (a block may restart at 1: NHL's two blocks); every college's rows per
    seat type and allotted category = its count table."""
    out, n, last = [], 0, None
    for r in rows:
        c = r["college"].split("-")[0]
        n = 1 if (c != last or r["sr"] == 1) else n + 1
        if r["sr"] != n:
            out.append(f"serial {r['sr']} in {c}, expected {n}")
            break
        last = c
    got = Counter((r["college"].split("-")[0], r["college"].split("-")[1], r["adm_cat"]) for r in rows)
    diff = {k: (got.get(k, 0), summ.get(k, 0)) for k in set(got) | {k for k, v in summ.items() if v}}
    diff = {k: v for k, v in diff.items() if v[0] != v[1]}
    if diff:
        out.append(f"{len(diff)} college / seat / category counts differ from the college's own count table: {sorted(diff.items())[:3]}")
    if not summ:
        out.append("no count tables read")
    return out


def checks(rows):
    out = []
    if [r["sr"] for r in rows] != list(range(1, len(rows) + 1)):
        out.append("serials not 1..n")
    if any(not r["aiq"].isdigit() or not r["score"].isdigit() for r in rows):
        out.append("a rank or score not a number")
    return out


def main():
    d = db()
    again = "again" in sys.argv[1:]
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    for _id, year, rnd, name in LISTS + LISTS24:
        if _id in done and not again and _id not in sys.argv[1:]:
            continue
        inst = name.endswith("instwiseadm.pdf")
        if name.startswith("om:"):
            f, url = MIRROR / f"om_{name[3:]}", OM + name[3:]
            meta = {"name": f"ACPUGMEC: Provisional Meritwise Allotment List, Round {rnd[1:]}, 2026-27 (official file from the omeducare.in copy)",
                    "url": url, "via": "omeducare.in copy (ACPUGMEC's host medadmgujarat.ncode.in unreachable)"}
        elif year == 2026:
            f, url = MIRROR / f"ep_{name}", BASE + name
            meta = {"name": f"ACPUGMEC: Provisional Meritwise Allotment List, Round {rnd[1:]}, 2026-27 (official file from the exampath.in mirror)",
                    "url": url, "via": "exampath.in mirror (ACPUGMEC's host medadmgujarat.ncode.in unreachable)"}
        else:
            base = name.split("/")[1]
            f, url = MIRROR / f"fz_{base}", FZ + name
            meta = {"name": f"ACPUGMEC: {'Institute' if inst else 'Merit'}wise Allotment List, Round {rnd[1]}, 2024-25 (official file, "
                            f"frenzet.com copy)", "url": url, "official_url": f"{OFFICIAL24}R{rnd[1]}/{base}",
                    "via": "frenzet.com uploads (ACPUGMEC's host medadmgujarat.ncode.in unreachable, no Internet Archive copy)"}
        data = f.read_bytes()
        keep(d, _id, meta, "result", year, "Gujarat", data)
        doc = pymupdf.open(stream=data)
        wa = lambda i: [(w[0], w[1], w[4]) for w in doc[i].get_text("words")]  # noqa: E731
        with pdfplumber.open(f) as pl:
            wb = lambda i: [(w["x0"], w["top"], w["text"]) for w in pl.pages[i].extract_words(**({"x_tolerance": 1.5} if inst else {}))]  # noqa: E731
            # (institute-wise: at pdfplumber's default 3 pt "EWPH" and the seat type "PH" beside it read as one word)
            if inst:
                (a, odd_a, sa), (b, odd_b, sb) = read_inst(wa, len(doc)), read_inst(wb, len(pl.pages))
            else:
                (a, odd_a), (b, odd_b) = read(wa, len(doc)), read(wb, len(pl.pages))
        # Compared: every field the build uses. Merit and category-merit numbers overlap long names in the PDF itself
        # (pdfplumber reads "SHASHIKANTBHA1I801.5", PyMuPDF drops the first digit of "1016.5"): kept from read A, not compared.
        def used(rows):
            return [{k: (r[k].split()[0].split("-")[0] if k == "cat" and r[k] else r[k]) for k in ("sr", "cat", "score", "adm_cat", "college", "aiq",
                                                                                   "nri_merit", "round", "page")} for r in rows]
        same = used(a) == used(b) and len(a) > 0 and not odd_a and not odd_b and (not inst or sa == sb)
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as g:
            for row in a:
                g.write(json.dumps(dict(row, round_of_list=rnd)) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "url": url, "pages": len(doc), "rows": len(a), "rows_b": len(b),
             "reads_agree": same, "compared": "all fields used (merit numbers not: text overlap in the PDF)",
             "checks": checks_inst(a, sa) if inst else checks(a), "kind": "institute-wise" if inst else "merit-wise",
             "odd_a": odd_a[:10], "odd_b": odd_b[:10], "diff": [(x, y) for x, y in zip(used(a), used(b)) if x != y][:5]}
        summary = [x for x in (json.loads(sf.read_text()) if sf.exists() else []) if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})", s["checks"], flush=True)


if __name__ == "__main__":
    main()
