"""Phase 1.2 pocket 21b: 2024 college-wise tables from the aggregator's PDF (neetugguidance.in prints its state "Cutoff"
page to PDF when it showed 2024; ngg_unof.py builds with it). Read two ways: A = PyMuPDF's tables, B = pdfplumber's, each
with the heading printed above each table (its own text) to tell which table it is; a table under no heading (the page
footer only) continues the one before. The two reads must give the same values.

Sections used are named in ngg_unof.CONF24 (title words -> kind + quota / category); every other table (All India
Quota, category-only tables with no college, and everything under a 2023 or older heading) is not used.
A value row: serial, college name, then (AIR, score) pairs in the heading's order ("-" = none). pdfplumber cuts extra
empty columns, so blank cells are dropped before pairing; read A (PyMuPDF keeps the heading's columns) must have no blank
between two values, so a blank can never move a value into another column.
"""
import re

import pdfplumber
import pymupdf

ROUND24 = {"round1": "R1", "round2": "R2", "mopupround": "R3", "mopup": "R3", "mopuprpound": "R3", "strayround": "STRAY",
           "spstrayround": "SSTRAY", "r1": "R1", "r2": "R2", "r3": "R3"}
HEADING = re.compile(r"cut ?off", re.I)


def cell(c):
    return " ".join((c or "").split())


def _parse(tables, sections, stop):
    """tables: [(title, rows, page)] in page order -> values [(section no., name, column, air, score, page)], odd."""
    out, odd, sec, cols = [], [], None, None
    for title, rows, page in tables:
        if HEADING.search(title):
            if stop in title:
                sec = None
            else:  # a title can hold two headings (page 5: the table's and the next one's): the last printed names it
                hit = [i for i, s in enumerate(sections) if s[0] in title]
                sec, cols = (max(hit, key=lambda i: title.rfind(sections[i][0])) if hit else None), None
        if sec is None or sections[sec][1] == "skip":
            continue
        kind = sections[sec][1]
        for raw in rows:
            cs = [cell(c) for c in raw]
            while cs and not cs[0]:
                cs.pop(0)  # pdfplumber cuts an empty first column on some pages
            if any(re.sub(r"[^a-z]", "", c.lower()) == "collegename" for c in cs):
                k = next(i for i, c in enumerate(cs) if re.sub(r"[^a-z]", "", c.lower()) == "collegename")
                hs = [c for c in cs[k + 1:] if c]
                cols = [ROUND24.get(re.sub(r"[^a-z0-9]", "", h.lower()), h) for h in hs] if kind == "rounds" else hs
                continue
            if not cs or not re.fullmatch(r"\d+", cs[0]):
                if any(re.fullmatch(r"\d{3,}", c) for c in cs):
                    odd.append(f"{sections[sec][0]}: values without a serial {cs[:3]}")
                continue  # a heading line, or a college name's wrapped line
            if cols is None:
                odd.append(f"{sections[sec][0]}: a row before the heading {cs[:2]}")
                continue
            vals = cs[2:]
            filled = [i for i, c in enumerate(vals) if c]
            if filled and filled != list(range(filled[-1] + 1)):
                odd.append(f"{sections[sec][0]}: blank between values {cs[:2]} {vals}")  # (read A only, see above)
            vals = [c for c in vals if c]
            if len(vals) % 2 or len(vals) > 2 * len(cols):
                odd.append(f"{sections[sec][0]}: {len(vals)} values for {len(cols)} columns: {cs[:2]}")
                continue
            for j in range(0, len(vals), 2):
                a, s = vals[j], vals[j + 1]
                if a in ("-", "–") and s in ("-", "–"):
                    continue
                if not (re.fullmatch(r"\d+", a) and re.fullmatch(r"\d+", s)):
                    odd.append(f"{sections[sec][0]}: {cs[1][:30]} {cols[j // 2]}: {a!r} / {s!r}")
                    continue
                out.append((sec, cs[1], cols[j // 2], int(a), int(s), page))
    return out, odd


def read_a(path, sections, stop):
    tabs = []
    for p in pymupdf.open(path):
        prev = 0
        for t in p.find_tables().tables:
            title = " ".join(p.get_textbox(pymupdf.Rect(0, prev, p.rect.width, t.bbox[1])).split())
            tabs.append((title, t.extract(), p.number + 1))
            prev = t.bbox[3]
    return _parse(tabs, sections, stop)


def read_b(path, sections, stop):
    tabs = []
    with pdfplumber.open(path) as pl:
        for p in pl.pages:
            prev = 0
            big = 0.4 * p.width * p.height  # the printed page's frame (one rectangle round it): not a table column
            q = p.filter(lambda o: not (o.get("object_type") == "rect" and (o["x1"] - o["x0"]) * (o["bottom"] - o["top"]) > big))
            for t in q.find_tables():
                title = " ".join((q.crop((0, prev, q.width, max(prev + 0.1, t.bbox[1]))).extract_text() or "").split())
                tabs.append((title, t.extract(), p.page_number))
                prev = t.bbox[3]
            p.close()
    vals, odd = _parse(tabs, sections, stop)
    return vals, [o for o in odd if "blank between values" not in o]


def read(path, sections, stop):
    a, odd_a = read_a(path, sections, stop)
    b, odd_b = read_b(path, sections, stop)
    return a, odd_a, b, odd_b
