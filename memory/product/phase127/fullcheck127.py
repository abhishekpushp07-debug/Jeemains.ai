"""Root rule (iteration 132, P127+): before any flip, a FULL-ROW comparison of every served value by a header-driven second
reader, 0 mismatches required. Each reader takes its column order / positions from the PDF's own header (never assumed).
    cd /app/backend && nice -n 10 python3 /app/memory/product/phase127/fullcheck127.py [BR KL MH WB]
Output: /app/memory/product/phase127/fullcheck.json (counts + the first mismatches; no names / roll numbers ever)."""
import gzip
import json
import re
import subprocess
import sys
from collections import defaultdict

import pdfplumber

DATA = "/app/backend/data/rank/neet_state"
OUT = "/app/memory/product/phase127/fullcheck.json"
P126, P127 = "/tmp/p126", "/tmp/p127"


def load(name):
    return json.loads(gzip.open(f"{DATA}/{name}.json.gz", "rt", encoding="utf-8").read())


def layout(pdf, f=None, l=None):
    a = ["pdftotext", "-layout"] + (["-f", str(f), "-l", str(l)] if f else []) + [pdf, "-"]
    return subprocess.run(a, capture_output=True, text=True).stdout


def compare(served: dict, printed: dict) -> dict:
    """served / printed: {key: value tuple}. Every served value must be printed and every printed cell must be served."""
    mis = [[list(k), served.get(k), printed.get(k)] for k in sorted(set(served) | set(printed), key=str) if served.get(k) != printed.get(k)]
    return {"served": len(served), "printed": len(printed), "mismatches": len(mis), "examples": mis[:8]}


# ---------- Kerala: CEE "Last Rank Table", pdfplumber text, column order from each table's "Type SM ..." header ----------
def kl():
    d, res = load("KL"), {}
    files = {"P1": "KL_mbbs_lrank_final.pdf", "P2": "KL_mbbs_lrank_p2_final.pdf", "P3": "KL_mbbs_lrank_p3_final2.pdf"}
    Q = {"G": "Government", "S": "Self-financing"}
    for rk, fn in files.items():
        printed, cols, sec, orders = {}, None, "MBBS", set()
        with pdfplumber.open(f"{P126}/{fn}") as P:
            for pg in P.pages:
                for ln in (pg.extract_text() or "").splitlines():
                    if ln.strip() in ("MBBS", "BDS"):
                        sec = ln.strip()
                    if re.search(r"\bType\s+SM\b", ln):
                        cols = ln.split("Type")[1].split("Other")[0].split()
                        orders.add(" ".join(cols))
                        continue
                    m = re.match(r"^([A-Z]{3})\b.*?\s([GS])\s+((?:[\d-]+\s+){12}[\d-]+)", ln)
                    if m and cols:
                        for c, v in zip(cols, m.group(3).split()):
                            if v.isdigit():
                                printed[(m.group(1), sec, Q[m.group(2)], c)] = (int(v),)
                pg.flush_cache()
        served = {(r[0], r[1], r[2], r[3]): (r[5],) for r in d["rows"] if r[4] == rk}
        res[rk] = compare(served, printed) | {"header_orders": sorted(orders)}
    return res


# ---------- Bihar R2 / R3 / stray: BCECEB opening-closing tables, pdfplumber words, x-bands from the header row ----------
def br_tables(d):
    res = {}
    files = {"R2": "BR_UGMAC25_SOCRANK.pdf", "R3": "BR_REV_UGMAC25_TOCRANK.pdf", "STRAY": "BR_UGMAC25_SVR_OCRANK.pdf"}
    names = {k: re.sub(r"\s+", " ", v["official"]) for k, v in d["colleges"].items()}
    by_name = defaultdict(set)
    for k, n in names.items():
        by_name[n].add(k)
    COURSE = {"M.B.B.S.": "MBBS", "B.D.S.": "BDS"}
    for rk, fn in files.items():
        printed, heads = {}, set()
        with pdfplumber.open(f"{P126}/{fn}") as P:
            for pg in P.pages:
                ws = pg.extract_words(keep_blank_chars=False)
                lines = defaultdict(list)
                for w in ws:
                    lines[round(w["top"] / 2)].append(w)
                band = None
                for _, L in sorted(lines.items()):
                    L.sort(key=lambda w: w["x0"])
                    t = " ".join(w["text"] for w in L)
                    if t.startswith("INSTITUTE") and "CLOSING" in t:
                        # header: INSTITUTE COURSE SEAT TYPE CATEGORY NEET OPENING RANK NEET CLOSING RANK UR OPENING ... : x of each label
                        xs = {}
                        for i, w in enumerate(L):
                            if w["text"] in ("COURSE", "CATEGORY"):
                                xs[w["text"]] = w["x0"]
                            if w["text"] == "SEAT":
                                xs["SEAT"] = w["x0"]
                            if w["text"] in ("OPENING", "CLOSING") and i > 0:
                                xs[f"{L[i - 1]['text']} {w['text']}"] = L[i - 1]["x0"]
                        order = [k for k, _ in sorted(xs.items(), key=lambda kv: kv[1])]
                        heads.add(" | ".join(order))
                        band = xs
                        continue
                    if not band:
                        continue
                    crs = [w for w in L if w["text"] in COURSE or w["text"] == "B.V.Sc."]
                    if not crs or crs[0]["text"] not in COURSE:
                        continue
                    cx = crs[0]["x0"]
                    inst = " ".join(w["text"] for w in L if w["x0"] < cx - 2)
                    seat = " ".join(w["text"] for w in L if band["SEAT"] - 4 <= w["x0"] < band["CATEGORY"] - 4)
                    cat = " ".join(w["text"] for w in L if band["CATEGORY"] - 4 <= w["x0"] < band["NEET OPENING"] - 4)
                    nums = lambda a, b: [int(w["text"]) for w in L if w["text"].isdigit() and band[a] - 12 <= w["x0"] < band[b] - 12]
                    op = nums("NEET OPENING", "NEET CLOSING")
                    cl = nums("NEET CLOSING", "UR OPENING")
                    for code in by_name.get(inst, {f"?{inst}"}):
                        printed[(code, COURSE[crs[0]["text"]], f"{cat} · {seat.upper()}")] = (cl[0] if cl else None, op[0] if op else None)
                pg.flush_cache()
        served = {(r[0], r[1], r[3]): (r[5], r[6]) for r in d["rows"] if r[4] == rk}
        # a printed name we hold under two codes would show twice: keep only the codes that this round serves
        printed = {k: v for k, v in printed.items() if k in served or not any(k[0] != c and names.get(c) == names.get(k[0]) for c in by_name.get(names.get(k[0], ""), ()))}
        res[rk] = compare(served, printed) | {"header_orders": sorted(heads)}
    return res


# ---------- Bihar R1: FALT candidate-wise allotment, poppler layout text, the AIR column found from the header's column order ----------
def br_r1(d):
    txt = layout(f"{P127}/br/BR_UGMAC25_FALT.pdf")
    head = None
    agg = defaultdict(lambda: [0, 10 ** 9, 0])
    pre, cols_seen = [], set()
    names = {re.sub(r"\s+", " ", v["official"]): k for k, v in d["colleges"].items()}
    for ln in txt.splitlines():
        if "NEET AIR" in ln and "INSTITUTE" in ln:
            head = {k: ln.index(k) for k in ("GENDER", "CATEGORY", "NEET CAT", "NEET SCORE", "NEET AIR", "UR RANK", "INSTITUTE", "COURSE", "ALLOTTED CAT", "SEAT TYPE", "REMARK")}
            cols_seen.add(" | ".join(k for k, _ in sorted(head.items(), key=lambda kv: kv[1])))
            pre = []
            continue
        if not head or not re.match(r"^\s*\d{13}\s", ln):
            pre = pre + [ln] if ln.strip() else []
            continue
        m = re.search(r"\s(M\.B\.B\.S\.|B\.D\.S\.)\s+(\S+)\s+(\S+ SEAT|\S+)", ln)
        if not m:
            pre = []
            continue  # not allotted
        # the header's order after GENDER: CATEGORY, NEET CAT, NEET SCORE, NEET AIR -> the 4th token after the gender letter
        g = re.search(r"\s([MF])\s+(\S+)\s+(\S+)\s+(\d+)\s+(\d+)\s", ln)
        order = sorted(("CATEGORY", "NEET CAT", "NEET SCORE", "NEET AIR"), key=lambda k: head[k])
        air = int(g.group(2 + order.index("NEET AIR")))
        left = ln[:m.start()]
        ins_col = max(left.rfind("  ", 0, len(left.rstrip())) + 2, 0)
        inst = left[ins_col:].strip()
        # a wrapped institute name prints on the lines above, in the same column
        up = []
        for p in reversed(pre):
            seg = p[max(0, ins_col - 4): ins_col + 28].strip()
            if not seg or p[:max(0, ins_col - 4)].strip():
                break
            up.insert(0, seg)
        pre = []
        inst = re.sub(r"\s+", " ", " ".join(up + [inst])).strip()
        k = (names.get(inst, f"?{inst}"), "MBBS" if m.group(1) == "M.B.B.S." else "BDS", f"{m.group(2)} · {m.group(3).replace(' SEAT', '')}")
        a = agg[k]
        a[0], a[1], a[2] = max(a[0], air), min(a[1], air), a[2] + 1
    served = {(r[0], r[1], r[3]): (r[5], r[6], r[7]) for r in d["rows"] if r[4] == "R1"}
    return {"R1": compare(served, {k: tuple(v) for k, v in agg.items()}) | {"header_orders": sorted(cols_seen)}}


def br():
    d = load("BR_p126")
    return br_r1(d) | br_tables(d)


# ---------- Maharashtra R1: State CET Cell selection list, poppler layout text, the Quota / Code columns from the header ----------
def mh():
    d = load("MH")
    MARK = re.compile(r"\s*\((EMD|EMR)\)")
    agg = defaultdict(lambda: [0, 10 ** 9, 0])
    q = c = None
    pdf = f"{P127}/MH_f40b0a296ef2-SellList-R1-MBBS-BDS.pdf"
    n = int(re.search(r"Pages:\s+(\d+)", subprocess.run(["pdfinfo", pdf], capture_output=True, text=True).stdout).group(1))
    for f in range(1, n + 1, 50):
        for ln in layout(pdf, f, min(n, f + 49)).splitlines():
            if "Quota" in ln and "Code" in ln:
                q, c = ln.index("Quota"), ln.index("Code")
                continue
            m = re.match(r"^\s*(\d+)\s+(\d+)\s+\d{10}\s", ln)
            if not m or q is None:
                continue
            cm = re.search(r"(\d{4}):", ln[c - 3:])
            if not cm:
                continue  # Choice Not Available
            i = q - 2
            while i > 0 and ln[i - 1] != " ":  # a long code (PWD-ST PH) starts left of the "Quota" label: take the whole token
                i -= 1
            seat = re.sub(r"\s+", " ", MARK.sub("", ln[i: c - 3 + cm.start()])).strip()
            k = (cm.group(1), seat)
            air = int(m.group(2))
            a = agg[k]
            a[0], a[1], a[2] = max(a[0], air), min(a[1], air), a[2] + 1
    served = {(r[0], r[3]): (r[5], r[6], r[7]) for r in d["rows"]}
    return {"R1": compare(served, {k: tuple(v) for k, v in agg.items()})}


# ---------- West Bengal R1-R3: WBMCC allotment results, poppler layout text, column bands from the header row ----------
def wb():
    d = load("WB") if subprocess.run(["test", "-f", f"{DATA}/WB.json.gz"]).returncode == 0 else None
    if not d:
        return {}
    files = {f["round"]: f for f in d["source"]["files"]}
    inv = {v["official"]: k for k, v in d["colleges"].items()}
    res = {}
    for rk, f in files.items():
        pdf = f"{P127}/WB_{f['object'].split('/')[-1]}"
        agg = defaultdict(lambda: [0, 10 ** 9, 0])
        bounds = None
        cur = None

        def flush():
            if cur:
                cell = [re.sub(r"\s+", " ", " ".join(x)).strip() for x in cur["cells"]]
                inst, course, quota, cat = cell[0], cell[1], cell[2], cell[3].replace("(Non- Creamy", "(Non-Creamy").replace("(Non-Creamy", "(Non-Creamy")
                k = (inv.get(inst, f"?{inst}"), course, quota, cat)
                a = agg[k]
                a[0], a[1], a[2] = max(a[0], cur["air"]), min(a[1], cur["air"]), a[2] + 1

        n = f["pages"]
        for p0 in range(1, n + 1, 40):
            for ln in layout(pdf, p0, min(n, p0 + 39)).splitlines():
                if "INSTITUTE" in ln and "COURSE" in ln and "STATUS" in ln:
                    flush(); cur = None
                    h = [ln.index(x) for x in ("INSTITUTE", "COURSE", "ALLOTTED QUOTA")] + [ln.index("ALLOTTED", ln.index("ALLOTTED QUOTA") + 5), ln.index("CANDIDATE"), ln.index("STATUS")]
                    ends = [h[0] + 9, h[1] + 6, h[2] + 14, h[3] + 8, h[4] + 9]
                    # a cell is centred under its label: split at the middle of the gap between two labels
                    bounds = [h[0] - 8] + [(ends[i] + h[i + 1]) // 2 for i in range(4)]
                    continue
                if bounds is None or "PROVISIONAL SEAT ALLOTMENT" in ln or "(WB UG MEDICAL" in ln or ln.startswith(("UR=Unreserved", "OBC-B=")) or "RANK" in ln and "NO." in ln:
                    continue
                m = re.match(r"^\s*(\d)\s+(\d+)\s+([\d-]+)\s", ln)
                if m:
                    flush()
                    cur = {"air": int(m.group(2)), "cells": [[], [], [], []]}
                elif not ln.strip() or re.fullmatch(r"\s*\d+\s*", ln):
                    continue
                if cur:
                    for i in range(4):
                        seg = ln[bounds[i]:bounds[i + 1]].strip()
                        if seg:
                            cur["cells"][i].append(seg)
        flush()
        served = {(r[0], r[1], r[2], r[3]): (r[5], r[6], r[7]) for r in d["rows"] if r[4] == rk}
        res[rk] = compare(served, {k: tuple(v) for k, v in agg.items()})
    return res


if __name__ == "__main__":
    want = sys.argv[1:] or ["KL", "BR", "MH", "WB"]
    out = json.load(open(OUT)) if subprocess.run(["test", "-f", OUT]).returncode == 0 else {}
    for st in want:
        out[st] = {"KL": kl, "BR": br, "MH": mh, "WB": wb}[st]()
        print(st, {k: (v["served"], v["printed"], v["mismatches"]) for k, v in out[st].items()}, flush=True)
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
