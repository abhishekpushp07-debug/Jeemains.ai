"""Phase 1.2 pocket 11: West Bengal (WBMCC, Directorate of Medical Education) MBBS/BDS allotment results 2024-2026.

Discovery: wbmcc.nic.in's UG pages (now and in their Wayback snapshots) link 2024's results and the latest rounds; the
other files sit untitled in the site's own upload folder on the official CDN (cdnbbsr.s3waas.gov.in/<site>/uploads/),
whose archived file list Wayback keeps. Each file's first page says what it is: its heading is read and kept
(data/wb/titles.json), so nothing is guessed from a file name. Files come from the official CDN, or from Wayback's copy of
that same official URL when the CDN no longer serves it.

Results: one table, ROUND | ALL INDIA RANK | CHOICE NO. | INSTITUTE | COURSE | ALLOTTED QUOTA | ALLOTTED CATEGORY |
CANDIDATE CATEGORY | STATUS. Round 1-3 and online stray lists hold every seat after that round ("Retained" or "Fresh
Allotment", the ROUND column saying the round the seat came in); the extended / special stray and later lists hold that
round's allotments. Ranks are NEET AIR. No names or roll numbers are printed.
Some results (2026 round 3 onward) were printed to PDF with Type3 fonts and carry no text layer: their characters are
read through the glyph table of wb_glyphs.py (every glyph checked by eye on its sheet), then read like the others.
Read A: PyMuPDF's text spans (Type3: the PDF's own text runs). Read B: its single words. Both place a cell by its
left edge against the header's own column
positions (institute and category cells wrap onto the lines below; the page number at the foot is cut). They must agree
row for row.

Run: python3 wb.py titles   (resumes; titles in data/wb/titles.json)
     python3 wb.py [again]  (reads every MBBS/BDS result; rows in data/wb/, summary in data/wb/summary.json)
"""
import concurrent.futures as cf
import functools
import gzip
import json
import re
import sys
import threading
from pathlib import Path

import pymupdf
import requests
import urllib3

urllib3.disable_warnings()
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from readhelp import again_stored  # noqa: E402
from states_register import keep  # noqa: E402
import wb_glyphs  # noqa: E402

OUT = Path(__file__).parent / "data" / "wb"
BASE = "https://cdnbbsr.s3waas.gov.in/s3aae8d1e00b15a30e5901227e97ffbef7/uploads/"
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data)"
LOCK = threading.Lock()
NOT_UG = r"M\.D\.|M\.S\.|MDS\b|Ayurved|Homoeo|Homeopath|Unani|Bachelor of|KAYA|DIPLOMA|ORTHODONTICS|SURGERY \(|MEDICINE\)"
FIELDS = ("round", "rank", "choice", "inst", "course", "quota", "acat", "ccat", "status")


def fetch(url):
    """(bytes, source url) of an official file: the CDN itself, else Wayback's copy of the same URL."""
    try:
        r = S.get(url, timeout=120, verify=False)
        if r.content[:4] == b"%PDF":
            return r.content, url
    except requests.RequestException:
        pass
    cdx = S.get("http://web.archive.org/cdx/search/cdx", params={"url": url, "output": "json", "filter": "statuscode:200"},
                timeout=90).json()[1:]
    for x in cdx[::-1]:
        a = S.get(f"http://web.archive.org/web/{x[1]}id_/{url}", timeout=180)
        if a.content[:4] == b"%PDF":
            return a.content, f"http://web.archive.org/web/{x[1]}/{url}"
    raise RuntimeError(f"not a PDF: {url}")


def files():
    out = set()
    for y in ("2025", "2026"):
        cdx = S.get("http://web.archive.org/cdx/search/cdx", params={"url": BASE.split("://")[1] + y + "/", "matchType": "prefix",
                    "output": "json", "filter": "statuscode:200", "collapse": "urlkey"}, timeout=120).json()[1:]
        out |= {BASE + x[2].split("/uploads/")[1].split("?")[0] for x in cdx if x[2].lower().split("?")[0].endswith(".pdf")}
    for link in json.loads((OUT / "links.json").read_text()):
        out.add(link["url"])
    return sorted(out)


def titles():
    path = OUT / "titles.json"
    done = json.loads(path.read_text()) if path.exists() else {}
    for url, x in done.items():  # printed with Type3 fonts: the heading again, through the glyph table
        if sum(ord(ch) < 32 for ch in x["head"]) > 20 and not x.get("glyphs"):
            try:
                doc = pymupdf.open(stream=fetch(url)[0])
                runs = glyph_runs(doc, 1)
                x.update(head=" ".join(w[4] for run in runs[0] for w in pieces(run))[:400], glyphs=True)
            except Exception as e:  # noqa: BLE001 - a glyph not yet on the sheet: kept as it is, read on the next run
                print(url.split("/uploads/")[1], "HEAD NOT READ:", str(e)[:120], flush=True)
                continue
            path.write_text(json.dumps(done, indent=1))
            print(url.split("/uploads/")[1], "head:", x["head"][:110], flush=True)
    todo = [u for u in files() if u not in done]
    print(len(done), "known,", len(todo), "to read", flush=True)

    def one(url):
        try:
            data, src = fetch(url)
            doc = pymupdf.open(stream=data)
            head = " ".join(doc[0].get_text().split())[:400]
            x = {"src": src, "pages": len(doc), "bytes": len(data), "head": head}
        except Exception as e:  # noqa: BLE001 - kept as a note and read again on the next run
            x = {"error": str(e)[:120]}
        with LOCK:
            if "error" not in x:
                done[url] = x
                path.write_text(json.dumps(done, indent=1))
            print(url.split("/uploads/")[1], x.get("pages"), x.get("head", x.get("error", ""))[:110], flush=True)

    with cf.ThreadPoolExecutor(3) as ex:
        list(ex.map(one, todo))


@functools.lru_cache(None)
def advance(ch):
    return wb_glyphs.ref_width(ch, "regular") / 1000


def glyph_runs(doc, pages=None):
    """A result printed with Type3 fonts: per page, its text runs as [(x, y0, y1, char, size)] in the page's upright
    view, each character read through the glyph table (only glyphs checked on the sheet). None for an ordinary PDF."""
    if not any(f[2] == "Type3" for f in doc[0].get_fonts()):
        return None
    table = {k: e["seen"] for k, e in json.loads(wb_glyphs.TABLE.read_text()).items() if "seen" in e}
    maps, out = {}, []
    for p in doc.pages(0, pages):
        rot, runs = p.rotation_matrix, []
        for s in p.get_texttrace():
            x = int(re.search(r"\((\d+) 0 R\)", s["font"]).group(1))
            if x not in maps:
                maps[x] = wb_glyphs.font(doc, x)
            run = []
            for _, gid, origin, bbox in s["chars"]:
                k = maps[x][gid]
                if k is not None and k not in table:
                    raise RuntimeError(f"glyph {k} on page {p.number + 1} is not on the glyph sheet (wb_glyphs.py learn)")
                o, r = pymupdf.Point(origin) * rot, pymupdf.Rect(bbox) * rot
                run.append((o.x, r.y0, r.y1, " " if k is None else table[k], s["size"]))
            if run:
                runs.append(run)
        out.append(runs)
    return out


def pieces(run):
    """A run's words: (x0, y0, x1, y1, text), a word ending where a space starts or the run ends."""
    out, cur = [], []
    for i, c in enumerate(run + [None]):
        if c is None or c[3] == " ":
            if cur:
                x1 = c[0] if c else cur[-1][0] + advance(cur[-1][3]) * cur[-1][4]
                out.append((cur[0][0], min(a[1] for a in cur), x1, max(a[2] for a in cur), "".join(a[3] for a in cur)))
            cur = []
        else:
            cur.append(c)
    return out


def page_words(p, runs):
    return [w for run in runs[p.number] for w in pieces(run)] if runs else p.get_text("words")


def columns(words):
    """Column edges from the header row (ROUND ... STATUS). Every cell is centred under its header, so a cell belongs to
    the column whose header centre is nearest: the edges are half-way between neighbouring header centres."""
    r = next((w for w in words if w[4] == "ROUND" and any(v[4] == "STATUS" and abs(v[1] - w[1]) < 3 for v in words)), None)
    if not r:
        return None
    head = sorted((w for w in words if r[1] - 3 < w[1] < r[1] + 16), key=lambda w: w[0])  # two header lines
    starts = {}
    for w in sorted((w for w in head if abs(w[1] - r[1]) < 3), key=lambda w: w[0]):
        k = {"ROUND": "round", "ALL": "rank", "CHOICE": "choice", "INSTITUTE": "inst", "COURSE": "course",
             "CANDIDATE": "ccat", "STATUS": "status"}.get(w[4])
        if w[4] == "ALLOTTED":
            k = "quota" if "quota" not in starts else "acat"
        if k and k not in starts:
            starts[k] = w[0]
    order = sorted(starts, key=starts.get)
    centre = {}
    for i, k in enumerate(order):  # a header's words: from its start to the next header's start
        x1 = starts[order[i + 1]] if i + 1 < len(order) else 1e9
        ws = [w for w in head if starts[k] <= w[0] < x1]
        centre[k] = (min(w[0] for w in ws) + max(w[2] for w in ws)) / 2
    edges = [(centre[a] + centre[b]) / 2 for a, b in zip(order, order[1:])]
    return {"y": r[1], "order": order, "edges": edges, "foot": None}


def field(x, c):
    return c["order"][sum(1 for e in c["edges"] if x >= e)]


def build(cells, c):
    """cells: (y, centre x, text) under the header -> rows. A row starts at an AIR in the rank column."""
    cells = sorted(cl for cl in cells if c["y"] + 15 < cl[0] < c["foot"])
    starts = sorted({cl[0] for cl in cells if field(cl[1], c) == "rank" and cl[2].strip().isdigit()})
    rows = []
    for i, y in enumerate(starts):
        y2 = starts[i + 1] if i + 1 < len(starts) else 1e9
        r = {f: [] for f in FIELDS}
        for cy, cx, t in cells:
            if y - 3 <= cy < y2 - 3:
                r[field(cx, c)].append(t)
        r = {f: re.sub(r"\s+", " ", " ".join(v)).replace("Non- ", "Non-").strip() for f, v in r.items()}
        rows.append(r)
    return rows


def page_cols(p, runs=None):
    words = page_words(p, runs)
    c = columns(words)
    if c:  # the page number sits at the foot, below every row (alone, or run into the legend "UR=Unreserved, ...")
        num = [w[1] for w in words if w[1] > p.rect.height - 80
               and (w[4] == str(p.number + 1) or w[4].startswith(f"{p.number + 1}UR=Unreserved"))]
        c["foot"] = (min(num) if num else p.rect.height - 40) - 2
    return words, c


def read_a(doc, runs=None):
    rows = []
    for p in doc:
        _, c = page_cols(p, runs)
        if not c:
            continue
        if runs:  # a run: one line of one cell, as the PDF draws it
            ws = [pieces(run) for run in runs[p.number]]
            cells = [(min(w[1] for w in x), (x[0][0] + x[-1][2]) / 2, " ".join(w[4] for w in x)) for x in ws if x]
        else:
            cells = [(s["bbox"][1], (s["bbox"][0] + s["bbox"][2]) / 2, s["text"]) for b in p.get_text("dict")["blocks"]
                     for ln in b.get("lines", []) for s in ln["spans"] if s["text"].strip()]
        rows += [{**r, "page": p.number + 1} for r in build(cells, c)]
    return rows


def read_b(doc, runs=None):
    rows = []
    for p in doc:
        words, c = page_cols(p, runs)
        if not c:
            continue
        joined = []  # words in runs (a gap over 6 points ends one); a run's centre places it
        for w in sorted(words, key=lambda w: (round(w[1]), w[0])):
            if joined and abs(joined[-1][0] - w[1]) < 3 and w[0] - joined[-1][2] <= 6:
                joined[-1][2], joined[-1][3] = w[2], joined[-1][3] + " " + w[4]
            else:
                joined.append([w[1], w[0], w[2], w[4]])
        rows += [{**r, "page": p.number + 1} for r in build([(y, (x0 + x1) / 2, t) for y, x0, x1, t in joined], c)]
    return rows


def title_of(doc, runs=None):
    """The result's own heading (top of page 1), e.g. "PROVISIONAL SEAT ALLOTMENT RESULT ONLINE STRAY VACANCY ROUND (WB UG
    MEDICAL & DENTAL COUNSELLING 2024)"."""
    p = doc[0]
    c = columns(page_words(p, runs))
    if runs:
        ws = [w for w in map(pieces, runs[0]) if w and w[0][1] < (c["y"] if c else 100) - 5]
        t = " ".join(" ".join(x[4] for x in w) for w in sorted(ws, key=lambda w: (round(w[0][1]), w[0][0])))
        return re.sub(r"\s+", " ", t.split("UR=Unreserved")[0]).strip()
    lines = [ln for b in p.get_text("dict")["blocks"] for ln in b.get("lines", [])
             if ln["bbox"][1] < (c["y"] if c else 100) - 5]
    t = " ".join("".join(s["text"] for s in ln["spans"]) for ln in sorted(lines, key=lambda ln: (ln["bbox"][1], ln["bbox"][0])))
    return re.sub(r"\s+", " ", t.split("UR=Unreserved")[0]).strip()


def classify(title):
    u = title.upper()
    m = re.search(r"COUNSELL?ING[\s,-]*(20\d\d)", u)
    year = int(m.group(1)) if m else None
    rnd = None
    for pat, name in ((r"EXTENDED STRAY", "EXT-STRAY"), (r"SPECIAL STRAY VACANCY ROUND[\s-]*(\d)", "SSV-{}"),
                      (r"SPECIAL STRAY|SPL\.? STRAY", "SSV"), (r"ONLINE STRAY", "STRAY"),
                      (r"ROUND[\s-]*(\d)\s*\(?(DENTAL|BDS)", "R{}-BDS"), (r"ROUND[\s-]*(\d)", "R{}")):
        m = re.search(pat, u)
        if m:
            rnd = name.format(*m.groups()) if m.groups() else name
            break
    return year, rnd


def main():
    d = db()
    again = "again" in sys.argv[1:]
    titles_ = json.loads((OUT / "titles.json").read_text())
    picked = [u for u, x in titles_.items()
              if "ALL INDIA RANK" in x["head"] and re.search(r"\b(MBBS|BDS)\b", x["head"]) and not re.search(NOT_UG, x["head"])]
    summary = json.loads((OUT / "summary.json").read_text()) if (OUT / "summary.json").exists() else []
    done = {s["file"] for s in summary}
    if "stored" in sys.argv[1:]:  # each row's page, from the kept copies (rows must stay the same)
        def both(doc):
            runs = glyph_runs(doc)
            return read_a(doc, runs), read_b(doc, runs)
        return again_stored(d, OUT, summary, both, lambda s: (OUT / "summary.json").write_text(json.dumps(s, indent=1)))
    for url in sorted(picked):
        f = url.split("/")[-1]
        if f in done and not again:
            continue
        data, src = fetch(url)
        doc = pymupdf.open(stream=data)
        runs = glyph_runs(doc)
        title = title_of(doc, runs)
        year, rnd = classify(title)
        if not (year and rnd):
            print(f, "NOT PLACED:", title[:120], flush=True)
            continue
        _id = f"wb_{year}_{rnd}_{f[:-4]}"
        keep(d, _id, {"name": title, "url": src}, "result", year, "West Bengal", data)
        a, b = read_a(doc, runs), read_b(doc, runs)
        same = a == b and len(a) > 0
        with gzip.open(OUT / f"{_id}.jsonl.gz", "wt") as fh:
            for r in a:
                fh.write(json.dumps(r) + "\n")
        s = {"doc": _id, "file": f, "year": year, "round": rnd, "title": title, "src": src, "pages": len(doc), "rows": len(a),
             "rows_b": len(b), "reads_agree": same, "glyphs": bool(runs), "diff": [(x, y) for x, y in zip(a, b) if x != y][:10]}
        summary = [x for x in summary if x["file"] != f] + [s]
        (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
        print(_id, len(doc), "pages", len(a), "rows", "agree" if same else f"DIFFER (b {len(b)})", flush=True)


if __name__ == "__main__":
    if "titles" in sys.argv[1:]:
        titles()
    else:
        main()
