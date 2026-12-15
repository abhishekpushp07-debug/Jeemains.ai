"""Phase 1.2 pocket 6: Uttar Pradesh, from DGME UP's own "Institute Wise Admitted / Allotted Candidates List".

upneet.gov.in shows, for each of its colleges, every candidate allotted in each round: course, round and the category
the seat was given under (e.g. "Round1 UROP"), the candidate's All India Rank, the date, and whether they later left.
Only those fields are kept. Names, fathers' names and roll numbers are never stored: each page's SHA-256 fingerprint
is kept instead, so the number can be traced to that page of the official site (college code + row).

Two independent reads of every page: A cuts the HTML with regular expressions, B walks it with Python's HTML parser;
the two must agree row for row. Output: /tmp/wc_states/up/<year>/<college>.json and wc_college_docs records
(kind "state_page"). Nothing is deleted.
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
import urllib3

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db  # noqa: E402

urllib3.disable_warnings()
B = "https://upneet.gov.in/vaccant_result/"
OUT = Path(__file__).parent / "data" / "up"  # on /app: /tmp is cleared by the environment
YEAR = 2026
P = "ctl00$ContentPlaceHolder1$"
HEAD = ["course", "serial", "round_cat", "roll", "name", "father", "rank", "date", "left_inst", "left_course"]
KEEP = ("course", "serial", "round_cat", "rank", "date", "left_inst", "left_course")


def hidden(h):
    return {m.group(1): unescape(m.group(2)) for m in re.finditer(r'<input type="hidden" name="([^"]+)" id="[^"]*" value="([^"]*)"', h)}


def clean(s):
    return re.sub(r"\s+", " ", unescape(re.sub(r"<[^>]+>", " ", s))).strip()


def read_a(h):
    """Read A: regular expressions over the result table's rows."""
    rows = []
    for tb in re.findall(r"<table[^>]*>([\s\S]*?)</table>", h):
        for tr in re.findall(r"<tr[^>]*>([\s\S]*?)</tr>", tb):
            cells = [clean(c) for c in re.findall(r"<td[^>]*>([\s\S]*?)</td>", tr)]
            if len(cells) == len(HEAD) and cells[1].isdigit():
                rows.append(dict(zip(HEAD, cells)))
    return rows


class _Cells(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.rows, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag == "td" and self.row is not None:
            self._close()  # a cell left open ends where the next begins (as a browser reads it)
            self.cell = []

    def _close(self):
        if self.cell is not None and self.row is not None:
            self.row.append(re.sub(r"\s+", " ", "".join(self.cell)).strip())
        self.cell = None

    def handle_endtag(self, tag):
        if tag == "td":
            self._close()
        elif tag == "tr" and self.row is not None:
            self._close()
            self.rows.append(self.row)
            self.row = None

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)


def read_b(h):
    """Read B: Python's HTML parser, cell by cell. Private colleges' pages leave the round's cell open, so the round
    ("Round2") and the category ("UROP") arrive as two cells: they are one column, joined back."""
    p = _Cells()
    p.feed(h)
    out = []
    for r in p.rows:
        if len(r) == len(HEAD) + 1 and re.match(r"(Round-?\d|(\w+ )?Stray)", r[2]) and re.fullmatch(r"[A-Z]{4}", r[3]):  # "Round-5", "Second Stray Round" too
            r = r[:2] + [f"{r[2]} {r[3]}"] + r[4:]
        if len(r) == len(HEAD) and r[1].isdigit():
            out.append(dict(zip(HEAD, r)))
    return out


def session():
    s = requests.Session()
    s.headers["User-Agent"] = "Mozilla/5.0 (Witcircle college data; official sources only)"
    h = s.get(B + "vseat_stream.aspx", timeout=60, verify=False).text
    f = hidden(h)
    f["__EVENTTARGET"] = P + "3"  # "UP NEET UG Counseling -2026"
    s.post(B + "vseat_stream.aspx", data=f, timeout=60, verify=False)
    return s


def main():
    d = db()
    s = session()
    page = s.get(B + "onallotmainCStatus.aspx", timeout=60, verify=False).text
    sel = re.search(r'<select name="ctl00\$ContentPlaceHolder1\$DDL_Institute"[^>]*>([\s\S]*?)</select>', page).group(1)
    colleges = [(v, clean(t)) for v, t in re.findall(r'<option[^>]*value="(\d+)"[^>]*>([^<]*)<', sel)]
    out = OUT / str(YEAR)
    out.mkdir(parents=True, exist_ok=True)
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    total, differ = 0, []
    again = "again" in sys.argv[1:]
    for code, name in colleges:
        if not again and (out / f"{code}.json").exists() and d.wc_college_docs.find_one({"_id": f"up_{YEAR}_ALLOT_{code}"}):
            continue  # read already (a stopped run starts again where it stopped)
        f = hidden(page)
        f.update({P + "DDL_Institute": code, P + "Submit": "Submit"})
        h = s.post(B + "onallotmainCStatus.aspx", data=f, timeout=120, verify=False).text
        a, b = read_a(h), read_b(h)
        if [[r[k] for k in KEEP] for r in a] != [[r[k] for k in KEEP] for r in b]:
            differ.append(code)
        rows = [{k: r[k] for k in KEEP} | {"who": hashlib.sha256(r["roll"].encode()).hexdigest()[:16]} for r in a]  # "who": same person, not who
        (out / f"{code}.json").write_text(json.dumps({"college": code, "name": name, "rows": rows}, ensure_ascii=False))
        sha = hashlib.sha256(h.encode()).hexdigest()
        _id = f"up_{YEAR}_ALLOT_{code}"
        have = d.wc_college_docs.find_one({"_id": _id})
        upd = {"$set": {"authority": "Uttar Pradesh", "kind": "state_page", "year": YEAR, "college": code, "college_name": name,
                        "url": B + "onallotmainCStatus.aspx", "how": "UP NEET UG Counseling-2026 → Institute Wise Admitted / Allotted Candidates List → this college",
                        "sha": sha, "rows": len(rows), "kept": "fingerprint and the non-personal columns only (the page shows candidates' names)", "taken_at": now}}
        if have and have.get("sha") != sha:
            upd["$push"] = {"before": {k: have.get(k) for k in ("sha", "rows", "taken_at")}}
        d.wc_college_docs.update_one({"_id": _id}, upd, upsert=True)
        total += len(rows)
        time.sleep(0.5)
    print(len(colleges), "colleges", total, "rows", "reads differ at", differ or "none")


if __name__ == "__main__":
    main()
