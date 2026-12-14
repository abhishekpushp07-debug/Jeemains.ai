"""Phase 1.2 pocket 6b: Uttar Pradesh 2024 and 2025 from an unofficial copy (owner, 14 Dec 2026: aggregator copies may be
used where official lists are missing, marked "unofficial"). UP publishes its allotted lists only as live pages for the
running year (up.py / up_cut.py built 2026 from them); 2024 and 2025 are on no official page or archive.

Source: neetugguidance.in's UP "Cutoff" page (ngg.py: kept + two reads, data/ngg/35.json) for 2025, and the PDF the same
page links for 2024 ("U.P. Cutoff 2024", printed from the page when it showed 2024; up_ngg24.py reads it).
2025 tables used (MBBS, UP state quota, closing NEET All India Rank + score as the page prints them):
  - Government colleges, round and college-wise (one table per college, UR / OBC / EWS / SC / ST x R1, R2, Mop-up (R3),
    Stray (R4), Special Stray (R5));
  - Government colleges, college-wise "Last Closing AIR" (all rounds): kept as round "ALL";
  - Private colleges round and college-wise (open seats) and private minority colleges (MM / JM seats).
Colleges are matched to UP's own codes (2026 official build, wc_colleges "UP:<code>") by city and name words; every
match is written to data/up/ngg_map.json (method kept) for review.

Checks: the two reads agreed; every value a number or "-"/"NA"; across a year, a larger AIR never has a higher score
(a misplaced cell breaks it); the "Last Closing AIR" table equals the largest round value where both exist.
Run as part of up_unof.py (build). Nothing is deleted.
"""
import difflib
import json
import re
from pathlib import Path

DATA = Path(__file__).parent / "data"
CATS = ("UR", "OBC", "EWS", "SC", "ST")
R5 = ("R1", "R2", "R3", "STRAY", "SPECIAL_STRAY")  # Round 1, Round 2, Mop-up (R3), Stray (R4), Special Stray (R5)
ROUND_NAME = {"R1": "Round 1", "R2": "Round 2", "R3": "Mop-up Round (Round 3)", "STRAY": "Stray Vacancy Round (Round 4)",
              "SPECIAL_STRAY": "Special Stray Round (Round 5)", "ALL": "Last closing rank, all rounds"}
CITY = {"allahabad": "prayagraj", "pragyraj": "prayagraj", "bulandsahar": "bulandshahr", "aurayia": "auraiya", "orai": "jalaun",
        "sahjahanpur": "shahjahanpur", "amroaha": "amroha", "lakhimpuri": "lakhimpur khiri",
        "chandauil": "chandauli", "sonebhadra": "sonbhadra", "siddharthnagar": "siddharth nagar", "etamdapur": "agra",
        "faizabad": "ayodhya"}
ABBR = {"asmc": "autonomous state medical college", "asmcl": "autonomous state medical college", "gmc": "government medical college",
        "mc": "medical college", "kgmu": "king george medical university", "gims": "government institute of medical sciences",
        "gsvm": "ganesh shanker vidharthi memorial", "llrm": "lala lajpat rai memorial", "mln": "moti lal nehru", "mlb": "maharani laxmibai",
        "sn": "sarojini naidu", "rml": "ram manohar lohia", "ims": "institute of medical sciences", "ums": "university of medical sciences",
        "up": "uttar pradesh", "esic": "esic", "hosp": "hospital", "inst": "institute", "med": "medical", "sci": "sciences",
        "coll": "college", "srms": "sri rammurti smarak"}


def words(name):
    s = re.sub(r"[^a-z ]", " ", name.lower().replace("&", " and ").replace(".", " "))
    return [w2 for w in s.split() for w2 in ABBR.get(w, w).split()]


def city_of(name):
    """The place: the last comma part of the name (or its last word), as one normalised string."""
    s = re.sub(r"\((?:muslim|jain)[^)]*\)?|\[[^\]]*\]|\(asmc\)", " ", name.lower()).strip(" .")
    part = s.split(",")[-1] if "," in s else s.split()[-1]
    ws = [CITY.get(w, w) for w in re.sub(r"[^a-z ]", " ", part).split() if w not in ("distt", "dist", "district")]
    return " ".join(ws)


def matcher(colleges):
    """colleges: {code: (name, type)} from UP's own list. Returns match(name, kind) -> (code, method)."""
    prepared = {c: (city_of(n), " ".join(words(n)), t) for c, (n, t) in colleges.items()}

    def match(name, kind, minority=None):
        ws = words(name)
        place = city_of(name)
        pool = [c for c, (cw, _, t) in prepared.items() if t == kind and int(c) < 100 and
                (minority is None or ("minority" in colleges[c][0].lower()) == minority)]
        same_city = [c for c in pool if prepared[c][0] == place]
        cand = same_city or pool
        scored = sorted(((difflib.SequenceMatcher(None, " ".join(ws), prepared[c][1]).ratio(), c) for c in cand), reverse=True)
        if not scored:
            return None, "none"
        if len(same_city) == 1:
            return same_city[0], "city"
        lead = [c for c in same_city if words(colleges[c][0])[:1] == ws[:1]]  # "Rama ..., Kanpur" vs "Naraina ..., Kanpur"
        if len(lead) == 1 and len(same_city) > 1:
            return lead[0], "city+first word"
        best, second = scored[0], scored[1] if len(scored) > 1 else (0, None)
        if best[0] >= 0.5 and best[0] - second[0] >= 0.08:
            return best[1], f"city+words {best[0]:.2f}/{second[0]:.2f}"
        return None, f"unsure {[(round(s, 2), c) for s, c in scored[:3]]}"
    return match


def num(cell):
    """'18495' -> 18495; '-', 'NA', '' -> None; '18495 32482R4' -> [18495, 32482] (a later-round value beside it)."""
    vals = [int(x) for x in re.findall(r"(\d+)(?:G|\(R\d\)|R\d)?", cell or "")]
    if not vals:
        if (cell or "").strip() not in ("", "-", "–", "NA", "N/A", "--"):
            raise ValueError(f"unread cell {cell!r}")
        return None
    return vals


def rows_2025(page, match):
    """-> (cutoff rows [{college, cat, round, close, score, src}], problems, map)"""
    out, problems, mapping = [], [], {}
    t = page["tables"]

    def code_of(name, kind, minority=None):
        if name not in mapping:
            mapping[name] = match(name, kind, minority)
        return mapping[name][0]

    for i, tab in enumerate(t):
        title = tab["title"].lower()
        rows = tab["rows"]
        head = rows[0] if rows else []
        if head[:3] == ["S.No.", "College Name", "Category"]:  # government, one college per table
            name = rows[2][1]
            code = code_of(name, "government")
            for j, r in enumerate(rows[2:], start=2):
                k = next((x for x, c in enumerate(r) if c in CATS), None)
                if k is None:
                    problems.append(f"t{i} r{j}: no category {r[:3]}")
                    continue
                vals = r[k + 1:]
                if len(vals) != 10:
                    problems.append(f"t{i} r{j}: {len(vals)} values")
                    continue
                for n, rnd in enumerate(R5):
                    air, score = num(vals[2 * n]), num(vals[2 * n + 1])
                    if air:
                        out.append({"name": name, "college": code, "kind": "government", "cat": r[k], "round": rnd, "close": air[-1],
                                    "score": score[-1] if score else None, "src": {"table": i, "row": j}})
        elif head[:2] == ["S.No.", "College Name"] and "college wise" in title and "government" in title:  # last closing, all rounds
            for j, r in enumerate(rows[2:], start=2):
                name, code = r[1], code_of(r[1], "government")
                for n, cat in enumerate(CATS):
                    air, score = num(r[2 + 2 * n]), num(r[3 + 2 * n])
                    if air:
                        out.append({"name": name, "college": code, "kind": "government", "cat": cat, "round": "ALL", "close": max(air),
                                    "score": min(score) if score else None, "src": {"table": i, "row": j}, "cell": r[2 + 2 * n]})
        elif head[:2] == ["S.No.", "Colleges"] and "private" in title:
            minority = "minority" in title
            n_rounds = (len(head) - 7)
            for j, r in enumerate(rows[2:], start=2):
                name = r[1]
                code = code_of(name, "private", minority)
                vals = r[7:]
                if len(vals) != 2 * n_rounds:
                    problems.append(f"t{i} r{j}: {len(vals)} values for {n_rounds} rounds")
                    continue
                cat = ("JM" if "teerthank" in name.lower() else "MM") if minority else "OPEN"
                for n in range(n_rounds):
                    air, score = num(vals[2 * n]), num(vals[2 * n + 1])
                    if air:
                        out.append({"name": name, "college": code, "kind": "private", "cat": cat, "round": R5[n], "close": air[-1],
                                    "score": score[-1] if score else None, "src": {"table": i, "row": j}})
    return out, problems, mapping


def monotone(rows):
    """A larger AIR never has a higher NEET score in one year: the pairs that break it."""
    pts = sorted({(r["close"], r["score"]) for r in rows if r["score"] is not None})
    bad, low = [], None
    for air, score in pts:
        if low is not None and score > low[1]:
            bad.append((low, (air, score)))
        if low is None or score <= low[1]:
            low = (air, score)
    return bad


def last_vs_rounds(rows):
    """Where a college has both, its "Last Closing AIR" equals its largest round value."""
    best, last = {}, {}
    for r in rows:
        k = (r["college"], r["cat"])
        if r["round"] == "ALL":
            last[k] = r["close"]
        else:
            best[k] = max(best.get(k, 0), r["close"])
    both = [k for k in last if k in best]
    return len(both), [(k, last[k], best[k]) for k in both if last[k] != best[k]]


if __name__ == "__main__":
    import sys
    sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
    from docs import db
    d = db()
    colleges = {c["_id"][3:]: (c["name"], c.get("type")) for c in d.wc_colleges.find({"authority": "Uttar Pradesh"})}
    page = json.loads((DATA / "ngg" / "35.json").read_text())
    rows, problems, mapping = rows_2025(page, matcher(colleges))
    print(len(rows), "rows", problems[:5])
    for k, (c, m) in mapping.items():
        print(f"{k[:50]:50} -> {c} {colleges.get(c, ('?',))[0][:50] if c else ''} [{m}]")
    print("monotone breaks", monotone(rows)[:10])
    print("last vs rounds", last_vs_rounds(rows))
