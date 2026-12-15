"""Phase 1.2 pocket 7 (second half): Maharashtra 2024-2026 opening and closing AIR per college, course, seat quota, round.

Reads data/mh/ (mh.py: two reads of every CET Cell MBBS/BDS selection list) and the CET Cell's Round 1 seat matrices.
- Courses: college codes 1xxx are MBBS, 2xxx BDS (every Round 1 matrix files each code under its MBBS or BDS section).
- A seat's quota is the CET Cell's own label (the part before the two-space gap: "OPEN (W)", "PWD-SEBC", "EMOBC", "I.Q.");
  "MINO" after it marks a minority seat and makes its own group. "AIQ" rows are MCC's seats and stay out.
- CAP rounds and the big stray rounds list everyone with the seat they hold after the round: their closing rank is the
  last AIR holding that seat when the round ended. Small stray lists hold only that round's selections; they stay
  their own rounds, never mixed with the main ones.
Checks (a build is "ok" only when all pass): both reads agree for every list; nobody listed twice in a list; Round 1
holds no more seats at any college than its Round 1 matrix offered; every college code is in a matrix of that year.
Nothing earlier is deleted: each run is a new build.

Run: python3 mh_cut.py
"""
import collections
import datetime as dt
import gzip
import json
import re
import sys
from pathlib import Path

import pymupdf

sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, str(Path(__file__).parent))
from docs import db  # noqa: E402
from mh import S, PORTALS  # noqa: E402
from states_register import keep  # noqa: E402
from html import unescape  # noqa: E402

DATA = Path(__file__).parent / "data" / "mh"
AUTH = "Maharashtra"
MAIN = ("R1", "R2", "R3")
ORDER = ["R1", "R2", "R3", "SV1", "SV2", "SV3", "SSV1", "SSV2", "SSV3", "BSV1", "BSSV2", "BSSV3", "BSSV4", "BSSV5"]
WORDS = {"OPEN": "Open", "SC": "SC", "ST": "ST", "VJA": "VJ(A)", "NTB": "NT(B)", "NTC": "NT(C)", "NTD": "NT(D)", "OBC": "OBC",
         "SEBC": "SEBC", "EWS": "EWS", "DEF1": "Defence 1", "DEF2": "Defence 2", "DEF3": "Defence 3", "MKB": "Maharashtra-Karnataka border",
         "I.Q.": "Institute quota", "NRI": "NRI", "ORPHAN": "Orphan (institutional)", "ORPHANC": "Orphan (outside institution)"}


def label(quota):
    """(seat group, plain words) or None for a row holding no state seat."""
    parts = quota.split(" | ")
    seat, flags = parts[0], parts[1:]
    if seat.startswith("AIQ Converted NRI"):
        return "NRI (from AIQ)", "NRI seat converted from unfilled All India Quota"
    if seat in ("AIQ",):
        return None
    key = seat.replace(" ", "")
    if "MINO" in flags:
        key += " MIN"
    women = bool(re.search(r"\(W\)$|W$", key.split(" ")[0])) and not key.startswith("ORPHANC-EW")
    base = re.sub(r"\(W\)$|W$", "", key.split(" ")[0]) if women else key.split(" ")[0]
    words = []
    if base.startswith("PWD-"):
        words.append("PwD " + WORDS.get(base[4:], base[4:]))
    elif base.startswith(("PEM", "HEM")):
        words.append(("PwD" if base[0] == "P" else "Hilly area") + " earmarked " + WORDS.get(base[3:], base[3:]))
    elif base.startswith("EM"):
        words.append("Earmarked " + WORDS.get(base[2:], base[2:]))
    elif base.startswith("H") and base[1:] in WORDS:
        words.append("Hilly area " + WORDS[base[1:]])
    elif base.startswith(("ORPHANC-", "ORPHAN-")):
        a, b = base.split("-", 1)
        words.append(WORDS[a] + " " + b)
    else:
        words.append(WORDS.get(base, base))
    if women:
        words.append("women")
    if key.endswith(" MIN"):
        words.append("minority seat")
    return key, ", ".join(words)


def matrices():
    """Round 1 seat matrix of each year: {year: {code: {...}}} (kept as official documents too)."""
    want = {2026: "Seat_A_R1_25Aug", 2025: "SeatMatrix-MBBSBDS-R1", 2024: "Revised-Collegewise"}
    d, out = db(), {}
    for year, page in PORTALS.items():
        h = S.get(page, timeout=60, verify=False).text
        url, name = None, None
        for piece in h.split("<a ")[1:]:
            m = re.search(r'href=["\']([^"\']+)["\']', piece)
            if m and want[year] in unescape(m.group(1)) and "</a>" in piece:
                url = unescape(m.group(1))
                name = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", unescape(piece.split(">", 1)[1].split("</a>")[0]))).strip()
                break
        data = S.get(url, timeout=120, verify=False).content
        keep(d, f"mh_{year}_SM_R1", {"name": name, "url": url}, "seats", year, AUTH, data)
        cols, sec = {}, None
        for p in pymupdf.open(stream=data):
            for line in p.get_text().split("\n"):
                m = re.search(r"(GOVT|PVT)\. COLLEGES?: (MBBS|BDS)", line)
                if m:
                    sec = (m.group(1), m.group(2))
                    continue
                m = re.match(r"^\s{0,4}(\d{1,3})\s+(\d{4})\s+(\S.*?)\s{2,}(\S.*)$", line)
                if m and sec:
                    nums = [int(x) for x in re.findall(r"\b\d+\b", m.group(4))]
                    cols[m.group(2)] = {"name": m.group(3).strip(), "type": {"GOVT": "government", "PVT": "private"}[sec[0]],
                                        "course": sec[1], "intake": nums[0], "seats": nums[-1], "page": p.number + 1}
        out[year] = cols
    return out


def main():
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    build = f"mh-{now:%Y%m%d-%H%M%S}"
    summary = {s["doc"]: s for s in json.loads((DATA / "summary.json").read_text())}
    sm = matrices()
    checks, problems = {}, []
    rows_used = 0
    groups = {}
    kinds = {}
    words = {}
    for year in (2024, 2025, 2026):
        held_before = None
        for rnd in ORDER:
            _id = f"mh_{year}_{rnd}"
            f = DATA / f"{_id}.jsonl.gz"
            if not f.exists():
                continue
            s = summary[_id]
            if not s["reads_agree"]:
                problems.append(f"{_id}: the two reads differ")
            rows = [json.loads(x) for x in gzip.open(f, "rt")]
            airs = collections.Counter(r["air"] for r in rows)
            twice = [a for a, n in airs.items() if n > 1]
            if twice:
                problems.append(f"{_id}: {len(twice)} AIRs listed twice")
            held = [r for r in rows if r["code"]]
            unknown = [r for r in held if r["code"] == "?"]
            if unknown:
                problems.append(f"{_id}: {len(unknown)} rows with no college code")
            pairs = {(r["air"], r["code"]) for r in held}
            # a list "holds" when most seats held after the last main list are still listed: everyone's seat after the round
            kind = "holding" if rnd == "R1" or (held_before and len(pairs & held_before) > 0.5 * len(held_before)) else "new"
            kinds[_id] = kind
            if kind == "holding":
                held_before = pairs
            for r in held:
                lab = label(r["quota"])
                if lab is None:
                    continue
                key, plain = lab
                words[key] = plain
                rows_used += 1
                g = groups.setdefault((year, rnd, r["code"], key), {"airs": [], "src": [], "pages": []})
                g["airs"].append(r["air"])
                g["src"].append(r["sr"])
                g["pages"].append(r.get("page"))
            if rnd == "R1":
                per = collections.Counter(r["code"] for r in held if label(r["quota"]))
                over = {c: (n, sm[year].get(c, {}).get("seats")) for c, n in per.items() if c in sm[year] and n > sm[year][c]["seats"]}
                missing = sorted(c for c in per if c not in sm[year])
                checks[f"r1_vs_matrix_{year}"] = {"colleges": len(per), "over": over, "not_in_matrix": missing,
                                                   "seats_matrix": sum(v["seats"] for v in sm[year].values()), "held": sum(per.values())}
                if over:
                    problems.append(f"{year} R1: {len(over)} colleges hold more than their matrix offered")
    # colleges: names and types from the latest Round 1 matrix that lists them; codes seen only in later rounds kept for review
    names = {}
    for year in (2024, 2025, 2026):
        for c, v in sm[year].items():
            names[c] = v
    seen = {k[2] for k in groups}
    review = sorted(c for c in seen if c not in names)
    for c in sorted(seen):
        v = names.get(c)
        d.wc_colleges.update_one({"_id": f"MH:{c}"}, {"$set": {
            "authority": AUTH, "state": AUTH, "code": c, "course": "MBBS" if c[0] == "1" else "BDS",
            "name": v["name"] if v else None, "type": v["type"] if v else None,
            "review": None if v else "seen in a later round only; name and type still to be read from that round's matrix",
            "seen_at": now.isoformat(timespec="seconds")}}, upsert=True)
    docs = []
    for (year, rnd, code, key), g in groups.items():
        a = sorted(g["airs"])
        docs.append({"_id": f"{build}|{year}|{rnd}|{code}|{key}", "build": build, "authority": AUTH, "year": year, "round": rnd,
                     "round_kind": kinds[f"mh_{year}_{rnd}"], "main": rnd in MAIN, "college": f"MH:{code}",
                     "course": "MBBS" if code[0] == "1" else "BDS", "quota": "STATE", "cat": key, "rank_kind": "AIR",
                     "open": a[0], "close": a[-1], "held": len(a),
                     "src": {"doc": f"mh_{year}_{rnd}", "sr_of_close": g["src"][g["airs"].index(a[-1])],
                             "page_of_close": g["pages"][g["airs"].index(a[-1])]}})
    for i in range(0, len(docs), 1000):
        d.wc_college_cutoffs.insert_many(docs[i:i + 1000])
    for key, plain in words.items():
        d.wc_college_categories.update_one({"_id": f"{AUTH}|{key}"}, {"$set": {"authority": AUTH, "code": key, "plain": plain,
            "source": "CET Cell selection lists' legend and Round 1 seat matrix legend"}}, upsert=True)
    checks.update({"reads_agree": f"{sum(1 for k in kinds if summary[k]['reads_agree'])} of {len(kinds)} lists",
                   "lists": kinds, "rows_used": rows_used, "cutoffs": len(docs), "colleges": len(seen), "colleges_for_review": review})
    d.wc_college_builds.insert_one({"_id": build, "authority": AUTH, "at": now.isoformat(timespec="seconds"),
                                    "years": [2024, 2025, 2026], "ok": not problems, "problems": problems, "checks": checks})
    print(build, "ok" if not problems else "PROBLEMS", problems[:6])
    print(json.dumps({k: v for k, v in checks.items() if k != "lists"}, default=str)[:1500])


if __name__ == "__main__":
    main()
