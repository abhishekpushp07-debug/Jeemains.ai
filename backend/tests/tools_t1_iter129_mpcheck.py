"""T1 iter P129: independent header-driven reader of DME MP opening/closing PDFs (poppler -bbox word coordinates).
Columns are located from each page's rotated header words (x position), values assigned to nearest header column by x.
Compares every served row of GET /api/rank/neet/state?state=MP (all courses) against the PDFs. No names stored/printed."""
import json, os, re, subprocess, sys, collections, requests
from dotenv import load_dotenv

load_dotenv('/app/mobile/.env')
BASE = os.environ['EXPO_PUBLIC_BACKEND_URL'].rstrip('/')
PDF = {"R1": "/tmp/p129/MP_6185511c35f4-.pdf", "R2": "/tmp/p129/MP_f583d2edc228-.pdf", "MOPUP": "/tmp/p129/MP_108b52bc9fa5-.pdf"}
HEAD = {  # first word(s) of each rotated header -> column
    "INST_CODE": "code", "INST_TYPE": "type", "INST_NAME": "name", "COURSE": "course",
    ("OPENING", "RANK"): "open", ("CLOSING", "RANK"): "close", ("OPENING", "SCORE"): "osc", ("CLOSING", "SCORE"): "csc",
    ("ALLOTTED", "CATEGORY/CLASS"): "cat", ("TOTAL", "ALLOTTED"): "total", ("MP", "STATUS"): "dom"}
W = re.compile(r'xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">([^<]*)<')


def pages(pdf):
    t = subprocess.run(["pdftotext", "-bbox", pdf, "-"], capture_output=True, text=True).stdout
    for pg in t.split("<page ")[1:]:
        yield [(float(a), float(b), float(c), float(d), e) for a, b, c, d, e in W.findall(pg)]


def read(pdf):
    out = []
    for words in pages(pdf):
        # rotated header words: tall & narrow (height > width)
        rot = [w for w in words if (w[3] - w[1]) > (w[2] - w[0]) * 1.2 and len(w[4]) > 1]
        bycol = collections.defaultdict(list)
        for w in rot:
            bycol[round((w[0] + w[2]) / 2)].append(w)
        cols = {}
        for x, ws in bycol.items():
            ws.sort(key=lambda w: -w[1])  # rotated bottom-to-top: largest y is first word
            txt = [w[4] for w in ws]
            for k, v in HEAD.items():
                if (isinstance(k, str) and txt[0] == k) or (isinstance(k, tuple) and txt[0] == k[0] and txt[-1] == k[1]):
                    cols[v] = x
        assert len(cols) == 11, (pdf, cols)
        flat = [w for w in words if w not in rot]
        anchors = sorted([w for w in flat if w[4] in ("MBBS", "BDS") and abs((w[0] + w[2]) / 2 - cols["course"]) < 20], key=lambda w: w[1])
        for a in anchors:
            row = sorted([w for w in flat if abs(w[1] - a[1]) < 3])
            rec = collections.defaultdict(list)
            for w in row:
                cx = (w[0] + w[2]) / 2
                if w[0] < cols["type"] - 20:
                    c = "code"
                elif w[0] < cols["type"] + 20 and w[2] < cols["name"] - 100:
                    c = "type"
                elif w[2] < cols["course"] - 12:
                    c = "name"
                else:
                    c = min(("course", "open", "close", "osc", "csc", "cat", "total", "dom"), key=lambda k: abs(cols[k] - cx))
                if c in ("osc", "csc", "total") and not w[4][0].isdigit():
                    c = "cat"  # left-aligned short category (e.g. NRI) sits nearer the score column
                if c == "type" and rec["type"]:
                    c = "name"
                rec[c].append(w[4])
            m = re.fullmatch(r"(\d+)(YES|NO|Y|N)", " ".join(rec.get("total", [])))
            if m and not rec.get("dom"):  # R2 prints total+domicile glued ("5Y")
                rec["total"], rec["dom"] = [m.group(1)], [m.group(2)]
            r = {k: " ".join(v) for k, v in rec.items()}
            r.pop("name", None)
            out.append(r)
    return out


def main():
    served = collections.defaultdict(dict)
    rows = []
    for course in ("MBBS", "BDS"):
        d = requests.get(f"{BASE}/api/rank/neet/state", params={"state": "MP", "course": course}, timeout=30).json()
        rows += d["rows"]
    for code, course, quota, cat, rnd, cl, op, n in rows:
        served[rnd][(code, course, quota, cat)] = (cl, op, n)
    res = {}
    for rnd, pdf in PDF.items():
        raw = read(pdf)
        groups = collections.defaultdict(list)
        types = collections.Counter()
        for r in raw:
            types[(r.get("type"), r.get("dom"))] += 1
            t = r["type"]
            q = f"{'GOVT' if t == 'GOVT' else 'Private' if t.upper() == 'PRIVATE' else t} · MP domicile {'YES' if r['dom'] in ('YES', 'Y') else 'NO'}"
            groups[(r["code"], r["course"], q, r["cat"])].append(r)
        mine = {}
        for k, rs in groups.items():
            mine[k] = (max(int(r["close"]) for r in rs), min(int(r["open"]) for r in rs), sum(int(r["total"]) for r in rs))
        dup = {k: rs for k, rs in groups.items() if len(rs) > 1}
        s = served.get(rnd, {})
        mism = [(k, mine.get(k), s.get(k)) for k in set(mine) | set(s) if mine.get(k) != s.get(k)]
        # duplicate analysis: does any printed column differ beyond ranks/scores/total?
        diffcols = collections.Counter()
        overlap = 0
        for k, rs in dup.items():
            for c in set().union(*rs):
                if len({r.get(c) for r in rs}) > 1:
                    diffcols[c] += 1
            iv = sorted((int(r["open"]), int(r["close"])) for r in rs)
            overlap += any(iv[i + 1][0] <= iv[i][1] for i in range(len(iv) - 1))
        res[rnd] = {"printed_rows": len(raw), "groups": len(mine), "served": len(s), "mismatches": len(mism),
                    "mismatch_examples": mism[:5], "dup_groups": len(dup), "dup_max_rows": max([len(v) for v in dup.values()] or [0]),
                    "dup_cols_that_differ": dict(diffcols), "dup_groups_overlapping_ranges": overlap, "types": {str(k): v for k, v in types.items()}}
        print(rnd, json.dumps(res[rnd], default=str))
    json.dump(res, open("/app/test_reports/pytest/t1_iter129_mpcheck.json", "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
