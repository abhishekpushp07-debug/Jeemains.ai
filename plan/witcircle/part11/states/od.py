"""Phase 1.2 pocket 22: Odisha (OJEE, state quota MBBS/BDS) allotment lists 2025-2026.

Discovery: odishajee.com/news_document/ (OJEE's own notice files; the live news page for 2026, the Internet Archive's copies
of the same official addresses for 2025: data/od/cdx_news.json) and ojee.nic.in's MBBS/BDS page (official CDN). 2024 and
the 2025 first round are in neither: listed as gaps, never filled in.

Lists print NEET AIR and the common state rank. Round 1 (and 2025's revised round 2 and round 3) give one seat per row;
2026 round 2 prints round 1 | round 2 side by side, the final round 3 rounds 1 | 2 | 3 with "Withdraw" between; the stray
upgradation and physical stray lists give that round's seats with remarks. Every round block is kept as printed
(quota, allotted category, institute, course, status); which block is the seat after the round is od_cut.py's.
Application numbers are read past, never stored.
Read A: PyMuPDF's table finder. Read B: pdfplumber's tables. Both: columns named by their headings (over two or three
heading lines; "ROUND n" over its block). They must agree row for row.

Run: python3 od.py [again] [doc=<id> ...]   (rows in data/od/, summary in data/od/summary.json)
"""
import gzip
import json
import re
import sys
from pathlib import Path

import pdfplumber
import pymupdf
import requests
import urllib3

urllib3.disable_warnings()
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "od"
CACHE = OUT / "pdf"
NEWS = "https://odishajee.com/news_document/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
MERIT = {2025: ["MBBS_SRANK_2nd_RND_FInal_387.pdf", "MBBS_SRANK_SVR_121125_420.pdf", "MBBS_SRANK_SVR_131125_424.pdf",
                "MBBS_SRANK_SVR_141125_429.pdf"]}  # state merit lists: application no. -> NEET AIR
LISTS = [  # (id, year, round, file on odishajee.com/news_document/)
    ("od_2025_R2", 2025, "R2", "Revised_Alotment_2ndRND_20-09-2025_2_393.pdf"),
    ("od_2025_R3_PROV", 2025, "R3-PROV", "MBBS_3rd_Round_28_10_25_at_9_pm_410.pdf"),
    ("od_2026_R1", 2026, "R1", "Provisioanl_allotment_1_513.pdf"),
    ("od_2026_R2", 2026, "R2", "Provisional_allotment_RND2_fnl_531.pdf"),
    ("od_2026_R3_PROV", 2026, "R3-PROV", "Provisional_allotment_RND3_554.pdf"),
    ("od_2026_R3", 2026, "R3", "FINAL_ALLOTMENT_RND3_10102026_559.pdf"),
    ("od_2026_STRAY", 2026, "STRAY", "STRAY_UPGRADATION_ALLOTMENT_F_570.pdf"),
    ("od_2026_SPOT", 2026, "SPOT", "notice_allotment_26_spot_633_577.pdf"),
]
ROLE = [(r"^slno", "sno"), (r"appl|applicationn|appno", "app"), (r"^neet(rank|air|allindiarank)$", "air"),
        (r"^staterank$", "srank"), (r"^candidatecategory$", "ccat"), (r"^subcategory$", "sub"),
        (r"institute", "inst"), (r"^(course|branchprogram)$", "course"), (r"quota$", "quota"),
        (r"^allot+edcategory$", "acat"), (r"^category$", "cat"), (r"^(status|remarks?)$", "status"),
        (r"^withdraw$", "withdraw"), (r"^(domicile|date.*)$", None)]
BLOCK = ("inst", "course", "quota", "acat", "status")


def cell(c):
    return " ".join((c or "").split())


def header(rows):
    """Heading lines (all before the first numbered row) -> [(role, round block)] per column, or None."""
    n = max(len(r) for r in rows)
    texts, blocks = [[] for _ in range(n)], [None] * n
    for r in rows:
        cs = [cell(r[i]) if i < len(r) else "" for i in range(n)]
        if any(re.fullmatch(r"ROUND\s*\d", c, re.I) for c in cs):  # "ROUND n" over its block, up to the next heading
            label = None
            for i, c in enumerate(cs):
                m = re.fullmatch(r"ROUND\s*(\d)", c, re.I)
                label = f"R{m.group(1)}" if m else (label if not c else None)
                blocks[i] = label
                if c and not m:
                    texts[i].append(c)
            continue
        for i, c in enumerate(cs):
            if c:
                texts[i].append(c)
    out = []
    for i in range(n):
        last = texts[i][-1].upper() if texts[i] else ""
        if last in ("GC", "PC", "EX"):
            out.append(("sub:" + last, None))
            continue
        k = re.sub(r"[^a-z]", "", " ".join(texts[i]).lower())
        out.append((next((f for pat, f in ROLE if re.search(pat, k)), "?" + k) if k else None, blocks[i]))
    roles = [r for r, _ in out]
    if not ("air" in roles or "srank" in roles) or "inst" not in roles and "course" not in roles:
        return None
    has_acat = "acat" in roles
    return [(("acat" if b or not has_acat else "ccat") if r == "cat" else r, b) for r, b in out]


def read(tables_of, n_pages):
    """-> rows, odd. A row: sno, air, srank, ccat, sub, blocks [{round, inst, course, quota, acat, status}], withdraw, page."""
    rows, odd, fs = [], [], None
    for pno in range(n_pages):
        for t in tables_of(pno):
            first = next((i for i, r in enumerate(t) if cell(r[0])[:1].isdigit() or any(
                re.fullmatch(r"\d{12}", cell(c)) for c in r)), len(t))
            if first:
                h = header(t[:first])
                if h:
                    fs = h
                    unknown = [f for f, _ in fs if f and f.startswith("?")]
                    if unknown:
                        odd.append(f"page {pno + 1}: unknown heading {unknown}")
            for raw in t[first:]:
                cs = [cell(c) for c in raw]
                if not any(cs):
                    continue
                if fs is None:
                    odd.append(f"page {pno + 1}: a row before any heading")
                    continue
                if len(cs) != len(fs):
                    odd.append(f"page {pno + 1}: row of {len(cs)} cells, heading {len(fs)}: {cs[:3]}")
                    continue
                r = {"sno": None, "air": None, "srank": None, "ccat": "", "sub": [], "blocks": [], "withdraw": [], "page": pno + 1}
                blocks = {}
                for (f, b), c in zip(fs, cs):
                    if f is None:
                        continue
                    if f == "app":  # matched in memory to the merit list's NEET rank (2025 lists print none), then dropped
                        r["app"] = c
                        continue
                    if f.startswith("sub:"):
                        if c:
                            r["sub"].append(c)
                    elif f in BLOCK:
                        blocks.setdefault(b, {"round": b, **{k: "" for k in BLOCK}})[f] = c
                    elif f == "withdraw":
                        r["withdraw"].append(c)
                    elif f in ("sno", "air", "srank"):
                        if re.fullmatch(r"\d+(\.\d+)?", c):
                            r[f] = float(c) if "." in c else int(c)
                        elif c:
                            odd.append(f"page {pno + 1}: {f} = {c!r}")
                    elif f == "ccat":
                        r["ccat"] = c
                    else:
                        odd.append(f"page {pno + 1}: column {f}")
                r["blocks"] = list(blocks.values())
                rows.append(r)
    return rows, odd


def fetch(name):
    f = CACHE / name
    if f.exists():
        return f.read_bytes()
    data = S.get(NEWS + name, timeout=150, verify=False).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def source(name):
    """The official address, or the Internet Archive's copy of it when that is where the file came from."""
    s = CACHE / (name + ".src.json")
    if s.exists():
        x = json.loads(s.read_text())
        return f"http://web.archive.org/web/{x['ts']}/{x['url']}"
    return NEWS + name


def wayback(name):
    """Fetch an OJEE file no longer on its site from the Internet Archive's copy of the official address."""
    f = CACHE / name
    if not f.exists():
        cdx = json.loads((OUT / "cdx_news.json").read_text())
        for u, ts, _ in sorted((x for x in cdx if x[0].endswith("/" + name)), key=lambda x: x[1], reverse=True):
            a = S.get(f"http://web.archive.org/web/{ts}id_/{u}", timeout=180)
            if a.content[:4] == b"%PDF":
                f.write_bytes(a.content)
                (CACHE / (name + ".src.json")).write_text(json.dumps({"url": u, "ts": ts}))
                break
    return fetch(name)


def merit_air(year):
    """{application no.: NEET AIR} from that year's state merit lists (read in memory; numbers never stored)."""
    out, clash = {}, 0
    for name in MERIT.get(year, []):
        data = wayback(name)
        if data[:4] != b"%PDF":
            continue
        doc = pymupdf.open(stream=data)
        cols = None
        for p in doc:
            for t in p.find_tables().tables:
                for raw in t.extract():
                    cs = [re.sub(r"[^a-z0-9]", "", cell(c).lower()) for c in raw]
                    if "appno" in cs and "neetair" in cs:
                        cols = cs.index("appno"), cs.index("neetair")
                        continue
                    if cols and re.fullmatch(r"\d{12}", cs[cols[0]]) and cs[cols[1]].isdigit():
                        a, air = cs[cols[0]], int(cs[cols[1]])
                        clash += a in out and out[a] != air
                        out[a] = air
    return out, clash


def checks(rows):
    out = []
    airs = [r["air"] for r in rows]
    if len(set(airs)) != len(airs):
        out.append(f"{len(airs) - len(set(airs))} NEET ranks listed twice")
    if any(not r["blocks"] for r in rows):
        out.append("a row with no seat columns")
    return out


def main():
    d = db()
    args = sys.argv[1:]
    again = "again" in args
    only = {a[4:] for a in args if a.startswith("doc=")}
    OUT.mkdir(parents=True, exist_ok=True)
    sf = OUT / "summary.json"
    summary = json.loads(sf.read_text()) if sf.exists() else []
    done = {s["doc"] for s in summary}
    airs = {}
    for _id, year, rnd, name in LISTS:
        if (only and _id not in only) or (_id in done and not again and not only):
            continue
        data = wayback(name)
        if data[:4] != b"%PDF":
            print(_id, "NOT A PDF", flush=True)
            continue
        doc = pymupdf.open(stream=data)
        title = " ".join(" ".join(doc[0].get_text().split()[:60]).split())[:300]
        keep(d, _id, {"name": title, "url": source(name)}, "result", year, "Odisha", data)
        a, odd_a = read(lambda i: [x.extract() for x in doc[i].find_tables().tables], len(doc))
        with pdfplumber.open(CACHE / name) as pl:
            b, odd_b = read(lambda i: pl.pages[i].extract_tables(), len(pl.pages))
        same = a == b and len(a) > 0 and not odd_a and not odd_b
        diff = json.loads(json.dumps([tuple({k: v for k, v in r.items() if k != "app"} for r in xy)
                                      for xy in zip(a, b) if xy[0] != xy[1]][:5]))  # as read, before any rank is filled in
        if any(r["air"] is None for r in a):
            if year not in airs:
                airs[year] = merit_air(year)
            air_of, clash = airs[year]
            for r in a:
                if r["air"] is None:
                    r["air"], r["air_from"] = air_of.get(r.get("app")), "state merit list (application no.)"
        own = checks(a)
        if year in airs and airs[year][1]:
            own.append(f"{airs[year][1]} application nos. with two NEET ranks across the merit lists")
        if any(r["air"] is None for r in a):
            own.append(f"{sum(r['air'] is None for r in a)} rows whose application no. is on no merit list")
        for r in a + b:
            r.pop("app", None)
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
            for row in a:
                f.write(json.dumps(dict(row, round=rnd)) + "\n")
        s = {"doc": _id, "year": year, "round": rnd, "title": title, "url": source(name), "pages": len(doc), "rows": len(a),
             "rows_b": len(b), "reads_agree": same, "checks": own, "odd_a": odd_a[:10], "odd_b": odd_b[:10],
             "n_odd": [len(odd_a), len(odd_b)], "diff": diff}
        summary = [x for x in summary if x["doc"] != _id] + [s]
        sf.write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)}, odd {len(odd_a)}/{len(odd_b)})",
              own or "", flush=True)


if __name__ == "__main__":
    main()
