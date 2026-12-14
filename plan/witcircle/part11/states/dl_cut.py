"""Phase 1.2 pocket 2b (build): Delhi's GGSIPU MBBS (code 103) opening and closing ranks, 2024-2026, into the database.

From dl.py's rows (both reads agreed; scanned lists: two picture reads agreed). GGSIPU's round lists hold every seat
held after the round (about 255 rows each round), so a round's opening / closing rank per institute, quota and category
is the lowest / highest NEET rank holding such a seat after that round. 2024: GGSIPU published no separate Round 3 list
(its Round 4 file lists "reported candidates up to Round 3 and allotted during Round 4": used as Round 4); noted.

Third look: GGSIPU's own "Cutoff Report" per round (Min Rank / Max Rank per institute and category+quota column, e.g.
OPNOHS = OPNO seats, HS quota): every value is compared with the list's own, equal or listed.
Writes wc_college_cutoffs (build "dl-<time>"), wc_colleges ("DL:<code>"), wc_college_categories, wc_college_notes,
wc_college_builds. Nothing is deleted.

Run: python3 dl_cut.py [dry]
"""
import datetime as dt
import gzip
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import pdfplumber

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
from docs import db  # noqa: E402
from rules import put  # noqa: E402
from dl import LISTS  # noqa: E402

STATE = "Delhi"
DATA = Path(__file__).parent / "data" / "dl"
COLLEGES = {"ACMS": ("Army College of Medical Sciences, Delhi Cantt, New Delhi", "private"),
            "BSA": ("Dr. Baba Saheb Ambedkar Medical College & Hospital, Rohini, Delhi", "government"),
            "NDMC": ("NDMC Medical College, Hindu Rao Hospital, Malka Ganj, Delhi", "government")}
ROUND_NAME = {"R1": "Round 1", "R2": "Round 2", "R2X": "Extended Round 2", "R3": "Round 3", "R4": "Round 4", "STRAY": "Stray Round",
              "SPECIAL_STRAY": "Special Stray Round"}
VERT = {"OP": "Open", "BC": "OBC (Delhi)", "SC": "SC", "ST": "ST", "EW": "EWS", "NO": "Army quota (wards of army personnel, ACMS)"}
HORI = {"NO": "no sub-category", "PH": "persons with disability", "DF": "defence personnel wards (priority i-vi)", "AF": "", "IA": ""}
QUOTA = {"HS": "Delhi (home state) quota", "OS": "outside Delhi", "AI": "All India (ACMS army quota)"}
WORDS = {"open": "OP", "obc": "BC", "bc": "BC", "sc": "SC", "st": "ST", "ews": "EW"}
SOURCE = {"name": "GGSIPU: MBBS (code 103) admission brochure / allotment lists", "url": "https://ipu.admissions.nic.in/"}


def college(inst):
    s = inst.lower()
    return "ACMS" if "army" in s else "BSA" if "bsa" in s or "ambedkar" in s else "NDMC" if "ndmc" in s or "hindu rao" in s else None


def cat_code(cat):
    """Codes as printed (OPNO, SCPH, NOIA ...); the 2025 Special Stray list prints words ("Open PH")."""
    c = cat.replace(" ", "").upper()
    if re.fullmatch(r"[A-Z]{4}", c):
        return "NOIA" if c == "NOAF" else c  # 2024 printed the army quota as NOAF, 2025-26 as NOIA (same seats)
    m = re.fullmatch(r"(open|obc|bc|sc|st|ews)\s*(ph|pwd|df|defence)?", cat.strip().lower())
    if cat.strip().lower() == "indian army":
        return "NOIA"
    return (WORDS[m.group(1)] + {"ph": "PH", "pwd": "PH", "df": "DF", "defence": "DF", None: "NO"}[m.group(2)]) if m else None


def report(path):
    """GGSIPU's Cutoff Report: {(college, cat, quota): (min, max)} (roman priority marks dropped)."""
    out = {}
    with pdfplumber.open(path) as pl:
        for t in pl.pages[0].extract_tables():
            head = None
            for row in t:
                cs = [" ".join((c or "").split()) for c in row]
                if "Institute" in cs:
                    head = cs
                    continue
                if not head or not cs or not cs[0].isdigit():
                    continue
                c = college(cs[head.index("Institute")])
                for h, v in zip(head, cs):
                    m = re.search(r"Min Rank - (\d+)\S* Max Rank - (\d+)", v)
                    if m and re.fullmatch(r"[A-Z]{6}", h):
                        out[(c, "NOIA" if h[:4] == "NOAF" else h[:4], h[4:])] = (int(m.group(1)), int(m.group(2)))
    return out


def main():
    dry = "dry" in sys.argv[1:]
    d = db()
    now = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    build = "dl-" + dt.datetime.now(dt.timezone.utc).strftime("%Y%m%d-%H%M%S")
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    checks, problems, third = Counter(), Counter(), Counter()
    cut, differs = {}, {}
    for _id, year, rnd, kind, url, title in LISTS:
        if kind == "cut":
            continue
        s = summary.get(_id)
        if not s or not s["reads_agree"] or s["checks"]:
            problems[f"{_id}: reads not agreed / checks {s and s['checks']}"] += 1
            continue
        g = defaultdict(list)
        for r in (json.loads(x) for x in gzip.open(DATA / f"{_id}.jsonl.gz", "rt")):
            checks["rows"] += 1
            c, k = college(r["inst"]), cat_code(r["cat"])
            if not c or not k or r["quota"] not in QUOTA:
                problems[f"{_id}: unread {r['inst'][:30]} / {r['quota']} / {r['cat']}"] += 1
                continue
            g[(c, k, r["quota"])].append((r["rank"], r["page"], r["sno"]))
        for key, v in g.items():
            lo, hi = min(v), max(v)
            cut[(year, rnd, *key)] = {"open": lo[0], "close": hi[0], "n": len(v), "src": {"doc": _id, "page": hi[1], "sno": hi[2]}}
        rep = DATA / "pdf" / f"{_id.replace('_REPORTED', '')}_CUT.pdf"
        if rep.exists() and not summary.get(rep.stem, {}).get("scanned"):
            want = report(rep)
            for key, (lo, hi) in want.items():
                have = cut.get((year, rnd, *key))
                third["compared"] += 1
                if have and (have["open"], have["close"]) == (lo, hi):
                    third["equal"] += 1
                elif have and key[1][2:] == "DF" and sorted((lo, hi)) == [have["open"], have["close"]]:
                    third["equal (defence seats, report prints them in priority order)"] += 1
                else:
                    # Not a reading error: both files are official and differ by design. The report counts every seat
                    # allotted in the round (before upgrades / non-joining); the list shows who holds a seat after it.
                    # The list is published; the report's numbers ride along on the row for the audit.
                    third[f"{_id} differs from its cutoff report"] += 1
                    differs[(year, rnd, *key)] = {"open": lo, "close": hi, "have": have and (have["open"], have["close"])}
    print(build, dict(checks), dict(third), len(cut), "groups")
    for k, v in list(problems.items())[:25]:
        print("  ", v, k)
    for k, v in differs.items():
        print("   report differs", k, v)
    if dry:
        return
    rows = [{"_id": f"{build}:{y}:{rnd}:DL:{c}:MBBS:{q}:{k}", "build": build, "authority": STATE, "year": y, "round": rnd,
             "round_name": ROUND_NAME[rnd], "version": "as published by GGSIPU", "stray": rnd in ("STRAY", "SPECIAL_STRAY"),
             "college": f"DL:{c}", "course": "MBBS", "quota": q, "cat": k, "open": v["open"], "close": v["close"], "held": v["n"],
             "new": None, "rank_kind": "AIR", "source": "official", "src": v["src"],
             **({"report": {x: differs[(y, rnd, c, k, q)][x] for x in ("open", "close")}} if (y, rnd, c, k, q) in differs else {})}
            for (y, rnd, c, k, q), v in cut.items()]
    d.wc_college_cutoffs.insert_many(rows, ordered=False)
    for c, (name, kind) in COLLEGES.items():
        put(d.wc_colleges, f"DL:{c}", {"name": name, "state": STATE, "type": kind, "authority": STATE, "build": build, "years": [2024, 2025, 2026]}, now)
    for k in sorted({r["cat"] for r in rows}):
        put(d.wc_college_categories, f"{STATE}:{k}", {"authority": STATE, "code": k, "plain": f"{VERT.get(k[:2], k[:2])}, {HORI.get(k[2:], k[2:])}".strip(", "),
                                                     "source": SOURCE, "review": "sub-category letters from the lists' own codes; brochure to confirm"}, now)
    put(d.wc_college_notes, f"STATE:{STATE}:2024:R3", {"state": STATE, "year": 2024, "round": "R3", "kind": "round-missing",
         "title": "Delhi (GGSIPU) 2024 Round 3: no separate list",
         "text": "GGSIPU published no separate Round 3 allotment list for MBBS 2024-25; its Round 4 file lists the candidates reported up to "
                 "Round 3 together with those allotted in Round 4, so Witcircle shows Round 4 for 2024.",
         "source": {"name": "GGSIPU: reported up to Round 3 and allotted during Round 04, MBBS 2024-25",
                    "url": "https://ipu.ac.in/Pubinfo2024/nt011024600p%20(6).pdf"}}, now)
    have = {r["round"] for r in rows if r["year"] == 2024}
    gaps = ["2024 R3"] + [f"{y} {r}" for y, r in ((2026, "STRAY"), (2026, "SPECIAL_STRAY")) if (y, r) not in {(x["year"], x["round"]) for x in rows}]
    for g in gaps[1:]:
        put(d.wc_college_notes, f"STATE:{STATE}:{g.replace(' ', ':')}", {"state": STATE, "year": int(g[:4]), "round": g[5:], "kind": "round-missing",
             "title": f"Delhi (GGSIPU) {g}: list not published", "text": f"GGSIPU's {g[:4]} {ROUND_NAME[g[5:]]} notices are schedules only; it posted no allotment list for that round on its sites (results were shown on candidate logins).",
             "source": {"name": "GGSIPU admissions news", "url": "https://ipu.admissions.nic.in/news-events/"}}, now)
    ok = not problems and len(rows) > 0 and have
    d.wc_college_builds.insert_one({"_id": build, "authority": STATE, "at": now, "ok": bool(ok), "years": sorted({r["year"] for r in rows}),
                                    "gaps": gaps, "checks": {**dict(checks), **{f"third {k}": v for k, v in third.items()}},
                                    "problems": dict(problems), "colleges": len({r["college"] for r in rows}), "sources": "official"})
    print(build, "ok" if ok else "NOT ok", len(rows), "rows")


if __name__ == "__main__":
    main()
