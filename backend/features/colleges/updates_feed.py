"""Phase 42c pocket 22 (REQ-1030): the shared exam Updates feed per stream (JoSAA, CSAB, JEE Main / Advanced, WBJEE;
NEET UG, MCC). The curated file data/colleges/updates_feed.json holds official links only, each with the official
page it was found on and the day it was checked.

    python -m features.colleges.updates_feed check     the file through the Updates link rules, then every link's HTTP status

The app reads it through feed(stream): every item passes the college.v3 Updates link rules (v3._link with updates=True:
official domain, a real URL); an item that fails is left out and logged, never shown. Read-only: nothing writes it at runtime."""
import copy
import json
import logging
import sys
from functools import lru_cache
from pathlib import Path

from features.colleges import v2, v3
from features.colleges.check import Bad

FILE = Path(__file__).resolve().parents[2] / "data" / "colleges" / "updates_feed.json"
log = logging.getLogger(__name__)


def items_of(raw: dict, stream: str) -> tuple:
    """-> (checked items as the phone's link rows, problems)."""
    out, problems = [], []
    for i, it in enumerate((raw.get(stream) or {}).get("items", []), 1):
        f = f"{stream} #{i}"
        try:
            row = v3._link(it, f, "", True)
            src = v3.link(it.get("source"), f + ".source")
            if not v2.official(src, ""):
                raise Bad(f"{f}.source: '{v2.host(src)}' official domain nahi.")
            row["checked_on"] = v2.day(it.get("checked_on"), f + ".checked_on")
            row["source"] = src
            row.setdefault("sub", v3.link_sub(row) or v2.host(row["url"]))
            out.append(row)
        except Bad as e:
            problems.append(str(e))
    return out, problems


@lru_cache(maxsize=1)
def _load() -> dict:
    raw = json.loads(FILE.read_text())
    res = {}
    for stream in v2.STREAMS:
        items, problems = items_of(raw, stream)
        for p in problems:
            log.warning("updates feed: left out: %s", p)
        title = (raw.get(stream) or {}).get("title", "Exam updates")
        res[stream] = {"stream": stream, "title": title, "items": items, "tabs": tabs_of(items, title, stream),
                       "sources": list(dict.fromkeys(i["source"] for i in items)),
                       "checked_on": max((i["checked_on"] for i in items), default=None)}
    return res


def tabs_of(items: list, title: str, stream: str) -> list:
    """The feed as checked college.v3 links tabs (as many rows as the checker's limits and the height estimate let a tab
    hold: one screen each), so the phone draws them as they are, under the college's own Updates tabs."""
    out, cur = [], []

    def tab(rows):
        t = {"kind": "links", "title": f"{title} (contd.)" if out else title, "links": [{k: r[k] for k in ("icon", "label", "chip", "sub", "url", "date") if k in r} for r in rows],
             "sources": list(dict.fromkeys(r["source"] for r in rows)), "checked_on": max(r["checked_on"] for r in rows)}
        return v3.tab(t, f"{stream} feed", stream, "", "updates")

    for r in items:
        try:
            tab(cur + [r])
            cur.append(r)
        except Bad:
            if cur:
                out.append(tab(cur))
            cur = [r]
    if cur:
        out.append(tab(cur))
    return out


def feed(stream: str) -> dict:
    return copy.deepcopy(_load()[stream])  # a copy: no caller can change the cached feed


def main(argv: list) -> int:
    if argv[:1] != ["check"]:
        print(__doc__)
        return 0 if argv[:1] in (["-h"], ["--help"]) else 2
    from features.colleges.research import links, net
    raw = json.loads(FILE.read_text())
    bad = {s: items_of(raw, s)[1] for s in v2.STREAMS}
    urls = [u for s in v2.STREAMS for it in raw[s]["items"] for u in (it["url"], it["source"])]
    rep = {"rules": bad, **links.check([("updates feed", {"sources": list(dict.fromkeys(urls))})])}
    net.out(rep, None)
    return 1 if any(bad.values()) or rep["dead"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
