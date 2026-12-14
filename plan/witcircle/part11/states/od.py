"""Phase 1.2 pocket 22: Odisha (OJEE, state quota MBBS/BDS) allotment lists 2025-2026.

Discovery: odishajee.com/news_document/ (OJEE's own notice files; the live news page for 2026, the Internet Archive's copies
of the same official addresses for 2025: data/od/cdx_news.json) and ojee.nic.in's MBBS/BDS page (official CDN). 2024: on
ojee.nic.in's file store (cdnbbsr.s3waas.gov.in/.../uploads/YYYY/MM/), found by trying the store's dated file names over the
counselling's weeks (Aug-Nov 2024): rounds 1-3 provisional, round 3 final, and the state merit lists. The 2025 first round
is in none: listed as a gap, never filled in.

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
from readhelp import plumb  # noqa: E402

OUT = Path(__file__).parent / "data" / "od"
CACHE = OUT / "pdf"
NEWS = "https://odishajee.com/news_document/"
CDN = "https://cdnbbsr.s3waas.gov.in/s36832a7b24bc06775d02b7406880b93fc/uploads/"  # ojee.nic.in's S3WaaS file store
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
MERIT = {2025: ["MBBS_SRANK_2nd_RND_FInal_387.pdf", "MBBS_SRANK_SVR_121125_420.pdf", "MBBS_SRANK_SVR_131125_424.pdf",
                "MBBS_SRANK_SVR_141125_429.pdf"],  # state merit lists: application no. -> NEET AIR
         2024: ["cdn:2024/08/2024082156.pdf", "cdn:2024/08/2024082539.pdf",  # final state merit list 20-08-2024, re-issue
                "cdn:2024/09/2024091180.pdf",  # No. OJEE/0481 (11-09-2024): revised list with the 2nd round's new registrants
                "cdn:2024/10/2024101043.pdf"]}  # 10-10-2024: revised list for the 3rd round (its twin 2024101095 prints names: not kept)
LISTS = [  # (id, year, round, file on odishajee.com/news_document/, or "cdn:" + path on ojee.nic.in's file store)
    ("od_2024_R1_PROV", 2024, "R1-PROV", "cdn:2024/08/2024082595.pdf"),  # 25-08-2024 (the final of 27-08 is per candidate)
    ("od_2024_R2_PROV", 2024, "R2-PROV", "cdn:2024/09/2024092459.pdf"),  # 24-09-2024
    ("od_2024_R3_PROV", 2024, "R3-PROV", "cdn:2024/10/2024101663.pdf"),  # No. OJEE/0566, 16-10-2024 (2024101645: same, a typo)
    ("od_2024_R3", 2024, "R3", "cdn:2024/10/2024102359.pdf"),  # No. OJEE/0587, 23-10-2024: final allotted / reported after round 3
    # No. OJEE/0465, 26-08-2025: candidates who took provisional admission / reported after round 1 (state rank, no AIR)
    ("od_2025_R1", 2025, "R1", "cdn:2025/08/202508281363731418.pdf"),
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
        (r"^state(common)?rank$", "srank"), (r"^candidatecategory$", "ccat"), (r"^subcategory$", "sub"),
        (r"^sgs$", "sub:SGS"),  # 2024 round 2: "SGS" (Govt. school quota) column, "NA" when not
        (r"institute", "inst"), (r"^(course|branchprogram|programme)$", "course"), (r"quota$", "quota"),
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
            if c and not re.match(r"(?i)(date\s*:|no\.\s*ojee|odisha joint entrance)", c):  # the notice's number / date / title line sits over a column on some pages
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
                        if c and not (f == "sub:SGS" and c == "NA"):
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


def local(name):
    return CACHE / (("cdn_" + name[4:].replace("/", "_")) if name.startswith("cdn:") else name)


def fetch(name):
    f = local(name)
    if f.exists():
        return f.read_bytes()
    data = S.get(CDN + name[4:] if name.startswith("cdn:") else NEWS + name, timeout=150, verify=False).content
    if data[:4] == b"%PDF":
        CACHE.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)
    return data


def source(name):
    """The official address, or the Internet Archive's copy of it when that is where the file came from."""
    if name.startswith("cdn:"):
        return CDN + name[4:]
    s = CACHE / (name + ".src.json")
    if s.exists():
        x = json.loads(s.read_text())
        return f"http://web.archive.org/web/{x['ts']}/{x['url']}"
    return NEWS + name


def wayback(name):
    """Fetch an OJEE file no longer on its site from the Internet Archive's copy of the official address."""
    f = local(name)
    if not f.exists() and not name.startswith("cdn:"):
        cdx = json.loads((OUT / "cdx_news.json").read_text())
        for u, ts, _ in sorted((x for x in cdx if x[0].endswith("/" + name)), key=lambda x: x[1], reverse=True):
            a = S.get(f"http://web.archive.org/web/{ts}id_/{u}", timeout=180)
            if a.content[:4] == b"%PDF":
                f.write_bytes(a.content)
                (CACHE / (name + ".src.json")).write_text(json.dumps({"url": u, "ts": ts}))
                break
    return fetch(name)


def merit_air(year, d=None):
    """{application no.: NEET AIR} from that year's state merit lists (read in memory; numbers never stored), the count of
    numbers given two different AIRs, and {application no.: state rank} where the list prints it (2024: the allotment
    lists print only that rank, which must then be the same number's). Each list is kept as a document (kind merit-list)
    when d is given: the audit follows a rank back to it."""
    out, clash, srank = {}, 0, {}
    for name in MERIT.get(year, []):
        data = wayback(name)
        if data[:4] != b"%PDF":
            continue
        if d is not None:
            if name.startswith("cdn:"):
                src = {"name": "OJEE state merit list MBBS/BDS " + str(year), "url": CDN + name[4:]}
            else:
                via = json.loads((CACHE / (name + ".src.json")).read_text())
                src = {"name": name, "url": via["url"], "via": f"http://web.archive.org/web/{via['ts']}id_/{via['url']}"}
            keep(d, "od_merit_" + re.sub(r"[^A-Za-z0-9]+", "_", name[:-4])[:60], src, "merit-list", year, "Odisha", data)
        doc = pymupdf.open(stream=data)
        cols = None
        for p in doc:
            for t in p.find_tables().tables:
                for raw in t.extract():
                    cs = [re.sub(r"[^a-z0-9]", "", cell(c).lower()) for c in raw]
                    if ("appno" in cs or "applicationno" in cs) and "neetair" in cs:
                        cols = (cs.index("appno") if "appno" in cs else cs.index("applicationno"), cs.index("neetair"),
                                next((cs.index(k) for k in ("stateair", "staterank") if k in cs), None))
                        continue
                    if cols and re.fullmatch(r"\d{12}", cs[cols[0]]) and cs[cols[1]].isdigit():
                        a, air = cs[cols[0]], int(cs[cols[1]])
                        clash += a in out and out[a] != air
                        out[a] = air
                        sr = cell(raw[cols[2]]) if cols[2] is not None else ""
                        if re.fullmatch(r"\d+(\.\d+)?", sr):  # "5160.1": a candidate placed after rank 5160 on a revised list
                            sr = float(sr) if "." in sr else int(sr)
                            clash += a in srank and srank[a] != sr
                            srank[a] = sr
    return out, clash, srank


def checks(rows):
    out = []
    airs = [r["air"] for r in rows if r["air"] is not None]  # a row with no rank is counted below, not here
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
        with pdfplumber.open(local(name)) as pl:
            b, odd_b = read(lambda i: plumb(pl, i, lambda p: p.extract_tables()), len(pl.pages))
        same = a == b and len(a) > 0 and not odd_a and not odd_b
        diff = json.loads(json.dumps([tuple({k: v for k, v in r.items() if k != "app"} for r in xy)
                                      for xy in zip(a, b) if xy[0] != xy[1]][:5]))  # as read, before any rank is filled in
        if any(r["air"] is None for r in a):
            if year not in airs:
                airs[year] = merit_air(year, d)
            air_of, clash, srank_of = airs[year]
            for r in a:
                if r["air"] is None:
                    r["air"], r["air_from"] = air_of.get(r.get("app")), "state merit list (application no.)"
        own = checks(a)
        if year in airs and airs[year][1]:
            own.append(f"{airs[year][1]} application nos. with two NEET ranks (or state ranks) across the merit lists")
        if any(r["air"] is None for r in a):
            own.append(f"{sum(r['air'] is None for r in a)} rows whose application no. is on no merit list")
        if year in airs and airs[year][2]:  # the state rank printed on the allotment list must be the merit list's
            off = sum(1 for r in a if r.get("app") in airs[year][2] and r["srank"] != airs[year][2][r["app"]])
            if off:
                own.append(f"{off} rows whose state rank is not the merit list's for that application no.")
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
