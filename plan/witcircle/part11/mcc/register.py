"""Pocket 1.1.1: every MCC UG document, listed from MCC's own pages (archive + current events).

Reads https://mcc.nic.in/archive-ug/ and https://mcc.nic.in/current-events-ug/, keeps each PDF once (title, link, size,
date in its path), sorts out what it is (result / seat matrix / fee / bulletin / other) and which counselling year it
belongs to, and writes register.json beside this file. Nothing is downloaded here.
"""
import json
import re
import sys
from pathlib import Path

import requests

HERE = Path(__file__).parent
PAGES = ["https://mcc.nic.in/archive-ug/", "https://mcc.nic.in/current-events-ug/"]
H = {"User-Agent": "Mozilla/5.0 (Witcircle college data; contact owner)"}


def clean(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", s)).strip()


def kind_of(title: str) -> str:
    t = title.lower()
    if "refund" in t or "security deposit" in t:
        return "refund"
    if "seat matrix" in t or "vacancy" in t and "seat" in t or "clear vacancy" in t or "virtual vacancy" in t or "addition of seats" in t or "newly added" in t:
        return "seats"
    if "result" in t or "allotment" in t:
        return "result"
    if "fee" in t:
        return "fee"
    if "bulletin" in t:
        return "bulletin"
    return "other"


def year_of(title: str, url: str):
    m = re.findall(r"20(2[3-7])", title)
    if m:
        return 2000 + int(m[-1])
    m = re.search(r"/uploads/(20\d\d)/(\d\d)/", url)
    if not m:
        return None
    y, mo = int(m.group(1)), int(m.group(2))
    return y if mo >= 6 else y - 1  # counselling runs July to the next spring


def main():
    seen = {}
    for page in PAGES:
        html = requests.get(page, headers=H, timeout=60).text
        for href, inner in re.findall(r'href="([^"]+\.pdf)"[^>]*>(.*?)</a>', html, re.S):
            title = clean(inner)
            size = re.search(r"View\s*\(([^)]+)\)", title)
            row = seen.setdefault(href, {"url": href, "title": "", "size": None, "pages": set()})
            row["pages"].add(page)
            if size:
                row["size"] = size.group(1)
            elif title and not title.startswith("View") and len(title) > len(row["title"]):
                row["title"] = title
    out = []
    for r in seen.values():
        m = re.search(r"/uploads/(20\d\d)/(\d\d)/", r["url"])
        out.append({"url": r["url"], "title": r["title"], "size": r["size"], "uploaded": f"{m.group(1)}-{m.group(2)}" if m else None,
                    "kind": kind_of(r["title"]), "year": year_of(r["title"], r["url"]), "found_on": sorted(r["pages"])})
    out.sort(key=lambda r: (r["uploaded"] or "", r["url"]))
    (HERE / "register.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    by = {}
    for r in out:
        by.setdefault((r["year"], r["kind"]), 0)
        by[(r["year"], r["kind"])] += 1
    print(len(out), "documents")
    for k in sorted(by, key=lambda k: (k[0] or 0, k[1])):
        print(k, by[k])


if __name__ == "__main__":
    sys.exit(main())
