"""P130b tester helper: own parse of owner doc section 7 CSV + rules (sections 7/8)."""
import re, httpx
DOC = "/app/memory/product/phase125/owner_uploads/claude_closing_rank_ranges_11_states.txt"
API = "http://localhost:8001/api/rank/neet/state"
ST = "UP|GJ|KA|RJ|TN|MH|PB|WB|MP|BR|KL|DL"
CATS = ["UR", "OBC", "EWS", "SC", "ST"]

def r100(x): return int((x + 50) // 100 * 100)

def records():
    L = open(DOC, encoding="utf-8").read().splitlines()
    s = next(i for i, l in enumerate(L) if l.startswith("state,college,city") and ",cat3," in l) + 2
    e = next(i for i, l in enumerate(L) if l.startswith("8. UPDATED FINAL PROMPT"))
    buf = ""
    recs = []
    for l in L[s:e]:
        if re.match(rf"^({ST}),", l):
            if buf: recs.append(buf)
            buf = l
        else:
            # wrapped text: add a space only if both sides are letters (city/college names)
            sep = " " if buf and re.search(r"[A-Za-z]$", buf) and re.match(r"^[A-Za-z]", l) and not buf.endswith("-") else ""
            buf += sep + l
    recs.append(buf)
    out = []
    for r in recs:
        f = r.split(",")
        out.append(f)
    return out

def factor(rule):
    m = re.match(r"x([\d.]+)$", rule or ""); return float(m.group(1)) if m else None

def cells():
    """-> list of dict(state,college,city,course,quota,round,cat,lo,hi,rank_type) ; bad = records not 26 fields"""
    res, bad = [], []
    for f in records():
        if len(f) != 24: bad.append(f); continue
        st, col, city, typ, course, quota, rnd, tier, conf, rt, src, cat3, lor, hir = f[:14]
        v = f[14:]
        for i, c in enumerate(CATS):
            lo = int(v[2*i]) if v[2*i].strip() else None
            hi = int(v[2*i+1]) if v[2*i+1].strip() else None
            if lo is None and hi is not None and factor(lor): lo = r100(hi * factor(lor))
            if hi is None and lo is not None:
                if hir == "x1.35/x1.10": hi = r100(lo * (1.10 if c in ("SC", "ST") else 1.35))
                elif factor(hir): hi = r100(lo * factor(hir))
            if lo is None and hi is None: continue
            raw = (lo, hi)
            if rt == "STATE" and lo is not None and hi is not None:
                lo, hi = r100(lo * 11), r100(hi * 14.5)
            res.append(dict(state=st, college=col, city=city, course=course, quota=quota, round=rnd,
                            cat=c, cat3=cat3, lo=lo, hi=hi, raw=raw, rank_type=rt, tier=tier))
    return res, bad

def served(state, **p):
    return httpx.get(API, params={"state": state, **p}, timeout=30).json()

SLOT = {"SE": "OBC", "Backward Area": "OBC", "OBC-B": "OBC", "BC": "OBC", "MBC": "EWS", "EBC": "EWS"}
STATES = "UP GJ KA RJ TN MH PB WB MP BR KL DL".split()
def norm(s): return re.sub(r"[^a-z0-9]", "", s.lower())

def compare():
    csv, _ = cells()
    idx = {}
    for c in csv:
        idx.setdefault((c["state"], norm(c["college"] + c["city"]), c["course"], c["quota"], c["round"], c["cat"]), []).append(c)
    diffs, unmatched, n, by = [], [], 0, {}
    for s in STATES:
        for x in served(s).get("andaza") or []:
            n += 1; by[s] = by.get(s, 0) + 1
            k = (s, norm(x["college"]), x["course"], x["quota"], x["round"], SLOT.get(x["category"], x["category"]))
            m = idx.get(k)
            if not m: unmatched.append(k); continue
            c = m[0]
            if c["rank_type"] == "STATE":
                ok = (x["low"], x["high"]) == c["raw"] and (x.get("air_low"), x.get("air_high")) == (c["lo"], c["hi"])
            else:
                ok = (x["low"], x["high"]) == (c["lo"], c["hi"])
            if not ok: diffs.append((k, (x["low"], x["high"], x.get("air_low"), x.get("air_high")), (c["lo"], c["hi"], c["raw"])))
    return dict(n=n, by=by, diffs=diffs, unmatched=unmatched)
