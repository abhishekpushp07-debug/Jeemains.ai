"""Phase 128 REQ-12812 (root's iteration-132 rule): full-row check of every served TN value by a second reader that takes its columns
from each page's own header - poppler `pdftotext -bbox` word boxes (independent of the pdfplumber table build), x bands from the
header words SNO / GRANK / COMMUNITY / T.MARK / ALLOTTED (FROM) / ALLOTTED (TO) / CATEGORY / Status as printed on that page.
    cd /app/backend && nice -n 12 prlimit --as=2500000000 python3 /app/memory/product/phase128/fullcheck128.py"""
import gzip
import html
import json
import re
import subprocess
import sys
from collections import defaultdict

sys.path.insert(0, "/app/memory/product/phase127")
sys.path.insert(0, "/app/memory/product/phase128")
from fullcheck127 import compare  # noqa: E402
from tn128 import FILES  # noqa: E402

W = re.compile(r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="[\d.]+">([^<]*)</word>')
d = json.loads(gzip.open("/app/backend/data/rank/neet_state/TN.json.gz", "rt", encoding="utf-8").read())
code = {v["official"]: k for k, v in d["colleges"].items()}
RK = {"Round 1": "R1", "Round 2": "R2", "Round 3": "R3", "Stray Round": "STRAY"}
printed = defaultdict(lambda: ["", "", 0])
heads = {}
import pdfplumber  # noqa: E402  (geometry only: the table's ruled borders; every text value comes from poppler)


def cluster(vals):
    out = []
    for v in sorted(vals):
        if not out or v - out[-1] > 2:
            out.append(v)
    return out


for fkey, quota, label, fn, dated in FILES:
    pdf = f"/tmp/p128/TN_{fn}"
    seen = set()
    with pdfplumber.open(pdf) as P:
        n = len(P.pages)
        for f in range(1, n + 1, 25):
            out = subprocess.run(["pdftotext", "-bbox", "-f", str(f), "-l", str(min(n, f + 24)), pdf, "-"], capture_output=True, text=True).stdout
            for pi, page in enumerate(out.split("<page ")[1:]):
                pg = P.pages[f - 1 + pi]
                vx = cluster([e["x0"] for e in pg.edges if e["orientation"] == "v"])
                hy = cluster([e["top"] for e in pg.edges if e["orientation"] == "h"])
                pg.flush_cache()
                ws = [(float(x), float(y), float(x2), html.unescape(t)) for x, y, x2, t in W.findall(page)]
                if len(vx) < 4 or len(hy) < 3:
                    continue
                cells = defaultdict(list)  # (row band, column band) -> words in reading order
                for x, y, x2, t in ws:
                    cx, cy = (x + x2) / 2, y + 4
                    ci = next((i for i in range(len(vx) - 1) if vx[i] <= cx < vx[i + 1]), None)
                    ri = next((i for i in range(len(hy) - 1) if hy[i] <= cy < hy[i + 1]), None)
                    if ci is not None and ri is not None:
                        cells[(ri, ci)].append((y, x, t))
                txt = lambda ri, ci: [" ".join(t for y, x, t in sorted(g)) for g in [[w for w in cells.get((ri, ci), [])]]][0]
                # the header row: the band holding "SNO"; each column is named by the header words printed inside it
                hr = next((ri for (ri, ci), v in cells.items() if any(t == "SNO" for y, x, t in v)), None)
                if hr is None:
                    continue
                name = {}
                for ci in range(len(vx) - 1):
                    h = txt(hr, ci).upper()
                    if h:
                        name[re.sub(r"ALLOTTED ", "", h)] = ci
                seen.add(" | ".join(k for k, _ in sorted(name.items(), key=lambda kv: kv[1])))
                for ri in range(hr + 1, len(hy) - 1):
                    sno, gr = txt(ri, name["SNO"]), txt(ri, name["GRANK"])
                    if not (sno.isdigit() and re.match(r"^\d+[A-Z]?$", gr)):  # tie ranks print a suffix (701A)
                        continue
                    to = sorted(cells.get((ri, name["TO"]), []))
                    if not to:
                        continue
                    lines = defaultdict(list)
                    for y, x, t in to:
                        lines[round(y)].append((x, t))
                    ls = [" ".join(t for x, t in sorted(v)) for _, v in sorted(lines.items())]
                    m = re.match(r"^(?:([A-Z0-9]+)_)?(MBBS|BDS)\s*\(([^)]*)\)$", ls[0])
                    if not m:
                        continue
                    college = re.sub(r"\s+", " ", " ".join(ls[1:])).strip()
                    comm = txt(ri, name["COMMUNITY"]) if "COMMUNITY" in name else ""
                    cat = txt(ri, name["CATEGORY"]) if "CATEGORY" in name else ""
                    cat = re.sub(r"\s+", " ", cat).strip() or "-"
                    pre, course = m.group(1) or "", m.group(2)
                    if fkey.startswith("G75"):
                        q, c = "7.5 % Govt school reservation", comm if cat == "-" else cat
                    elif fkey.startswith("GQ"):
                        q, c = "Government Quota" + (" · A1 (ESIC)" if pre == "A1" else ""), comm if cat == "-" else cat
                    else:
                        q, c = "Management Quota" + (" · NRI" if pre == "NRI" else ""), cat if cat != "-" else ("NRI" if pre == "NRI" else "Management Quota")
                    a = printed[(code.get(college, f"?{college}"), course, q, c, RK[label])]
                    key = lambda r: (int(re.match(r"\d+", r).group(0)), r.lstrip("0123456789"))
                    a[0] = gr if not a[2] or key(gr) > key(a[0]) else a[0]
                    a[1] = gr if not a[2] or key(gr) < key(a[1]) else a[1]
                    a[2] += 1
    heads[fkey] = sorted(seen)
    print(fkey, heads[fkey], flush=True)
# every SERVED value, as the API sends it to the app (iteration 114): each course x seat type, with printed_ranks from the response
import httpx  # noqa: E402
served = {}
for course in ("MBBS", "BDS"):
    for cat in d["categories"]:
        j = httpx.get("http://localhost:8001/api/rank/neet/state", params={"state": "TN", "course": course, "category": cat}, timeout=30).json()
        if j["status"] != "ok":
            continue
        pr = j.get("printed_ranks", {})
        for r in j["rows"]:
            served[tuple(r[:5])] = (*pr.get("|".join(map(str, r[:5])), [str(r[5]), str(r[6])]), r[7])
assert len(served) == len(d["rows"]), (len(served), len(d["rows"]))
res = {}
for rk in RK.values():
    res[rk] = compare({k: v for k, v in served.items() if k[4] == rk}, {k: tuple(v) for k, v in printed.items() if k[4] == rk})
res["headers"] = heads
json.dump(res, open("/app/memory/product/phase128/fullcheck.json", "w"), indent=1, ensure_ascii=False)
print({k: (v["served"], v["printed"], v["mismatches"]) for k, v in res.items() if k != "headers"})
for k, v in res.items():
    if k != "headers" and v["mismatches"]:
        print(k, v["examples"][:4])
