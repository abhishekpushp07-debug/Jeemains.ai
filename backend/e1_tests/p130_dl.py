"""P130 tester: own reader for MCC round PDFs (Delhi DU / IP / CW quotas), position-driven on pdftotext -layout."""
import re, hashlib, subprocess, os
D = "/app/backend/data/rank/pdfs/sq/dl"
ROUNDS = ["R1", "R2", "R3", "STRAY", "SPECIAL"]
HEAD = re.compile(r"^\s*(\d+)\s+(\d+)\s+(?=\S)")
def sha(r): return hashlib.sha256(open(f"{D}/{r}.pdf", "rb").read()).hexdigest()
def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def text(r):
    t = f"{D}/{r}.txt"
    if not os.path.exists(t):
        subprocess.run(["pdftotext", "-layout", f"{D}/{r}.pdf", t], check=True)
    return open(t, encoding="utf-8", errors="replace").read()

def quota_of(q):
    q = re.sub(r"\s+", " ", q)
    if q.startswith("Delhi University"): return "Delhi University Quota"
    if q.startswith("IP University"): return "IP University Quota"
    if q.startswith("Delhi NCR") and "(CW)" in q:
        if q.rstrip().endswith("DU Quota"): return "CW DU Quota"
        if q.rstrip().endswith("IP Quota"): return "CW IP Quota"
    return None

def records(r):
    lines = text(r).splitlines(); out = []
    i = 0
    while i < len(lines):
        m = HEAD.match(lines[i])
        if not m: i += 1; continue
        first = lines[i]; j = i + 1
        while j < len(lines) and not HEAD.match(lines[j]) and "\f" not in lines[j] and j - i < 8: j += 1
        parts = [(x.start(), x.group()) for x in re.finditer(r"\S+(?: \S+)*", first)]
        # parts: sno, rank, quota..., institute, course, allotted, candidate, remark
        ci = next((k for k, (_, t) in enumerate(parts) if t in ("MBBS", "BDS", "B.Sc. Nursing")), None)
        if ci is None or ci < 3: i = j; continue
        qx = parts[2][0]; ix = parts[3][0] if len(parts) > 4 else None
        qtext = parts[2][1]
        inst = " ".join(t for _, t in parts[3:ci])
        for l in lines[i + 1:j]:
            seg = l[:ix].strip() if ix else ""
            if seg: qtext += " " + seg
        out.append(dict(rank=int(m.group(2)), quota=quota_of(qtext), qraw=qtext, inst=inst, course=parts[ci][1],
                        allotted=parts[ci + 1][1] if ci + 1 < len(parts) else ""))
        i = j
    return out

def groups(r, names):
    """names: code -> official name; returns (code,course,quota,allotted-cat) -> [max, count]"""
    g = {}
    keys = {c: norm(n)[:25] for c, n in names.items()}
    for x in records(r):
        if not x["quota"]: continue
        code = next((c for c, k in keys.items() if norm(x["inst"]).startswith(k)), None)
        if not code: continue
        cat = x["allotted"].replace(" PwD", "-PwD")
        a = g.setdefault((code, x["course"], x["quota"], cat), [0, 0]); a[0] = max(a[0], x["rank"]); a[1] += 1
    return g

HEAD1 = re.compile(r"^\s*()(\d+)\s+(?=[A-Za-z-])")  # R3 (revised) prints the rank only, no S.No
def blocks_by_rank(r):
    lines = text(r).splitlines(); idx = {}
    H = HEAD1 if r == "R3" else HEAD
    i = 0
    while i < len(lines):
        m = H.match(lines[i])
        if not m: i += 1; continue
        j = i + 1
        while j < len(lines) and not H.match(lines[j]) and j - i < 8: j += 1
        idx.setdefault(int(m.group(2)), []).append(" ".join(lines[i:j]))
        i = j
    return idx

QTOK = {"Delhi University Quota": ["Delhi", "University"], "IP University Quota": ["IP"], "CW DU Quota": ["CW"], "CW IP Quota": ["CW"]}
def row_ok(blocks, row, name):
    code, course, quota, cat, rnd, close = row[:6]
    first = re.sub(r"[^A-Za-z ]", " ", name).split()[0]  # first word of the official institute name
    base, pwd = cat.split("-")[0], cat.endswith("PwD")
    for b in blocks.get(close, []):
        f = re.sub(r"\s+", " ", b)
        if " " + course + " " in f and first.lower() in f.lower() and all(t in f for t in QTOK[quota]) \
           and re.search(rf"\b{base}\b", f) and (not pwd or "PwD" in f) and ("Allotted" in f or "Upgraded" in f):
            return True
    return False
