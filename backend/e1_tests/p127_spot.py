"""Independent P127 spot-check (tester): MH and WB served rows vs official PDFs (header-driven)."""
import random, re, subprocess, collections, httpx
B = "http://localhost:8001/api/rank/neet/state"; D = "/app/backend/data/rank/pdfs/p127/"
MHF = {"R1": "MH_f40b0a296ef2-SellList-R1-MBBS-BDS.pdf", "R2": "MH_2577090363b8-SellList_R2-MBBS-BDS.pdf",
       "R3": "MH_fe327e403564-SellList_3-MBBS-BDS.pdf.pdf", "S1": "MH_e9ff169a1884-SellList_R4-MBBS-BDS.pdf",
       "S2": "MH_81f3e1989f56-SellList_R5-MBBS-BDS.pdf", "S3": "MH_7abf83276496-SelectionList_20R6-Web.pdf",
       "BS1": "MH_1c19d5cc5d0f-SelectionList_R7.pdf", "BS2": "MH_a416f8fc1a13-SellList_R8-BDS_ISS2.pdf",
       "BS3": "MH_8927efde3e1c-SellList_R9-BDS_ISS3.pdf"}
WBF = {"R1": "WB_43c839d208e5-20250823903698405.pdf", "R2": "WB_29ade7edb3dc-20250924721220176.pdf",
       "R3": "WB_c8a7162270fd-20251105778681818.pdf"}
_c = {}
def txt(f):
    if f not in _c: _c[f] = subprocess.run(["pdftotext", "-layout", D + f, "-"], capture_output=True, text=True).stdout
    return _c[f]
def get(st, **p): return httpx.get(B, params={"state": st, **p}, timeout=60).json()
def norm(s): return re.sub(r"\s+", " ", s).strip()

def mh_groups(rnd):
    """(code, quota-text) -> list of AIR. Quota column start read from each page's own header line."""
    g = collections.defaultdict(list); qpos = None; apos = None
    for ln in txt(MHF[rnd]).splitlines():
        if "Code College" in ln and "Quota" in ln: qpos = ln.index("Quota"); continue
        if "AIR" in ln and "NEET" in ln: apos = ln.index("AIR"); continue
        m = re.search(r"\b(\d{4}):", ln)
        if not (m and qpos) or not re.match(r"^\s*\d+\s+\d+\s+\d{10}", ln): continue
        air = int(ln.split()[1])
        q = norm(ln[qpos - 2:m.start()]); q = re.sub(r" \((EMD|EMR)\)$", "", q)
        g[(m.group(1), q)].append(air)
    return g

def mh_check(rnd, course, n=50, seed=127):
    rows = get("MH", course=course, round=rnd)["rows"]; g = mh_groups(rnd); res = []
    for r in random.Random(seed).sample(rows, min(n, len(rows))):
        code, cat = r[0], norm(r[3])
        cands = [k for k in g if k[0] == code and (k[1] == cat or k[1].startswith(cat + " ") or (len(cat) >= 10 and k[1].startswith(cat)))]
        exact = [k for k in cands if k[1] == cat]; ks = exact or cands
        airs = [a for k in ks for a in g[k]]
        ok = bool(airs) and max(airs) == r[5] and min(airs) == r[6] and len(airs) == r[7]
        res.append((ok, r, ks, (max(airs), min(airs), len(airs)) if airs else None))
    return res

def wb_lines(rnd):
    """Header-driven: column starts from the 'ROUND  ALL INDIA  CHOICE  INSTITUTE ...' header of each page."""
    out = []; cols = None
    lines = txt(WBF[rnd]).splitlines()
    for ln in lines:
        if "ALL INDIA" in ln and "INSTITUTE" in ln and "QUOTA" in ln:
            names = ["ROUND", "ALL INDIA", "CHOICE", "INSTITUTE", "COURSE", "ALLOTTED QUOTA", "ALLOTTED", "CANDIDATE", "STATUS"]
            pos = []; i = 0
            for nm in names:
                i = ln.index(nm, i); pos.append(i); i += len(nm)
            cols = pos; continue
        if cols and re.match(r"^\s*\d+\s+\d+\s+\d+\s", ln): out.append(ln)
    return out, cols

def wb_records(rnd):
    lines = txt(WBF[rnd]).splitlines(); recs = []; cols = None; cur = None
    for ln in lines:
        if "ALL INDIA" in ln and "INSTITUTE" in ln and "QUOTA" in ln:
            names = ["ROUND", "ALL INDIA", "CHOICE", "INSTITUTE", "COURSE", "ALLOTTED QUOTA", "ALLOTTED", "CANDIDATE", "STATUS"]
            pos = []; i = 0
            for nm in names: i = ln.index(nm, i); pos.append(i); i += len(nm)
            cols = pos; cur = None; continue
        if not cols or not ln.strip(): continue
        if re.search(r"Page \d|CATEGORY\s+CATEGORY|RANK\s+NO\.|SEAT ALLOTMENT RESULT|DENTAL COUNSELLING|Weaker Section|PwD=|^\s*\d+\s*$", ln): cur = None; continue
        b = [cols[2] + 6, cols[4] - 2, cols[5] - 2, cols[5] + len("ALLOTTED QUOTA") + 1, cols[7] - 3, cols[8] - 2]
        cells = [ln[b[k]:b[k + 1]] for k in range(5)]
        m = re.match(r"^\s*(\d+)\s+(\d+)\s+(\d+|-)\s", ln)
        if m:
            cur = {"air": int(m.group(2)), "parts": [[c] for c in cells]}; recs.append(cur)
        elif cur:
            for k, c in enumerate(cells): cur["parts"][k].append(c)
    out = []
    for r in recs:
        inst, course, quota, cat, cand = [norm(" ".join(p)) for p in r["parts"]]
        out.append({"air": r["air"], "inst": inst, "course": course, "quota": quota, "cat": cat.replace("Non- Creamy", "Non-Creamy")})
    return out

def wb_check(rnd, n=60, seed=127):
    d = get("WB", round=rnd); names = d["colleges"]; recs = wb_records(rnd)
    g = collections.defaultdict(list)
    for x in recs: g[(x["inst"], x["course"], x["quota"], x["cat"])].append(x["air"])
    res = []
    for r in random.Random(seed).sample(d["rows"], min(n, len(d["rows"]))):
        nm = norm(names[r[0]]["official"])
        airs = g.get((nm, r[1], r[2], norm(r[3])), [])
        ok = bool(airs) and max(airs) == r[5] and min(airs) == r[6] and len(airs) == r[7]
        res.append((ok, nm, r, (max(airs), min(airs), len(airs)) if airs else None))
    return res, len(recs), g

BR_FALT = "/app/backend/data/rank/pdfs/p127/br/BR_UGMAC25_FALT.pdf"
def br_r1_groups():
    t = subprocess.run(["pdftotext", "-layout", BR_FALT, "-"], capture_output=True, text=True).stdout
    g = collections.defaultdict(list); hdr = None
    for ln in t.splitlines():
        if "NEET AIR" in ln and "INSTITUTE" in ln: hdr = ln; continue
        m = re.match(r"^\s*\d{13}\s+\d{10}\s+\d{12}\s+.*?\s[MF]\s+\S+\s+\S+\s+\d+\s+(\d+)\s", ln)
        k = re.search(r"\s{2,}([^ ](?:[^ ]| (?! ))*)\s{2,}(M\.B\.B\.S\.|B\.D\.S\.)\s+(\S+)\s+(\S+) SEAT\b", ln)
        if hdr and m and k:
            course = "MBBS" if k.group(2).startswith("M") else "BDS"
            g[(norm(k.group(1)), course, f"{k.group(3)} · {k.group(4)}")].append(int(m.group(1)))
    return g

def br_r1_check(n=40, seed=127):
    d = get("BR", round="R1"); g = br_r1_groups(); res = []
    for r in random.Random(seed).sample(d["rows"], min(n, len(d["rows"]))):
        off = norm(d["colleges"][r[0]]["official"])
        insts = {k[0] for k in g}
        hit = [i for i in insts if off == i] or [i for i in insts if off.endswith(i) and sum(norm(v["official"]).endswith(i) for v in d["colleges"].values()) == 1]
        if len(hit) != 1: continue
        a = g.get((hit[0], r[1], r[3]), [])
        res.append((bool(a) and max(a) == r[5] and min(a) == r[6] and len(a) == r[7], r, (max(a), min(a), len(a)) if a else None))
    return res, g
