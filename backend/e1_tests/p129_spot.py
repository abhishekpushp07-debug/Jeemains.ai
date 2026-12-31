"""Independent P129 check (tester): MP + PB served rows vs official PDFs, header-driven readers."""
import re, html, subprocess, collections, hashlib, httpx
B = "http://localhost:8001/api/rank/neet/state"; D = "/app/backend/data/rank/pdfs/p129/"
def get(st, **p): return httpx.get(B, params={"state": st, **p}, timeout=60).json()
def sha(f): return hashlib.sha256(open(D + f, "rb").read()).hexdigest()

# ---------------- MP (DME opening/closing report) ----------------
MPF = {"R1": "MP_6185511c35f4-.pdf", "R2": "MP_f583d2edc228-.pdf", "MOPUP": "MP_108b52bc9fa5-.pdf"}
NUMH = ["OPENING AI RANK", "CLOSING AI RANK", "OPENING NEET AI SCORE", "CLOSING NEET AI SCORE"]
MPROW = re.compile(r"^\s*(\d{3})\s+(\S+)\s+.*?\b(MBBS|BDS)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)\s+(\S+)\s+(\d+)\s*([YN])\S*\s*$")

def mp_records(rnd):
    t = subprocess.run(["pdftotext", "-layout", D + MPF[rnd], "-"], capture_output=True, text=True).stdout
    out = []; order = None
    for page in t.split("\f"):
        pos = {}
        for ln in page.splitlines():
            for h in NUMH:
                i = ln.find(h)
                if i >= 0 and not (h.startswith("OPENING AI") and "NEET" in ln[i:i + 20]): pos.setdefault(h, i)
        if len(pos) == 4: order = sorted(NUMH, key=lambda h: pos[h])  # numeric columns left->right from header
        for ln in page.splitlines():
            m = MPROW.match(ln)
            if not m: continue
            assert order, "no header seen"
            nums = dict(zip(order, map(int, m.group(4, 5, 6, 7))))
            out.append({"code": m.group(1), "type": m.group(2), "course": m.group(3), "cat": m.group(8),
                        "n": int(m.group(9)), "dom": "YES" if m.group(10) == "Y" else "NO",
                        "open": nums["OPENING AI RANK"], "close": nums["CLOSING AI RANK"]})
    return out

def mp_check(rnd):
    recs = collections.defaultdict(list)
    for r in mp_records(rnd):
        recs[(r["code"], r["course"], f'{r["type"]} · MP domicile {r["dom"]}', r["cat"])].append(r)
    bad = []; served = 0; two = 0
    for course in ("MBBS", "BDS"):
        d = get("MP", round=rnd, course=course); pr = d.get("printed_ranks", {})
        for row in d["rows"]:
            served += 1
            k = tuple(row[:4]); g = recs.get(k)
            if not g: bad.append(("missing", row)); continue
            if len(g) == 1:
                r = g[0]
                if (r["close"], r["open"], r["n"]) != (row[5], row[6], row[7]): bad.append(("val", row, r))
            else:
                two += 1
                pk = "|".join(map(str, row[:5])); p = pr.get(pk)
                exp_c = " · ".join(f'{x["close"]:,}' for x in g); exp_o = " · ".join(f'{x["open"]:,}' for x in g)
                if not p or not p[0].startswith(exp_c) or p[1] != exp_o: bad.append(("two", row, p, exp_c, exp_o))
                if row[5] != max(x["close"] for x in g): bad.append(("twoclose", row))
        if served == 0: bad.append(("empty", rnd))
    nrec = sum(len(v) for v in recs.values())
    return {"served": served, "groups": len(recs), "records": nrec, "two_row": two, "bad": bad}

# ---------------- PB (BFUHS candidate-wise allotment lists) ----------------
PBF = {"R1": "PB_1stRoundFinalAllotmentNEETUG-2025_Final1.pdf", "R2": "PB_RevisedProvisionalAllotmentList2nd.pdf.pdf",
       "R3": "PB_FinalAllotmentR3AfterWeedingOut03.11.202.pdf", "STRAY": "PB_ProvisionalResultStrayVacancyRound18.11..pdf"}
WRD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="[\d.]+">([^<]*)</word>')

def pb_pages(f):
    h = subprocess.run(["pdftotext", "-bbox", D + f, "-"], capture_output=True, text=True).stdout
    out = []
    for pg in h.split("<page ")[1:]:
        ws = sorted(((float(a), float(b), float(c), html.unescape(t)) for a, b, c, t in WRD.findall(pg)), key=lambda w: (w[1], w[0]))
        lines = []
        for w in ws:
            if lines and abs(lines[-1][0][1] - w[1]) < 2.5: lines[-1].append(w)
            else: lines.append([w])
        out.append([sorted(l) for l in lines])
    return out

CRS_T = re.compile(r"^(M\.B\.B\.S\.?|B\.D\.S\.?)$")
APPL = re.compile(r"^[',\d ]+$")
def _ctr(w): return (w[0] + w[2]) / 2
def pb_records(rnd):
    """Header-driven: column positions come from each page's own header block (Rank, Allotted College,
    Course, Quota, Category, Shifted ...). Records anchored on the course cell; words go to the nearest anchor by y."""
    out = []
    for lines in pb_pages(PBF[rnd]):
        allw = [w for l in lines for w in l]
        cw = [w for w in allw if w[3] == "College"]
        if not cw: continue
        hy0 = min(w[1] for w in cw); hy = hy0 + 16
        H = [w for w in allw if hy0 - 12 < w[1] < hy]
        def hs(*names): return sorted([w for w in H if w[3] in names], key=lambda w: w[0])
        rk = hs("Rank", "AIRank", "NEETRank")[0]
        col = hs("College"); crs = hs("Course")
        qt = [w for w in hs("Quota") if w[0] > crs[0][0]]; ct = [w for w in hs("Category", "Catego") if w[0] > crs[0][0]]
        allot_l = [w for w in H if w[3] == "Allotted" and abs(w[1] - col[0][1]) < 3 and w[0] < col[0][0]]
        col_l = (allot_l[-1][0] if allot_l else col[0][0]) - 12
        ap = [w for w in H if w[3] in ("Applied", "Categories") and w[0] < col[0][0]]
        if ap: col_l = min(col_l, max(w[2] for w in ap) + 2)
        scol_l = None
        if len(col) > 1:
            sl = [w for w in H if w[3] == "Shifted" and abs(w[1] - col[1][1]) < 3 and w[0] < col[1][0]]
            scol_l = (sl[-1][0] if sl else col[1][0]) - 12
        qmid = (_ctr(qt[0]) + _ctr(ct[0])) / 2
        sqmid = (_ctr(qt[1]) + _ctr(ct[1])) / 2 if len(qt) > 1 and len(ct) > 1 else None
        body = [w for w in allw if w[1] > hy and not w[3].startswith("Page")]
        anc = [w for w in body if CRS_T.match(w[3]) and (scol_l is None or w[0] < scol_l)]
        if not anc: continue
        recs = []
        for a in anc:
            rw = [w for w in body if abs(w[1] - a[1]) < 2.5 and re.fullmatch(r"\d{1,8}", w[3]) and abs(_ctr(w) - _ctr(rk)) < 35]
            recs.append({"y": a[1], "a": a, "rank": int(min(rw, key=lambda w: abs(_ctr(w) - _ctr(rk)))[3]) if rw else None,
                         "course": ncourse(a[3]), "col": [], "qt": [], "cat": [], "scol": [], "s": [], "scrs": None})
        for w in body:
            i = min(range(len(recs)), key=lambda j: abs(recs[j]["y"] - w[1])); r = recs[i]
            if abs(r["y"] - w[1]) > 32 or w is r["a"]: continue
            x = w[0]
            if scol_l is not None and x >= scol_l:
                if CRS_T.match(w[3]): r["scrs"] = w
                else: r["s"].append(w)
            elif x >= col_l and w[2] <= r["a"][0] + 1:
                if not APPL.match(w[3]): r["col"].append(w)
            elif x > r["a"][0]:
                (r["qt"] if _ctr(w) < qmid else r["cat"]).append(w)
        for r in recs:
            J = lambda ws: " ".join(w[3] for w in sorted(ws, key=lambda w: (round(w[1]), w[0])))
            rec = {"rank": r["rank"], "course": r["course"], "col": J(r["col"]), "qt": J(r["qt"]), "cat": J(r["cat"]), "shifted": None}
            if r["scrs"] is not None:
                sx = r["scrs"]
                scol = [w for w in r["s"] if w[2] <= sx[0] + 1]
                rest = [w for w in r["s"] if w[0] > sx[0]]
                rec["shifted"] = {"course": ncourse(sx[3]), "col": J(scol),
                                  "qt": J([w for w in rest if sqmid and _ctr(w) < sqmid]), "cat": J([w for w in rest if not sqmid or _ctr(w) >= sqmid])}
            out.append(rec)
    return out

def ncourse(s):
    s = s.replace(" ", "")
    return "MBBS" if s.startswith("M.B.B.S") else "BDS" if s.startswith("B.D.S") else s
def nq(s): return re.sub(r"\s+", " ", s).strip()
def nk(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def pb_served():
    out = {}; cols = {}
    for rnd in PBF:
        for c in ("MBBS", "BDS"):
            d = get("PB", round=rnd, course=c); cols.update(d["colleges"]); out[(rnd, c)] = d
    return out, cols

def pb_groups(rnd, cols):
    TK = lambda s: set(re.findall(r"[a-z0-9]+", s.lower()))
    names = [(TK(v["official"]), k) for k, v in cols.items()]
    def code(s, course):
        t = TK(s)
        if not t: return None
        cand = [(len(o & t) / len(o), k) for o, k in names if (("dental" in o) == (course == "BDS"))]
        sc, k = max(cand)
        best = [kk for ss, kk in cand if ss == sc]
        return k if sc >= 0.6 and len(best) == 1 else None
    g = collections.defaultdict(list); unk = collections.Counter()
    for r in pb_records(rnd):
        h = r["shifted"] or r  # a shifted seat counts where it was shifted to
        c = code(h["col"], h["course"])
        if not c: unk[h["col"]] += 1; continue
        g[(c, h["course"], nq(h["qt"]), nq(h["cat"]))].append(r["rank"])
    return g, unk

def pb_check(rnd, served, cols):
    g, unk = pb_groups(rnd, cols); bad = []; n = 0
    for c in ("MBBS", "BDS"):
        for row in served[(rnd, c)]["rows"]:
            n += 1; k = tuple(row[:4]); rs = g.get(k)
            if not rs: bad.append(("missing", row)); continue
            if (max(rs), min(rs), len(rs)) != (row[5], row[6], row[7]): bad.append(("val", row, max(rs), min(rs), len(rs)))
    nserved = {tuple(r[:4]) for c in ("MBBS", "BDS") for r in served[(rnd, c)]["rows"]}
    extra = [k for k in g if k not in nserved]
    return {"served": n, "pdf_groups": len(g), "bad": bad, "unknown_college": dict(unk), "pdf_groups_not_served": extra}
