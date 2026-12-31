"""P130b tester: own header/position reader for Rajasthan board allotment PDFs (Wayback copies, SHA-checked)."""
import re, subprocess, hashlib, json
D = "/app/backend/data/rank/pdfs/p130b"
FILES = {"STRAY": "RJ_R4", "R5": "RJ_R5", "SPECIAL": "RJ_R6"}
REG = "/app/memory/product/phase125/register.json"
SNO = re.compile(r"^\s{0,8}(\d+)\s+RM\d+\s")
G = re.compile(r"\b(GEN|OBC|EWS|SC|ST|MBC) ([A-Z]{3})\b[\s-]*?\s(MALE|FEMALE|TRANSGENDER)\s+[\d.]+\s+(\d+)\s+(\d+)\s+((MBBS|BDS),.*)$")
def sha(f): return hashlib.sha256(open(f"{D}/{f}.pdf", "rb").read()).hexdigest()
def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def blocks(f):
    t = subprocess.run(["pdftotext", "-layout", f"{D}/{f}.pdf", "-"], capture_output=True, text=True, check=True).stdout
    cur, out = None, []
    for ln in t.splitlines():
        if "Office of the Chairman" in ln or ln.strip().startswith(("S.No.", "No.", "MBBS & BDS", "Provisional")):
            if cur: out.append(cur); cur = None
            continue
        if SNO.match(ln):
            if cur: out.append(cur)
            cur = [ln]
        elif cur is not None and ln.strip(): cur.append(ln)
    if cur: out.append(cur)
    return out

def records(f):
    recs, bad = [], []
    for b in blocks(f):
        hit = [(i, G.search(l)) for i, l in enumerate(b) if G.search(l)]
        if len(hit) != 1: bad.append(b); continue
        i, m = hit[0]
        x = m.start(6)
        col = m.group(6)
        for j, l in enumerate(b):
            if j != i and len(l) > x - 3 and l[x - 3:].strip(): col += " " + l[x - 3:].strip()
        cm = re.match(r"^(MBBS|BDS),\s*(.*?)\s*\(([^()]*?)\.?\s*Seat\)", re.sub(r"\s+", " ", col))
        if not cm: bad.append(b); continue
        recs.append(dict(cat=f"{m.group(1)} {m.group(2)}", air=int(m.group(5)), course=cm.group(1),
                         college=cm.group(2).strip(" ,"), seat=cm.group(3).strip().rstrip(".") + ". Seat"))
    return recs, bad

def groups(f):
    g = {}
    recs, bad = records(f)
    for r in recs:
        k = (r["course"], norm(r["college"]), r["seat"], r["cat"])
        a = g.setdefault(k, [0, 10**9, 0]); a[0] = max(a[0], r["air"]); a[1] = min(a[1], r["air"]); a[2] += 1
    return g, recs, bad
