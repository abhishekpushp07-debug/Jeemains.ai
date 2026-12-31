"""Independent P128 check (tester): TN served rows vs official Selection Committee PDFs, header-driven."""
import re, html, subprocess, collections, httpx
B = "http://localhost:8001/api/rank/neet/state"; D = "/app/backend/data/rank/pdfs/p128/"
FILES = {("GQ", "R2"): "TN_24092025032122.pdf", ("GQ", "R3"): "TN_03112025085045.pdf",
         ("G75", "R2"): "TN_24092025032550.pdf", ("MQ", "R1"): "TN_18082025015708.pdf",
         ("MQ", "R2"): "TN_24092025031752.pdf", ("MQ", "STRAY"): "TN_17112025002649.pdf"}
COMM = {"OC", "BC", "BCM", "MBC&DNC", "SC", "SCA", "ST"}
REC = re.compile(r"^\s*(\d+)\s+(\d+[A-Z]?)\s+(25UG\d+)\s")
CRS = re.compile(r"(?:([A-Z0-9]+)_)?(MBBS|BDS) \([^)]*\)")
STAT = re.compile(r"\b(Retained|Upgraded|Status|STATUS)\b")
_c = {}
def txt(f):
    if f not in _c: _c[f] = subprocess.run(["pdftotext", "-layout", D + f, "-"], capture_output=True, text=True).stdout
    return _c[f]
def norm(s): return re.sub(r"\s+", " ", s).strip()
def get(**p): return httpx.get(B, params={"state": "TN", **p}, timeout=60).json()

_bb = {}
WRD = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="[\d.]+">([^<]*)</word>')
def pages(f):
    if f not in _bb:
        h = subprocess.run(["pdftotext", "-bbox", D + f, "-"], capture_output=True, text=True).stdout
        out = []
        for pg in h.split("<page ")[1:]:
            ws = sorted(((float(a), float(b), float(c), html.unescape(t)) for a, b, c, t in WRD.findall(pg)), key=lambda w: (w[1], w[0]))
            lines = []
            for w in ws:
                if lines and abs(lines[-1][0][1] - w[1]) < 2.0: lines[-1].append(w)
                else: lines.append([w])
            out.append([sorted(l) for l in lines])
        _bb[f] = out
    return _bb[f]

CW = re.compile(r"^(?:([A-Z0-9]+)_)?(MBBS|BDS)$")
STW = {"Retained", "Upgraded", "Status", "STATUS"}
def records(grp, rnd):
    """Column x-positions come from each page's own header line (SNO GRANK ... ALLOTTED TO CATEGORY)."""
    out = []
    for lines in pages(FILES[(grp, rnd)]):
        hdr = None; cur = None
        for l in lines:
            t = [w[3] for w in l]
            if "SNO" in t and "GRANK" in t:
                al = [w[0] for w in l if w[3] == "ALLOTTED"]
                cat = [w[0] for w in l if w[3] == "CATEGORY"]
                hdr = {"comm": "COMMUNITY" in t, "mid": (al[0] + al[-1]) / 2 if len(al) > 1 else 0,
                       "cat": cat[0] - 15 if cat else 1e9}
                continue
            if not hdr or any(x.startswith("Page-") for x in t): continue
            if len(t) >= 3 and t[0].isdigit() and re.fullmatch(r"\d+[A-Z]?", t[1]) and t[2].startswith("25UG"):
                cs = [i for i, w in enumerate(l) if CW.match(w[3]) and i + 1 < len(l) and l[i + 1][3].startswith("(") and w[0] > hdr["mid"]]
                cur = None
                if cs:
                    i = cs[-1]; m = CW.match(l[i][3]); x = l[i][0]
                    comm = next((w[3] for w in l[3:i] if w[3] in COMM), None) if hdr["comm"] else None
                    cur = {"rank": t[1], "comm": comm, "pre": m.group(1), "course": m.group(2), "x": x,
                           "college": [], "cat": [w[3] for w in l if w[0] >= hdr["cat"] and w[3] not in STW]}
                    out.append(cur)
                continue
            if cur:
                cur["college"] += [w[3] for w in l if cur["x"] - 6 <= w[0] < hdr["cat"]]
                cur["cat"] += [w[3] for w in l if w[0] >= hdr["cat"] and w[3] not in STW]
    for r in out: r["college"] = norm(" ".join(r["college"])); r["cat"] = norm(" ".join(r["cat"]))
    return out

def quota(grp, pre):
    if grp == "G75": return "7.5 % Govt school reservation"
    return {"GQ": "Government Quota", "A1": "Government Quota · A1 (ESIC)", "MQ": "Management Quota",
            "NRI": "Management Quota · NRI"}.get(pre, pre)

def ival(s): return int(re.match(r"\d+", s).group())

def check(rnd, course="MBBS"):
    d = get(round=rnd, course=course); cols = d["colleges"]; pr = d.get("printed_ranks", {})
    offs = sorted(((norm(v["official"]), k) for k, v in cols.items()), key=lambda x: -len(x[0]))
    groups = collections.defaultdict(list)
    for (grp, r2), _f in FILES.items():
        if r2 != rnd: continue
        for x in records(grp, rnd):
            code = next((k for o, k in offs if x["college"].startswith(o) or x["college"].endswith(o)), None)
            if not code: continue
            q = quota(grp, x["pre"])
            if q.startswith("Management"): cat = "NRI" if x["pre"] == "NRI" else (x["cat"] or "Management Quota")
            else: cat = x["cat"] if (q == "Government Quota" and x["cat"]) else x["comm"]
            if x["course"] != course: continue
            groups[(code, x["course"], q, cat)].append(x["rank"])
    res = []
    for r in d["rows"]:
        k = (r[0], r[1], r[2], r[3]); rk = groups.get(k, [])
        if not rk:
            # category label may be normalised by builder (e.g. 'IRT Ward', 'Christian Minority')
            alt = [g for g in groups if g[:3] == k[:3] and norm(g[3] or "").replace(" ", "") == r[3].replace(" ", "")]
            rk = groups.get(alt[0], []) if alt else []
        ints = [ival(s) for s in rk]
        ok = bool(ints) and max(ints) == r[5] and min(ints) == r[6] and len(ints) == r[7]
        key = "|".join([r[0], r[1], r[2], r[3], r[4]])
        if ok and key in pr:
            hi = max(rk, key=ival); lo = min(rk, key=ival)
            ok = pr[key] == [hi, lo]
        res.append((ok, r, (max(ints), min(ints), len(ints)) if ints else None))
    return res, groups
