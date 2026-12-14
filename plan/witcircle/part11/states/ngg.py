"""Unofficial copies (owner's rule of 14 Dec 2026: coaching / aggregator copies may be used where official lists are
missing, stored as "unofficial"). Source: neetugguidance.in (Career World, Kota), whose "Cutoff" page per state
(state-institute.php?colser_id=7&coldesc_id=<n>) prints college-wise closing AIR + score tables, the newest year as an
HTML page and older years as PDFs printed from the same page.

Every page is kept (object storage + fingerprint in wc_college_docs, kind "unofficial_page", source "unofficial") and
read twice: A cuts the HTML with regular expressions, B walks it with Python's HTML parser. They must agree table by
table, cell by cell. Output: data/ngg/<n>.json = {"url", "sha", "tables": [{"title", "rows": [[cell, ...], ...]}]}.

Run: python3 ngg.py <n> [<n> ...] [again]
"""
import datetime as dt
import hashlib
import json
import re
import sys
import time
from html import unescape
from html.parser import HTMLParser
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import STORAGE, db, storage_key  # noqa: E402

OUT = Path(__file__).parent / "data" / "ngg"
URL = "https://neetugguidance.in/state-institute.php?colser_id=7&coldesc_id={}"
HEAD = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8", "Accept-Language": "en-US,en;q=0.9"}
STATE = {1: "All India Quota", 2: "Andaman and Nicobar Islands", 3: "Andhra Pradesh", 4: "Arunachal Pradesh", 5: "Assam", 6: "Bihar",
         7: "Chandigarh", 8: "Chhattisgarh", 9: "Dadra and Nagar Haveli and Daman and Diu", 10: "Daman and Diu", 11: "Delhi", 12: "Goa",
         13: "Gujarat", 14: "Haryana", 15: "Himachal Pradesh", 16: "Jammu and Kashmir", 17: "Jharkhand", 18: "Karnataka", 19: "Kerala",
         20: "Lakshadweep", 21: "Madhya Pradesh", 22: "Maharashtra", 23: "Manipur", 24: "Meghalaya", 25: "Mizoram", 26: "Nagaland",
         27: "Odisha", 28: "Puducherry", 29: "Punjab", 30: "Rajasthan", 31: "Sikkim", 32: "Tamil Nadu", 33: "Telangana", 34: "Tripura",
         35: "Uttar Pradesh", 36: "Uttarakhand", 37: "West Bengal"}


def clean(s):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def titled(h, spans):
    """Each table's title: the text just before it (the page prints a heading over every table)."""
    out, last = [], 0
    for a, b, rows in spans:
        pre = clean(h[max(last, a - 1500):a])
        out.append({"title": pre[-200:], "rows": rows})
        last = b
    return out


def read_a(h):
    spans = []
    for m in re.finditer(r"<table[^>]*>([\s\S]*?)</table>", h):
        rows = [[clean(c) for c in re.findall(r"<t[dh][^>]*>([\s\S]*?)</t[dh]>", tr)] for tr in re.findall(r"<tr[^>]*>([\s\S]*?)</tr>", m.group(1))]
        spans.append((m.start(), m.end(), [r for r in rows if r]))
    return titled(h, spans)


class _Cells(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.tables, self.rows, self.row, self.cell, self.at = [], None, None, None, None

    def handle_starttag(self, tag, attrs):
        if tag == "table":
            self.rows, self.at = [], self.getpos()
        elif tag == "tr" and self.rows is not None:
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self._close()
            self.cell = []

    def _close(self):
        if self.cell is not None and self.row is not None:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip())
        self.cell = None

    def handle_endtag(self, tag):
        if tag in ("td", "th"):
            self._close()
        elif tag == "tr" and self.row is not None:
            self._close()
            if self.row:
                self.rows.append(self.row)
            self.row = None
        elif tag == "table" and self.rows is not None:
            self.tables.append(self.rows)
            self.rows = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def read_b(h):
    p = _Cells()
    p.feed(h)
    return p.tables


def keep_page(d, _id, url, data, authority, kind="unofficial_page", mime="text/html", ext="html"):
    sha = hashlib.sha256(data).hexdigest()
    have = d.wc_college_docs.find_one({"_id": _id})
    if have and have.get("sha") == sha:
        return sha
    path = f"witcircle/college/{authority.lower().replace(' ', '_')}/unofficial/{sha}.{ext}"
    r = requests.put(f"{STORAGE}/objects/{path}", headers={"X-Storage-Key": storage_key(), "Content-Type": mime}, data=data, timeout=300)
    r.raise_for_status()
    upd = {"$set": {"authority": authority, "kind": kind, "source": "unofficial", "via": "neetugguidance.in (Career World, Kota)",
                    "url": url, "sha": sha, "bytes": len(data), "path": r.json().get("path", path),
                    "taken_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")}}
    if have:
        upd["$push"] = {"before": {k: have.get(k) for k in ("url", "sha", "bytes", "taken_at", "path")}}
    d.wc_college_docs.update_one({"_id": _id}, upd, upsert=True)
    return sha


def main():
    d = db()
    args = sys.argv[1:]
    again = "again" in args
    for n in [int(a) for a in args if a.isdigit()]:
        f = OUT / f"{n}.json"
        if f.exists() and not again:
            continue
        url = URL.format(n)
        raw = requests.get(url, headers=HEAD, timeout=60).content
        h = raw.decode("utf-8", "ignore")
        assert "<table" in h or "Cutoff" in h, f"{n}: not the cutoff page ({len(raw)} bytes)"
        sha = keep_page(d, f"ngg_cut_{n}", url, raw, STATE[n])
        a, b = read_a(h), read_b(h)
        same = [t["rows"] for t in a] == b
        pdfs = sorted(set(re.findall(r'href="(https?://[^"]+\.pdf)"', h, re.I)))
        f.write_text(json.dumps({"n": n, "state": STATE[n], "url": url, "sha": sha, "reads_agree": same, "pdfs": pdfs, "tables": a},
                                ensure_ascii=False, indent=0))
        print(n, STATE[n], len(a), "tables", "agree" if same else "DIFFER", len(pdfs), "pdfs", flush=True)
        time.sleep(1)


if __name__ == "__main__":
    main()
