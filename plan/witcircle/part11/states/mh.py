"""Phase 1.2 pocket 7: Maharashtra (State CET Cell) MBBS/BDS selection lists, 2024-2026, read two ways.

The CET Cell's lists are fixed-width text PDFs: Sr, AIR, NEET roll, CET form, name, gender, the candidate's category,
then the seat's quota and the selected college ("1103:GSMC MUMBAI"), or "Choice Not Available".
CAP rounds and the big stray rounds list everyone with the seat they hold after the round; small stray lists only the new
selections. Names, roll and form numbers are read past and never stored.

Read A: the text, cut at each page's own header columns (a word crossing a column edge stays in the column it starts in).
Read B: PyMuPDF's words, placed in columns by where each word starts against the header words' positions.
The two must agree row for row; differences are listed, never guessed.

Run: python3 mh.py [again]   (rows in data/mh/, summary in data/mh/summary.json)
"""
import gzip
import json
import re
import sys
from html import unescape
from pathlib import Path

import pymupdf
import requests
import urllib3

urllib3.disable_warnings()
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db, local  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "mh"  # on /app: /tmp is cleared by the environment
PORTALS = {2026: "https://medical2026.mahacet.org/NEET-UG-2026/login",
           2025: "https://medicalug2025.mahacet.org/NEET-UG-2025/login",
           2024: "https://medical2024.mahacet.org/NEET-UG-2024/login"}
# Official files later taken down from the CET Cell's own bucket: the Wayback Machine's copy of the same official URL.
ARCHIVED = {"https://statecetcell.s3.ap-south-1.amazonaws.com/SelectionList+R4+Web.pdf": "20250417034504",
            "https://statecetcell.s3.ap-south-1.amazonaws.com/R3-MBBS-BDS-REVISED.pdf": "20241031052012"}
OTHER = r"BAMS|BHMS|BUMS|BPTH|BOTH|BASLP|BP&O|BNYS|Allied|AYUSH|SAI "
ROW = re.compile(r"^\s*(\d+)\s+(\d+)\s+\d{6,12}\s+\d{6,12}\s")
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"


def round_of(title):
    """The round's short name from the list's own title; stray rounds stay distinct, BDS-only lists marked B."""
    t = title.upper()
    if t.startswith("NOTICE"):
        return None
    n = re.search(r"ROUND\s*(\d+)", t)
    n = n.group(1) if n else "1"
    if re.search(r"CAP ROUND", t) and "STRAY" not in t:
        return "R" + n
    if "STRAY" not in t:
        return None
    kind = "SSV" if "SPECIAL" in t else "SV"
    return ("B" if re.search(r"ONLY FOR BDS", t) else "") + kind + n


def lists():
    out = []
    for year, page in PORTALS.items():
        h = S.get(page, timeout=60, verify=False).text
        for piece in h.split("<a ")[1:]:
            m = re.search(r'href=["\']([^"\']+)["\']', piece)
            if not m or "</a>" not in piece:
                continue
            title = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", unescape(piece.split(">", 1)[1].split("</a>")[0]))).strip()
            if re.search(r"SELECTION LIST", title, re.I) and re.search(r"MBBS|BDS", title) and not re.search(OTHER, title, re.I):
                rnd = round_of(title)
                if rnd:
                    out.append({"year": year, "round": rnd, "name": title, "url": unescape(m.group(1)), "page": page})
    return out


def fetch(url):
    r = S.get(url, timeout=180, verify=False)
    if r.content[:4] == b"%PDF":
        return r.content, url
    ts = ARCHIVED.get(url)
    if ts:
        a = S.get(f"http://web.archive.org/web/{ts}id_/{url}", timeout=180)
        if a.content[:4] == b"%PDF":
            return a.content, f"http://web.archive.org/web/{ts}/{url}"
    raise RuntimeError(f"not a PDF: {url}")


def heads(lines):
    h1 = next(l for l in lines if l.strip().startswith("Sr."))
    h2 = next(l for l in lines if l.strip().startswith("No.") and "Quota" in l)
    return h1.index(" G ") + 1, h2.index("Quota"), h2.index("Code")


def edge(l, i):
    """Move a column edge right past a word that crosses it (the word stays where it starts)."""
    while 0 < i < len(l) and l[i - 1] != " " and l[i] != " ":
        i += 1
    return i


def seat(quota, rest):
    """The selected college's code, None when the line holds no state seat ("Choice Not Available", or MCC's)."""
    if re.search(r"Choice Not Available|Disqualified|Allotted by MCC", quota + " " + rest):
        return None
    m = re.match(r"(\d{4}):", rest)
    return m.group(1) if m else "?"


CODE = re.compile(r"(?<!\S)\d{4}:")


def read_a(doc):
    rows = []
    for p in doc:
        lines = p.get_text().split("\n")
        if not any(ROW.match(l) for l in lines):
            continue
        g, q, c = heads(lines)
        for l in lines:
            m = ROW.match(l)
            if not m:
                continue
            q2 = edge(l, q)
            k = CODE.search(l, q2)  # the college starts at its "dddd:" even when a long quota pushes it left of the column
            c2 = k.start() if k else edge(l, c)
            parts = [x for x in re.split(r"\s{2,}", l[q2:c2].strip()) if x]  # seat, then flags, two or more spaces apart
            quota = " | ".join(" ".join(x.split()) for x in parts)
            rest = l[c2:].strip()
            rows.append({"sr": int(m.group(1)), "air": int(m.group(2)), "g": l[g:g + 1],
                         "cat": " ".join(l[g + 1:q2].split()), "quota": quota, "code": seat(quota, rest), "page": p.number + 1})
    return rows


def read_b(doc):
    rows = []
    for p in doc:
        words = p.get_text("words")
        sr = next((w for w in words if w[4] == "Sr."), None)
        cat = next((w for w in words if w[4] == "Cat."), None)
        if not sr or not cat:
            continue
        # A printed line runs left to right, or (2026's quarter-turned pages) along the page's height, bottom to top.
        # Each word becomes (line, position along the line); the header's Sr. and Cat. show which way.
        upright = abs(sr[3] - cat[3]) < 2
        # (line, start along the line, end along the line)
        place = (lambda w: (w[3], w[0], w[2])) if upright else (lambda w: (w[0], -w[3], -w[1]))
        lines, last = [], None
        for ln, at, end, text in sorted(place(w) + (w[4],) for w in words):
            # one printed line = words within 2 points of each other across the line (lines are ~9 points apart);
            # some years' PDFs split a line into several text blocks a fraction of a point apart
            if last is None or ln - last > 2:
                lines.append([])
            last = ln
            lines[-1].append((at, text, end))
        lines = [sorted(ws) for ws in lines]
        h1 = next((ws for ws in lines if ws[0][1] == "Sr."), None)
        h2 = next((ws for ws in lines if ws[0][1] == "No." and any(w[1] == "Quota" for w in ws)), None)
        if not h1 or not h2:
            continue
        gx = next(w for w in h1 if w[1] == "G")[0]
        qx = next(w for w in h2 if w[1] == "Quota")[0]
        cx = next(w for w in h2 if w[1] == "Code")[0]
        ch = (cx - qx) / 27  # one character: the header's Quota and Code are 27 characters apart
        half = ch / 2
        for ws in lines:
            t = [w[1] for w in ws]
            if len(t) < 5 or not (t[0].isdigit() and t[1].isdigit() and t[2].isdigit() and t[3].isdigit()):
                continue
            g = next((w[1] for w in ws if abs(w[0] - gx) < half), "")
            cat = [w[1] for w in ws if gx + half < w[0] < qx - half]
            # the college starts at its "dddd:" word, even when a long quota pushes it left of the column
            k = next((w[0] for w in ws if w[0] >= qx - half and re.match(r"\d{4}:", w[1])), None)
            stop = k if k is not None else cx - half
            parts, prev = [], None
            for w in ws:
                if qx - half <= w[0] < stop:
                    if prev is None or w[0] - prev > 1.5 * ch:  # a gap of two or more spaces starts a new part
                        parts.append([])
                    parts[-1].append(w[1])
                    prev = w[2]
            quota = " | ".join(" ".join(x) for x in parts)
            rest = " ".join(w[1] for w in ws if w[0] >= stop)
            rows.append({"sr": int(t[0]), "air": int(t[1]), "g": g, "cat": " ".join(cat), "quota": quota, "code": seat(quota, rest),
                         "page": p.number + 1})
    return rows


def main():
    d = db()
    again = "again" in sys.argv[1:]
    # stored: read again, from the copy kept in object storage, every list already read (same fingerprint); the rows
    # must come out exactly as before, the page of each row is added
    stored = "stored" in sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    summary = []
    todo = ([{"year": int(p.name.split("_")[1]), "round": p.name.split("_")[2][:-9], "doc": d.wc_college_docs.find_one({"_id": p.name[:-9]})}
             for p in sorted(OUT.glob("mh_*.jsonl.gz"))] if stored else lists())
    for o in todo:
        _id = f"mh_{o['year']}_{o['round']}"
        path = OUT / f"{_id}.jsonl.gz"
        before = None
        if stored:
            before = [json.loads(x) for x in gzip.open(path, "rt")]
            data, src, o["name"] = local(o["doc"]).read_bytes(), o["doc"]["url"], o["doc"]["name"]
        elif path.exists() and not again:
            continue
        else:
            data, src = fetch(o["url"])
            keep(d, _id, {"name": o["name"], "url": src}, "result", o["year"], "Maharashtra", data)
        doc = pymupdf.open(stream=data)
        a, b = read_a(doc), read_b(doc)
        ka = [(r["sr"], r["air"], r["g"], r["cat"], r["quota"], r["code"], r["page"]) for r in a]
        kb = [(r["sr"], r["air"], r["g"], r["cat"], r["quota"], r["code"], r["page"]) for r in b]
        diff = [(x, y) for x, y in zip(ka, kb) if x != y][:20]
        same = ka == kb
        if before is not None and [{k: r[k] for k in ("sr", "air", "cat", "quota", "code")} for r in a] != before:
            print(_id, "NOT THE SAME ROWS AS BEFORE: left as it was", flush=True)
            continue
        held = sum(1 for r in a if r["code"])
        with gzip.open(path, "wt") as f:  # gender read for the comparison only; names, roll and form numbers never kept
            for r in a:
                f.write(json.dumps({k: r[k] for k in ("sr", "air", "cat", "quota", "code", "page")}) + "\n")
        s = {"doc": _id, "year": o["year"], "round": o["round"], "title": o["name"], "src": src, "pages": len(doc),
             "rows": len(a), "rows_b": len(b), "held": held, "reads_agree": same, "diff": diff,
             "codes_unknown": sum(1 for r in a if r["code"] == "?")}
        summary.append(s)
        print(_id, len(doc), "pages", len(a), "rows", "held", held, "agree" if same else f"DIFFER {len(diff)} (b {len(b)})", flush=True)
    old = json.loads((OUT / "summary.json").read_text()) if (OUT / "summary.json").exists() else []
    seen = {s["doc"] for s in summary}
    (OUT / "summary.json").write_text(json.dumps([s for s in old if s["doc"] not in seen] + summary, indent=1))


if __name__ == "__main__":
    main()
