# T1 iteration 113/114 (P128): independent second reader for TN allotment PDFs via poppler `pdftotext -bbox` word coordinates (iter114: keeps tie-rank suffix as printed).
# Columns are located from each page's own header row. Only aggregates are kept (no names / application numbers).
# Usage: python3 tools_t1_iter113_tncheck.py  -> /tmp/t1p128/agg_<key>.json and a comparison against the served API.
import html
import json
import os
import re
import subprocess
import sys
from collections import defaultdict

D, OUT = "/tmp/p128", "/tmp/t1p128"
os.makedirs(OUT, exist_ok=True)
FILES = {"GQ-R2": ("24092025032122.pdf", "GQ", "R2"), "GQ-R3": ("03112025085045.pdf", "GQ", "R3"), "G75-R2": ("24092025032550.pdf", "G75", "R2"),
         "MQ-R1": ("18082025015708.pdf", "MQ", "R1"), "MQ-R2": ("24092025031752.pdf", "MQ", "R2"), "MQ-S": ("17112025002649.pdf", "MQ", "STRAY")}
COMM = {"OC", "BC", "BCM", "MBC&DNC", "SC", "SCA", "ST"}
SEAT = re.compile(r"^(?:([A-Z0-9]+)_)?(MBBS|BDS)$")
W = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</word>')
STATUS = {"Retained", "Upgraded", "Allotted", "Fresh", "Not", "Joined", "Reported", "Discontinued", "New"}


def RK(r):
    m = re.match(r'^(\d+)([A-Z]?)$', r)
    return (int(m[1]), m[2])


def pages(fn, n):
    for a in range(1, n + 1, 40):
        b = min(n, a + 39)
        x = subprocess.run(["pdftotext", "-bbox", "-f", str(a), "-l", str(b), f"{D}/TN_{fn}", "-"], capture_output=True, text=True).stdout
        for p in x.split("<page ")[1:]:
            yield [(float(m[0]), float(m[1]), float(m[2]), html.unescape(m[4])) for m in W.findall(p)]


def lines(ws):
    out = []
    for w in sorted(ws, key=lambda w: (w[1], w[0])):
        if out and abs(out[-1][0] - w[1]) < 2.5:
            out[-1][1].append(w)
        else:
            out.append([w[1], [w]])
    return [sorted(l[1]) for l in out]


def run(key):
    fn, grp, rnd = FILES[key]
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", f"{D}/TN_{fn}"], capture_output=True, text=True).stdout)[1])
    agg, cats, bad, nrows, hdrs, suff = {}, defaultdict(int), 0, 0, set(), defaultdict(int)
    for ws in pages(fn, n):
        L = lines(ws)
        hi = next((i for i, l in enumerate(L) if l[0][3] == "SNO" and any(w[3] == "GRANK" for w in l)), None)
        if hi is None:
            continue
        H = L[hi]
        hdrs.add(" ".join(w[3] for w in H))
        hx = {w[3].upper(): w[0] for w in H}
        al = [w[0] for w in H if w[3].upper() == "ALLOTTED"]
        to_h = al[-1]
        from_h = al[0] if len(al) == 2 else None
        cat_h = hx.get("CATEGORY")
        st_h = hx.get("STATUS")
        body = L[hi + 1:]
        starts = [i for i, l in enumerate(body) if len(l) > 2 and l[0][3].isdigit() and re.match(r'^\d+[A-Z]?$', l[1][3]) and l[0][0] < 60]
        for j, i in enumerate(starts):
            row = body[i]
            cont = body[i + 1: starts[j + 1] if j + 1 < len(starts) else len(body)]
            cont = [l for l in cont if not (l[0][3].startswith("Page-"))]
            grank = row[1][3]  # kept as printed (tie ranks like 701A); ordered by (number, suffix)
            suff[row[1][3][-1:].isalpha()] += 1
            seats = [(k, w) for k, w in enumerate(row) if SEAT.match(w[3])]
            k0 = seats[0][0] if seats else 0  # T.MARK sits right before the first seat cell (FROM or TO)
            if from_h is not None:
                seats = [s for s in seats if s[1][0] > (from_h + to_h) / 2 - 10]
            if len(seats) != 1:
                bad += 1
                continue
            k, tw = seats[0]
            m = SEAT.match(tw[3])
            prefix, course = m[1] or "", m[2]
            comm = ""
            if "COMMUNITY" in hx:
                comm = row[k0 - 2][3] if k0 >= 2 and row[k0 - 1][3].isdigit() else "?"
            # college: words starting at the TO token's x on continuation lines, contiguous run
            parts = []
            for l in cont:
                run_ = []
                for w in l:
                    if not run_ and abs(w[0] - tw[0]) <= 4:
                        run_.append(w)
                    elif run_ and w[0] - run_[-1][2] < 12:
                        run_.append(w)
                    elif run_:
                        break
                if run_:
                    parts.append(" ".join(w[3] for w in run_))
            college = " ".join(parts)
            # category: words right of the TO block, left of STATUS, not status words
            cw = []
            if cat_h is not None:
                lo = cat_h - 30
                hi_ = (st_h - 2) if st_h else 10 ** 6
                for l in [row] + cont:
                    for w in l:
                        if lo <= w[0] < hi_ and w[3] not in STATUS and w not in tw and not SEAT.match(w[3]):
                            if parts and w[3] in college.split() and w[0] < cat_h - 30:
                                continue
                            cw.append(w)
            cw = [w for w in cw if w[0] >= lo and not any(abs(w[0] - x[0]) < 1 and w[1] == x[1] for x in [tw])]
            cat = " ".join(w[3] for w in sorted(cw, key=lambda w: (w[1], w[0])))
            if (comm not in COMM and "COMMUNITY" in hx) or not college:
                bad += 1
                continue
            nrows += 1
            cats[cat] += 1
            kk = "\t".join([college, course, prefix, comm, cat])
            a = agg.get(kk)
            agg[kk] = [grank, grank, 1] if not a else [max(a[0], grank, key=RK), min(a[1], grank, key=RK), a[2] + 1]
    res = {"key": key, "rows": nrows, "bad": bad, "headers": sorted(hdrs), "cats": dict(cats), "agg": agg}
    json.dump(res, open(f"{OUT}/agg_{key}.json", "w"))
    print(key, "suffixed", dict(suff), "rows", nrows, "bad", bad, "cats", dict(cats), "headers", sorted(hdrs), flush=True)


if __name__ == "__main__":
    for k in (sys.argv[1:] or FILES):
        run(k)
