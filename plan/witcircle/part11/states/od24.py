"""Phase 1.2 pocket 22 (2024): Odisha (OJEE) 2024 MBBS/BDS - the consolidated admitted list after the spot / stray round.

Found 14 Dec 2026 on OJEE's own file store (ojee.nic.in's S3WaaS CDN, cdnbbsr.s3waas.gov.in/s36832a7.../uploads/), by
web search (the MBBS/BDS page does not link them):
- 2024/11/2024110362.pdf: No. OJEE/0620, 03-11-2024, "Consolidated admission for MBBS/BDS after spot/stray counselling":
  college, NEET application no., branch, NEET All India Rank, allotted category, admitted during (WEB / SPOT/STRAY).
- 2024/11/2024110638.pdf: the same list as re-issued on 06-11-2024 (file dated so; two spot seats re-filled): used.
- 2024/11/2024110373.pdf: No. OJEE/0619, the spot / stray round's own admitted list: the first list's SPOT/STRAY rows must
  equal it.
- 2024/08/2024082595.pdf, 2024/09/2024092459.pdf, 2024/10/2024101663.pdf, 2024/10/2024102359.pdf: the round 1-3 lists
  (state common rank only): read by od.py, the NEET AIR taken from the state merit lists by application no.
Read A: PyMuPDF's table finder; read B: pdfplumber's tables; every cell used must agree. Application numbers are compared
in memory and never stored.

Run: python3 od24.py   (rows in data/od/od_2024_FINAL*.jsonl.gz, summary in data/od/summary24.json)
"""
import collections
import gzip
import json
import sys
from pathlib import Path

import pdfplumber
import pymupdf
import requests

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402
from readhelp import plumb  # noqa: E402

OUT = Path(__file__).parent / "data" / "od"
CACHE = OUT / "pdf"
CDN = "https://cdnbbsr.s3waas.gov.in/s36832a7b24bc06775d02b7406880b93fc/uploads/"
FINAL = [("od_2024_FINAL_0311", "2024/11/2024110362.pdf", "OJEE/0620 (03-11-2024): consolidated admission for MBBS/BDS after "
          "spot/stray counselling"),
         ("od_2024_FINAL", "2024/11/2024110638.pdf", "OJEE: consolidated admission for MBBS/BDS after spot/stray counselling, "
          "re-issued 06-11-2024")]
SPOT = ("od_2024_SPOT_LIST", "2024/11/2024110373.pdf", "OJEE/0619 (03-11-2024): admitted during the spot/stray round")


def fetch(path):
    f = CACHE / ("cdn_" + path.replace("/", "_"))
    if not f.exists():
        data = requests.get(CDN + path, timeout=120, headers={"User-Agent": "Mozilla/5.0 (Witcircle college data)"}).content
        assert data[:4] == b"%PDF", path
        f.write_bytes(data)
    return f


def cell(c):
    return " ".join(str(c or "").split())


def rows_of(tables_of, n, width):
    """Rows whose first cell is a serial, with the page."""
    out, odd = [], []
    for pno in range(n):
        for t in tables_of(pno):
            for r in t:
                cs = [cell(c) for c in r]
                if not cs or not cs[0].isdigit():
                    continue
                if len(cs) != width:
                    odd.append(f"page {pno + 1}: {len(cs)} cells {cs[:2]}")
                    continue
                out.append(cs + [pno + 1])
    return out, odd


def read(f, width):
    doc = pymupdf.open(f)
    a, odd_a = rows_of(lambda i: [t.extract() for t in doc[i].find_tables().tables], len(doc), width)
    with pdfplumber.open(f) as pl:
        b, odd_b = rows_of(lambda i: plumb(pl, i, lambda p: p.extract_tables()), len(pl.pages), width)
    return doc, a, b, odd_a + odd_b


def checks(rows):
    out, n, last = [], 0, None
    for r in rows:  # serial 1..n within each college
        n = n + 1 if r[1] == last else 1
        if int(r[0]) != n:
            out.append(f"serial {r[0]} at {r[1]}, expected {n}")
            break
        last = r[1]
    airs = [r[4] for r in rows]
    if len(set(airs)) != len(airs):
        out.append("an AIR listed twice")
    if any(not (r[4].isdigit() and r[3] in ("MBBS", "BDS") and r[5] and r[1] and r[6] in ("WEB", "SPOT/STRAY")) for r in rows):
        out.append("a row without AIR / course / category / college / round")
    return out


def main():
    d = db()
    summary, spot_first = [], None
    _id, path, title = SPOT
    f = fetch(path)
    keep(d, _id, {"name": title, "url": CDN + path}, "admitted", 2024, "Odisha", f.read_bytes())
    _, sa, sb, odd = read(f, 6)
    spot = collections.Counter((r[1], r[2], r[3], r[4]) for r in sa)  # application no., branch, category, AIR
    spot_ok = sa == sb and not odd and len(sa) > 0
    for _id, path, title in FINAL:
        f = fetch(path)
        keep(d, _id, {"name": title, "url": CDN + path}, "admitted", 2024, "Odisha", f.read_bytes())
        doc, a, b, odd = read(f, 7)
        same = a == b and not odd and len(a) > 0
        own = checks(a)
        if _id == "od_2024_FINAL_0311":
            got = collections.Counter((r[2], r[3], r[5], r[4]) for r in a if r[6] == "SPOT/STRAY")
            spot_first = {"equal": got == spot, "list_reads_agree": spot_ok, "rows": sum(spot.values()),
                          "only_consolidated": sum((got - spot).values()), "only_spot_list": sum((spot - got).values())}
            if got != spot or not spot_ok:
                own.append(f"SPOT/STRAY rows differ from OJEE/0619's list: {spot_first}")
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as g:
            for r in a:
                g.write(json.dumps({"sno": int(r[0]), "inst": r[1], "course": r[3], "air": int(r[4]) if r[4].isdigit() else None,
                                    "acat": r[5], "during": r[6], "page": r[7]}) + "\n")
        summary.append({"doc": _id, "year": 2024, "url": CDN + path, "pages": len(doc), "rows": len(a), "rows_b": len(b),
                        "reads_agree": same, "checks": own, "odd": odd[:5],
                        "during": dict(collections.Counter(r[6] for r in a)),
                        "diff": [(x[1:2] + x[3:], y[1:2] + y[3:]) for x, y in zip(a, b) if x != y][:5]})
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd)})", own, flush=True)
    first = {r[2]: r for r in read(fetch(FINAL[0][1]), 7)[1]}
    later = {r[2]: r for r in read(fetch(FINAL[1][1]), 7)[1]}
    change = {"left_out_in_reissue": [first[k][1:2] + first[k][3:7] for k in first.keys() - later.keys()],
              "new_in_reissue": [later[k][1:2] + later[k][3:7] for k in later.keys() - first.keys()],
              "changed": sum(1 for k in first.keys() & later.keys() if first[k][1:7] != later[k][1:7] and first[k][3:7] != later[k][3:7])}
    (OUT / "summary24.json").write_text(json.dumps({"lists": summary, "spot_check": spot_first, "reissue": change}, indent=1))
    print("spot check", spot_first, "reissue", change)


if __name__ == "__main__":
    main()
