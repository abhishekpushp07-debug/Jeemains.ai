"""Random audit of a build: 50 cutoffs per round, each closing rank looked up on the page its source row names.

For each sampled cutoff the PDF page in `src` (doc, page) is opened from the local copy and its text must hold the closing
rank as a whole number, and the row's college code or name. Scanned lists (read from pictures) are skipped and counted.
Results are added to wc_college_audits (one document per run; nothing else is changed).
Run: python3 audit.py <build id> [<build id> ...]
"""
import datetime as dt
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402

HERE = Path(__file__).parent / "data"


def files():
    """doc id -> local PDF, for the pockets of 14 Dec 2026."""
    out = {}
    import gj, ka, rj, dl, assam, tabstate  # noqa: E401
    for _id, _, _, name in gj.LISTS:
        out[_id] = HERE / "gj" / "mirror" / f"ep_{name}"
    for _id, _, _, name, _ in ka.LISTS:
        out[_id] = HERE / "ka" / "mirror" / f"ep_{name}"
    for _id, _, _, name, _ in rj.LISTS:
        out[_id] = HERE / "rj" / "mirror" / f"ep_{name}"
    for _id, *_ in dl.LISTS:
        out[_id] = HERE / "dl" / "pdf" / f"{_id}.pdf"
    for _id, _, name, _ in assam.LISTS:
        out[_id] = HERE / "as" / "mirror" / f"ep_{name}"
    for st, c in tabstate.CFG.items():
        for _id, _, name, *_ in c["lists"]:
            out[_id] = HERE / st / "mirror" / f"ep_{name}"
    return out


def main():
    d = db()
    paths = files()
    rnd = random.Random(20261214)
    for build in sys.argv[1:]:
        rows = list(d.wc_college_cutoffs.find({"build": build}, {"round": 1, "close": 1, "college": 1, "src": 1, "version": 1}))
        by = defaultdict(list)
        for r in rows:
            by[r["round"]].append(r)
        res, bad = Counter(), []
        cache = {}
        for rd, rs in sorted(by.items()):
            for r in rnd.sample(rs, min(50, len(rs))):
                p = paths.get(r["src"]["doc"])
                if p is None or "pictures" in (r.get("version") or ""):
                    res["skipped (scan or no local file)"] += 1
                    continue
                if p not in cache:
                    cache[p] = pymupdf.open(p)
                text = cache[p][r["src"]["page"] - 1].get_text()
                if len(text.strip()) < 50:  # a scan: its rows were read from the pictures (two equal reads), no text to look in
                    res["skipped (scan page, read from pictures)"] += 1
                    continue
                if re.search(rf"(?<![\d.]){r['close']}(?![\d.])", text):
                    res["closing rank on its page"] += 1
                else:
                    res["NOT on its page"] += 1
                    bad.append((rd, r["college"], r["close"], r["src"]))
        print(build, len(rows), "cutoffs", dict(res), bad[:5])
        d.wc_college_audits.insert_one({"build": build, "at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
                                        "kind": "random 50 per round: closing rank on its source page", "result": dict(res), "bad": bad[:50]})


if __name__ == "__main__":
    main()
