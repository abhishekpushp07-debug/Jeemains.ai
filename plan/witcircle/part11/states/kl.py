"""Phase 1.2 pocket 10: Kerala (Commissioner for Entrance Examinations) MBBS/BDS allotment lists 2024-2026, read two ways.

CEE lists every phase's allotment (cee.kerala.gov.in/keam{year}/allotlist) and an official last-rank table per main
phase (/last_rank). Rows: SlNo, ApplNo, Rank (KEAM medical rank, not AIR), "KKM- Govt. Medical College, Kozhikkode"
(code, then name, sometimes wrapping), Course, the candidate's category, the allotted category, option number.
Application numbers are read past and never stored. 2024's pages now answer 403: their Wayback copies are used, with the
official files they link (live or the Wayback copy of the same official URL).

Read A: PyMuPDF's text lines (dict mode; one line per cell here). Read B: PyMuPDF's single words. Both place a field by
the header's columns; they must agree row for row.

Run: python3 kl.py [again]   (rows in data/kl/, summary in data/kl/summary.json)
"""
import gzip
import json
import re
import sys
from html import unescape
from pathlib import Path
from urllib.parse import urljoin

import pymupdf
import requests
import urllib3

urllib3.disable_warnings()
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db, local  # noqa: E402
from states_register import keep  # noqa: E402

OUT = Path(__file__).parent / "data" / "kl"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
PHASE = [(r"special stray", "SSTRAY"), (r"stray", "STRAY"), (r"sixth phase", "P6"), (r"fifth phase", "P5"), (r"fourth phase", "P4"),
         (r"third phase", "P3"), (r"second phase", "P2"), (r"first phase", "P1")]


def page(url):
    """A CEE page, live; when CEE refuses (2024 answers 403), its latest Wayback copy."""
    try:
        r = S.get(url, timeout=60, verify=False)
        if r.status_code == 200:
            return r.text, None
    except requests.RequestException:
        pass
    cdx = S.get("http://web.archive.org/cdx/search/cdx", params={"url": url.replace("https://www.", ""), "output": "json",
                "filter": "statuscode:200"}, timeout=90).json()[1:]
    for x in cdx[::-1]:
        h = S.get(f"http://web.archive.org/web/{x[1]}id_/{url}", timeout=90).text
        if "<a" in h:
            return h, x[1]
    return "", None


def lists():
    out = []
    for year in (2024, 2025, 2026):
        for pg, kind in (("allotlist", "result"), ("last_rank", "lastrank")):
            base = f"https://www.cee.kerala.gov.in/keam{year}/{pg}"
            h, ts = page(base)
            seen = {}
            for a, t in re.findall(r'href=["\']([^"\']+)["\'][^>]*>((?:(?!</a>)[\s\S]){0,300})</a>', h):
                t = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", unescape(t))).strip()
                url = urljoin(base, unescape(a))
                if "web.archive.org" in url:
                    url = "https://" + url.split("/https://", 1)[-1].split("/http://", 1)[-1]
                f = url.split("/")[-1].lower()
                if not f.endswith(".pdf") or not re.search(r"mmmd|mbbs", f) or "provi" in f:
                    continue
                base_round = next((r for k, r in PHASE if re.search(k, t, re.I)), None)
                if not base_round:
                    continue
                n = seen.get(base_round, 0) + 1
                seen[base_round] = n
                # repeated titles are later rounds of the same kind (listed newest first): numbered after all are seen
                out.append({"year": year, "kind": kind, "title": t, "url": url, "base": base_round, "n": n, "page_ts": ts})
    # number repeated kinds oldest first (the pages list newest first)
    for year in (2024, 2025, 2026):
        for kind in ("result", "lastrank"):
            group = {}
            for o in [o for o in out if o["year"] == year and o["kind"] == kind]:
                group.setdefault(o["base"], []).append(o)
            for b, os in group.items():
                for i, o in enumerate(reversed(os)):
                    o["round"] = b if len(os) == 1 else f"{b}-{i + 1}"
    return out


def fetch(url):
    for _ in range(3):
        try:
            r = S.get(url, timeout=180, verify=False)
            if r.content[:4] == b"%PDF":
                return r.content, url
            break
        except requests.RequestException:
            continue
    cdx = S.get("http://web.archive.org/cdx/search/cdx", params={"url": url, "output": "json", "filter": "statuscode:200"}, timeout=90).json()[1:]
    for x in cdx[::-1]:
        a = S.get(f"http://web.archive.org/web/{x[1]}id_/{url}", timeout=180)
        if a.content[:4] == b"%PDF":
            return a.content, f"http://web.archive.org/web/{x[1]}/{url}"
    raise RuntimeError(f"not a PDF: {url}")


def heads(words):
    """Header columns in order: [(name, x0)], from the header rows (two lines: "Candidate / Category", "Seat / Type")."""
    s = next((w for w in words if w[4] in ("SlNo", "Sl.No")), None)
    if not s:
        return None
    row = sorted((w for w in words if abs(w[1] - s[1]) < 12), key=lambda w: w[0])
    cols = []
    for w in row:
        name = {"Candidate": "ccat", "Allotted": "acat", "Alloted": "acat", "Seat": "acat", "Option": "opt", "Remarks": "remarks",
                "Course": "course", "Rank": "rank"}.get(w[4])
        if name and not any(c[0] == name for c in cols):
            cols.append((name, w[0]))
    return {"cols": cols, "y": s[1]}


ROW = re.compile(r"^\d+$")
COLLEGE = re.compile(r"^[A-Z][A-Z0-9]{1,4}\s*-")  # "KKM- Govt. Medical College, Kozhikkode"


def build(cells, h, end):
    """cells: (y, x0, text) of one page (A: text lines; B: runs of words) -> rows.

    A row's first line: serial, application no., rank, [the candidate's category, in 2026's later phases], the college
    ("KKM- ..."), the course, then the columns after the course (candidate / allotted category, seat type, option,
    remarks), each cell to the nearest header column. Lines below, until the next row: the college's wrapped name and
    wrapped remarks."""
    cells = sorted(c for c in cells if h["y"] + 10 < c[0] < end)
    lines = []
    for c in cells:
        if lines and abs(lines[-1][0][0] - c[0]) < 3:
            lines[-1].append(c)
        else:
            lines.append([c])
    lines = [sorted(ln, key=lambda c: c[1]) for ln in lines]
    after = [c for c in h["cols"] if c[0] not in ("rank", "course")]
    course_x = next((x for n, x in h["cols"] if n == "course"), 1e9)
    rows = []
    for ln in lines:
        t = [c[2] for c in ln]
        if len(t) >= 5 and ROW.match(t[0]) and ROW.match(t[1]) and ROW.match(t[2]):
            r = {"sl": int(t[0]), "rank": t[2], "ccat": "", "code": "", "college": "", "course": "", "acat": "", "opt": "", "remarks": "",
                 "_x": None}
            k = next((i for i, c in enumerate(ln) if i > 2 and COLLEGE.match(c[2])), None)
            if k is not None:
                r["ccat"] = " ".join(c[2] for c in ln[3:k])
                m = re.match(r"^([A-Z][A-Z0-9]{1,4})\s*-\s*(.*)$", ln[k][2])
                r["code"], r["college"], r["_x"] = m.group(1), m.group(2), ln[k][1]
                rest = ln[k + 1:]
                if rest and rest[0][2] in ("MBBS", "BDS"):
                    r["course"] = rest[0][2]
                    rest = rest[1:]
                for c in rest:
                    if c[1] < course_x - 5 and not r["course"]:
                        r["college"] += " " + c[2]  # the college's name in more than one cell
                        continue
                    name = min(after, key=lambda a: abs(a[1] - c[1]))[0] if after else "acat"
                    r[name] = (r[name] + " " + c[2]).strip()
            rows.append(r)
        elif rows and rows[-1]["_x"] is not None:
            r = rows[-1]
            for c in ln:
                if abs(c[1] - r["_x"]) < 4:
                    r["college"] += " " + c[2]
                elif any(n == "remarks" for n, _ in after) and c[1] > course_x:
                    r["remarks"] = (r["remarks"] + " " + c[2]).strip()
    for r in rows:
        del r["_x"]
        r["college"] = " ".join(r["college"].split())
        r["flag"] = "#" in (r["acat"] + r["opt"] + r["rank"])  # "#": provisionally allotted, subject to the screening committee
        for k in ("acat", "opt", "rank"):
            r[k] = r[k].replace("#", "").strip()
    return rows


def foot(words, h):
    """The y where the page's footer starts ("# Provisionally allotted ...", "Page 1 ...", the Commissioner's signature)."""
    ys = [w[1] for w in words if w[1] > h["y"] + 10 and (w[4] in ("Provisionally", "Page", "Commissioner") or (w[4] == "#" and w[0] < 45))]
    return min(ys) - 1 if ys else 1e9


def read_a(doc):
    rows = []
    for p in doc:
        words = p.get_text("words")
        h = heads(words)
        if not h:
            continue
        cells = []  # text spans: CEE's PDFs put each cell's text in its own span (a line can hold two cells)
        for blk in p.get_text("dict")["blocks"]:
            for ln in blk.get("lines", []):
                for sp in ln["spans"]:
                    t = " ".join(sp["text"].split())
                    if t:
                        cells.append((sp["bbox"][1], sp["bbox"][0], t))
        rows += [{**r, "page": p.number + 1} for r in build(cells, h, foot(words, h))]
    return rows


def read_b(doc):
    rows = []
    for p in doc:
        words = p.get_text("words")
        h = heads(words)
        if not h:
            continue
        runs = []  # words in runs: a gap over 6 points ends a cell; a course word always starts its own, and so does the
        # Remarks column (its cells start about 20 points left of the header, right after a seat type such as "SM-EW")
        rem = next((x - 25 for n, x in h["cols"] if n == "remarks"), 1e9)
        for w in sorted(words, key=lambda w: (round(w[1]), w[0])):
            if (runs and abs(runs[-1][0] - w[1]) < 3 and w[0] - runs[-1][3] <= 6 and w[4] not in ("MBBS", "BDS")
                    and not (runs[-1][1] < rem <= w[0])):
                runs[-1][2] += " " + w[4]
                runs[-1][3] = w[2]
            else:
                runs.append([w[1], w[0], w[4], w[2]])
        rows += [{**r, "page": p.number + 1} for r in build([(y, x, t) for y, x, t, _ in runs], h, foot(words, h))]
    return rows


def main():
    d = db()
    again = "again" in sys.argv[1:]
    OUT.mkdir(parents=True, exist_ok=True)
    lj = OUT / "lists.json"
    found = json.loads(lj.read_text()) if lj.exists() and "relist" not in sys.argv[1:] else lists()
    lj.write_text(json.dumps(found, indent=1))
    summary = json.loads((OUT / "summary.json").read_text()) if (OUT / "summary.json").exists() else []
    done = {s["doc"] for s in summary}
    # stored: read again, from the copy kept in object storage, every allotment list already read; the rows must come
    # out exactly as before (the page of each row is added), else the list is left as it was
    stored = "stored" in sys.argv[1:]
    for o in found:
        _id = f"kl_{o['year']}_{o['kind']}_{o['round']}"
        before = None
        if stored:
            if o["kind"] != "result" or not (OUT / f"{_id}.jsonl.gz").exists():
                continue
            before = [json.loads(x) for x in gzip.open(OUT / f"{_id}.jsonl.gz", "rt")]
            kept = d.wc_college_docs.find_one({"_id": _id})
            data, src = local(kept).read_bytes(), kept["url"]
        elif _id in done and not again:
            continue
        else:
            try:
                data, src = fetch(o["url"])
            except (requests.RequestException, RuntimeError) as e:
                print(_id, "NOT FETCHED", str(e)[:80], flush=True)
                continue
            keep(d, _id, {"name": o["title"], "url": src}, "result" if o["kind"] == "result" else "lastrank", o["year"], "Kerala", data)
        s = {"doc": _id, **{k: o[k] for k in ("year", "kind", "round", "title")}, "src": src}
        if o["kind"] == "result":
            doc = pymupdf.open(stream=data)
            a, b = read_a(doc), read_b(doc)
            if before is not None and [{k: v for k, v in r.items() if k != "page"} for r in a] != before:
                print(_id, "NOT THE SAME ROWS AS BEFORE: left as it was", flush=True)
                continue
            with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as f:
                for r in a:
                    f.write(json.dumps(r) + "\n")
            s.update(pages=len(doc), rows=len(a), rows_b=len(b), reads_agree=a == b and len(a) > 0,
                     diff=[(x, y) for x, y in zip(a, b) if x != y][:10])
            print(_id, len(doc), "pages", len(a), "rows", "agree" if a == b else f"DIFFER (b {len(b)})", flush=True)
        else:
            (OUT / f"{_id}.pdf.sha").write_text(src)
            print(_id, "last-rank table kept", flush=True)
        summary = [x for x in summary if x["doc"] != _id] + [s]
        (OUT / "summary.json").write_text(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
