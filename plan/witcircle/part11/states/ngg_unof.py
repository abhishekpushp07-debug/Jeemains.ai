"""Phase 1.2 pocket 21: 2025 from the unofficial aggregator copy for states whose own 2025 lists are not reachable
(owner, 14 Dec 2026: coaching / aggregator copies may be used where official lists are missing, marked "unofficial").
Gujarat, Karnataka, Rajasthan: each state's 2026 rows = its newest checked official build, copied unchanged; 2025 = the
college-wise tables of neetugguidance.in's state "Cutoff" page (ngg.py: kept + read two ways, data/ngg/<n>.json).

Tables used (MBBS; closing NEET All India Rank + score as the page prints them; the aggregator's own category columns):
  - "cats" tables: one row per college, a (AIR, score) pair per category: the year's last closing (round "ALL");
  - "rounds" tables: one row per college, a (AIR, score) pair per round, one quota / category per table.
Checks before a value is used:
  1. both reads of the page agreed;
  2. the college is one of the state's own codes (2026 official build): name words + town, every match listed in
     data/<st>/ngg_map.json and checked by hand (FIXED below holds the hand-checked pairs the words alone do not settle);
  3. the printed score fits NTA's own 2025 rank-to-marks points (wc_rank_estimate, within 2 marks of its band): a value
     that does not is an aggregator slip, held out and listed;
  4. one value per college, quota, category, round: a college printed twice with the same numbers is kept once (counted),
     with other numbers it is a problem.
Writes wc_college_cutoffs (build "<st>-<time>"), wc_college_categories (aggregator columns, unofficial), wc_college_notes
(2025 now says which copy is used; the note's earlier text stays in its history), wc_college_builds. Nothing is deleted.

Run: python3 ngg_unof.py <Gujarat|Karnataka|Rajasthan> [dry]
"""
import datetime as dt
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent.parent / "mcc"))
sys.path.insert(0, "/app/backend")
from docs import db  # noqa: E402
from ngg import keep_page  # noqa: E402
from publish import marks_for  # noqa: E402
from rules import put  # noqa: E402
from up_unof import held_2024  # noqa: E402
import ngg24  # noqa: E402
import wc_rank_estimate as nta  # noqa: E402

DATA = Path(__file__).parent / "data"
PAGE = "https://neetugguidance.in/state-institute.php?colser_id=7&coldesc_id={}"
ROUND = {"round1": "R1", "r1": "R1", "ri": "R1", "round2": "R2", "r2": "R2", "mopupround": "R3", "r3": "R3",
         "strayround": "STRAY", "staryround": "STRAY", "lastround": "ALL"}
ROUND_NAME = {"R1": "Round 1", "R2": "Round 2", "R3": "Mop-up Round (Round 3)", "STRAY": "Stray Vacancy Round",
              "SSTRAY": "Special Stray Round", "ALL": "Last closing rank, all rounds"}
RJ_CATS = {"UR": "UR", "GEN": "UR", "OBC": "OBC", "EWS": "EWS", "MBC": "MBC", "SC": "SC", "ST": "ST", "SA": "SA"}
CONF = {
    "Gujarat": {"n": 13, "st": "gj", "tables": [
        ("Private Medical Colleges State Quota Cutoff 2025", "cats", {c: ("GQ", c) for c in ("OPEN", "EWS", "SE", "SC", "ST")}),
        ("Private Medical Colleges Management Quota Cutoff 2025", "cats", {"Management": ("MQ", "MQ"), "NRI": ("NQ", "NRI")})],
        "words": {"OPEN": "Open (aggregator's column; ACPUGMEC's OP)", "EWS": "EWS (aggregator's column; ACPUGMEC's EW)",
                  "SE": "Socially and educationally backward classes (SEBC)", "SC": "SC", "ST": "ST"}},
    "Karnataka": {"n": 18, "st": "ka", "tables": [
        ('Cutoff 2025 - "GM Quota"', "rounds", ("G", "GM")),
        ("Cutoff 2025 - GMP Quota", "rounds", ("P", "GMP")),
        ("Cutoff 2025 - (OPN Quota )", "rounds", ("P", "OPN")),
        ("Cutoff 2025 - OTH Quota", "rounds", ("Q", "OTH")),
        ("Cutoff 2025 - NRI Quota", "rounds", ("N", "NRI"))],
        "words": {}},
    "Rajasthan": {"n": 30, "st": "rj", "tables": [
        ('Government Medical Colleges State Quota "General/ Govt. Seat" Cut Off 2025', "cats",
         {k: ("Government", v) for k, v in RJ_CATS.items()}),
        ('Govt. Medical Colleges State Quota "Management/ Payment Seat" Cut Off 2025', "cats",
         {k: ("Management", v) for k, v in RJ_CATS.items()}),
        ("Government Medical Colleges NRI Quota Cut Off 2025", "rounds", ("NRI", "NRI")),
        ('Private Medical Colleges " General Quota" Cut Off 2025', "cats", {k: ("General", v) for k, v in RJ_CATS.items()}),
        ('Private Medical Colleges "Management Quota" - College-Wise Cut Off 2025', "cats",
         {k: ("Management", v) for k, v in RJ_CATS.items()})],
        "words": {"UR": "Unreserved (aggregator's column, boys and girls together)", "OBC": "OBC (aggregator's column)",
                  "EWS": "EWS (aggregator's column)", "MBC": "MBC (aggregator's column)", "SC": "SC (aggregator's column)",
                  "ST": "ST (aggregator's column)", "SA": "Saharia (aggregator's column)", "NRI": "NRI"}},
}
CONF["Gujarat"]["note24"] = ("The aggregator's copy (neetugguidance.in, PDF titled \"Gujarat MBBS Cutoff 2024\") was read too: it "
                             "holds college-wise tables for 2023 and 2018 only, and for 2024 just one category-wise line with "
                             "no college, so 2024 stays without college data.")
JK_CATS = {c: ("state", c) for c in ("OM", "OBC", "EWS", "SC", "ST1", "ST2")}
CONF["Jammu and Kashmir"] = {"n": 16, "st": "jk", "tables": [
    ("Jammu & Kashmir MBBS Government Medical College State Quota Cut Off -2025", "mf", JK_CATS),
    ("Jammu & Kashmir MBBS Government Medical College State Quota Cutoff 2024", "catrows",
     {"Open": ("state", "OM"), "OBC": ("state", "OBC"), "EWS": ("state", "EWS"), "SC": ("state", "SC"), "ST1": ("state", "ST1"),
      "ST2": ("state", "ST2"), "ST-Kargil": ("state", "STK"), "ST-Leh": ("state", "STL"),
      "Residents of Area Adjoining to Actual Line of Control": ("state", "ALC")}, 2024)],
    "words": {f"{c}-{g}": f"{c} ({g.lower()} candidates; aggregator's column, NEET All India Rank, not JKBOPEE's UT rank)"
              for c in ("OM", "OBC", "EWS", "SC", "ST1", "ST2", "STK", "STL", "ALC") for g in ("Male", "Female")}}
TR_CATS = {c: ("state", c) for c in ("UR", "OBC", "EWS", "SC", "ST")}
CONF["Tripura"] = {"n": 34, "st": "tr", "tables": [
    ("Tripura MBBS Government Medical Colleges Govt. Quota Cutoff 2025", "cats", TR_CATS),
    ("Tripura MBBS Private Medical Colleges Govt. Quota Cutoff 2025", "cats", TR_CATS),
    ("Tripura MBBS Private Medical Colleges State Management Quota Cutoff 2025", "cats",
     {c: ("management", c) for c in ("UR", "OBC", "SC", "ST")})],
    "words": {}}
# 2024: the aggregator's PDF of the page (ngg24.py reads it two ways); sections = (heading words, kind, quota / category)
CONF24 = {
    "Karnataka": {"pdf": "ka/unofficial/ka_cutoff_2024_ngg.pdf",
                  "url": "https://neetugguidance.in/upload_store/865544Karnataka%20cutoff%202024.pdf",
                  "sections": [("St. John's Medical College Categery Wise Cutoff 2024", "skip", None),
                               ("Private Medical Colleges State Quota Cutoff 2024 All India OPN", "rounds", ("P", "OPN")),
                               ("Government Medical College State Quota Cutoff 2024", "single", ("G", "GM")),
                               ("Private Medical Colleges State Quota Cutoff 2024 GMP", "rounds", ("P", "GMP"))]},
    "Rajasthan": {"pdf": "rj/unofficial/rj_cutoff_2024_ngg.pdf",
                  "url": "https://neetugguidance.in/upload_store/822661Rajasthan%20SQ%20Cutoff%202024.pdf",
                  "sections": [("Government Medical Colleges State Quota College-wise Cut Off 2024", "cats",
                                {k: ("Government", v) for k, v in RJ_CATS.items()}),
                               ("Government Medical Colleges NRI Quota Cut Off 2024", "single", ("NRI", "NRI")),
                               ("Private Medical Colleges General Quota College-wise Cut Off 2024", "cats",
                                {k: ("General", v) for k, v in RJ_CATS.items()}),
                               ("Private Medical Colleges Management Quota College-wise Cut Off 2024", "cats",
                                {k: ("Management", v) for k, v in RJ_CATS.items()})]},
}

ABBR = {"mc": "medical college", "ms": "medical sciences", "med": "medical", "sc": "sciences", "sci": "sciences",
        "inst": "institute", "govt": "government", "gmc": "government medical college", "int": "international",
        "bangaluru": "bangalore", "bengaluru": "bangalore", "bengalore": "bangalore", "mangaluru": "mangalore",
        "hasan": "hassan", "bellary": "ballari", "gulbarga": "kalaburagi", "belgaum": "belagavi", "mysuru": "mysore",
        "davangere": "davanagere", "baroda": "vadodara", "karmsad": "karamsad", "smimer": "surat municipal institute",
        "and": "", "of": "", "the": "", "&": "", "research": "", "centre": "", "center": "", "hospital": "", "rc": ""}
# hand-checked pairs (the aggregator's name, as it begins -> college code): where the words alone do not settle it, and
# where they settle it wrongly ("Mysore Medical College" is not JSS; "ESIC Medical College, Gulbarga" is not Rampure;
# "RNT MC" is not Geetanjali; "Jaipur National University ..." is JNU's institute, not NIMS). See ngg_map.json.
FIXED = {
    "CU Shah Medical College": "GJ:CUMED",
    "Mysore Medical College": "KA:M021", "ESIC Medical College, Gulbarga": "KA:M070", "ESI&PG, Medical College": "KA:M066",
    "Shri Atal Bihari Vajpayee": "KA:M082", "MS Ramaiah Medical College": "KA:M004", "Karnataka Institute of MS, Hubli": "KA:M031",
    "Father Mullers, Inst of MS": "KA:M050", "Gadag Institute of MS": "KA:M074", "Chikkaballapura Inst": "KA:M084",
    "Chikkballapura Institute": "KA:M084", "Dr Chandramma Dayanand Sagar": "KA:M083", "Chitradurga Medical College": "KA:M092",
    "Subbaiah Inst": "KA:M067", "Akash Institute": "KA:M078", "St. John's Medical College": "KA:M011",
    "Sri Chamundeshwari Medical College": "KA:M091", "S R Patil Medical College": "KA:M096", "Kempegowda Medical College": "KA:M003",
    "RNT MC Udaipur": "RJ:rntmedicalcollegeudaipur", "Jaipur National University Institute": "RJ:jnuinstituteformedicalsciencesresearchce",
    "ESIC Medical College and Hospital, Alwar": "RJ:employeesstateinsurancecorporationmedica",
    "Government Medical College, Bharatpur": "RJ:shrijagannathpahadiyamedicalcollegebhara",
    "JLN MC Ajmer": "RJ:jawaharlalnehrumedicalcollegeajmer", "SK GMC Sikar": "RJ:shrikalyangovtmedicalcollegesikar",
    "MG MC, Jaipur": "RJ:mahatmagandhimedicalcollegeandhospitalsi", "NIMS, Jaipur": "RJ:nationalinstituteofmedicalsciencesresear",
    "Dr. SS Tantia Medical College": "RJ:drsstantiamedicalcollegehospitalresearch",
    "Pacific MC & Hospital, Udaipur": "RJ:pacificmedicalcollegehospitalbhilokabedl",
    # the 2024 PDF's spellings
    "Bangalore Medical College, Bangalore": "KA:M001", "Mysore Government Medical College": "KA:M021",
    "ESI-Medical College & PGIMSR": "KA:M066", "Karnataka Institute of Medical Sciences, Hubli": "KA:M031",
    "Gadag Institute of Medical Sciences": "KA:M074", "C. Institute of Medical Sciences, Chamarajanagar": "KA:M075",
    "CHIKKABALLAPURA INS. OF MED. SC.": "KA:M084",
    "S.M.S. MC JAIPUR": "RJ:smsmedicalcollegejaipur", "ESIC MC ALWAR": "RJ:employeesstateinsurancecorporationmedica",
    "GMC Bharatpur": "RJ:shrijagannathpahadiyamedicalcollegebhara",
    "Sher-I-Kashmir Instt. of Medical Sciences": "JK:skimsmedicalcollegesrinagarskimsmcsgr",
    "Government Medical College, Rajaouri": "JK:governmentmedicalcollegerajourigmcrajouri",
    "Government Medical College, Baramula": "JK:governmentmedicalcollegebaramullagmcbaramull",
    "Agartala Government Medical College": "TR:agartalagovernmentmedicalcollegeagartalatripura",
    "Tripura Medical College and DR BRAM": "TR:tripuramedicalcollegedrbramteachinghospitalhapaniaagartala",
}


def words(name):
    s = re.sub(r"[^a-z0-9 ]", " ", name.lower().replace("&", " "))
    out = []
    for w in s.split():
        out += ABBR.get(w, w).split()
    return set(out)


def matcher(colleges):
    """name -> (code, official name, how). The best word match, kept only when it is clearly ahead of the next."""
    def match(name):
        c = next((v for k, v in FIXED.items() if name.startswith(k)), None)
        if c:
            return (c, colleges[c], "fixed (checked by hand)") if c in colleges else (None, None, f"fixed code {c} not known")
        w = words(name)
        scored = sorted(((len(w & words(n)) / len(w | words(n)), c, n) for c, n in colleges.items()), reverse=True)
        best, nxt = scored[0], scored[1]
        if best[0] >= 0.34 and best[0] - nxt[0] >= 0.1:
            return best[1], best[2], f"words {best[0]:.2f} (next {nxt[0]:.2f} {nxt[2][:40]})"
        return None, None, f"unsettled: {best[2][:40]} {best[0]:.2f} / {nxt[2][:40]} {nxt[0]:.2f}"
    return match


def num(v):
    v = v.strip()
    if v in ("", "-", "--", "NA", "N/A"):
        return None
    return int(v) if re.fullmatch(r"\d+", v) else v


def pairs_mf(a, s):
    """J&K 2025 prints a college's male and female closing in one cell: '9058M* 15038F*' / '558 544' (male first; a
    side not filled prints '-') -> [(gender, air, score)], or None when the cell does not read that way."""
    at, st = a.replace("*", "").split(), s.split()
    if len(at) != 2 or len(st) != 2:
        return None
    out = []
    for g, x, y in zip(("Male", "Female"), at, st):
        if x == "-" and y == "-":
            continue
        m = re.fullmatch(r"(\d+)([MF]?)", x)
        if not (m and y.isdigit()) or (m.group(2) and m.group(2) != g[0]):
            return None
        out.append((g, int(m.group(1)), int(y)))
    return out


def read_tables(page, conf):
    """-> rows [{year, name, quota, cat, round, close, score, table, row}], odd [str]."""
    rows, odd = [], []
    for spec in conf["tables"]:
        title, kind, arg = spec[:3]
        year = spec[3] if len(spec) > 3 else 2025
        ts = [t for t in page["tables"] if title in t["title"]]
        if len(ts) != 1:
            odd.append(f"table {title!r}: found {len(ts)}")
            continue
        t = ts[0]
        head = t["rows"][0]
        if kind == "catrows":  # J&K 2024: Category | Round | Ranks | Marks | College Name, one row per category
            for i, r in enumerate(t["rows"][1:], start=2):
                base, _, g = r[0].rpartition("-")
                air, score = num(r[2]), num(r[3])
                if len(r) != 5 or g.strip() not in ("Male", "Female") or base.strip() not in arg or r[1] not in ROUND_NAME \
                        or not (isinstance(air, int) and isinstance(score, int)):
                    odd.append(f"{title} row {i}: {r}")
                    continue
                q, cat = arg[base.strip()]
                rows.append({"year": year, "name": r[4], "quota": q, "cat": f"{cat}-{g.strip()}", "round": r[1], "close": air,
                             "score": score, "table": title, "row": i})
            continue
        serial = head[0].strip().upper() != "COLLEGE"  # Tripura's tables: no serial column, the college first
        first = 2 if serial else 1
        if kind in ("cats", "mf"):
            cols = head[first:]
            for c in cols:
                if c not in arg:
                    odd.append(f"{title}: column {c!r} not known")
            n_extra = 0
        else:
            cols = [ROUND.get(re.sub(r"[^a-z0-9]", "", h.lower())) for h in head if ROUND.get(re.sub(r"[^a-z0-9]", "", h.lower()))]
            n_extra = len(head) - 2 - len(cols)
        for i, r in enumerate(t["rows"][2:], start=3):
            if serial and (not r or not re.fullmatch(r"\d+", r[0].strip())):
                if r and not r[0].lower().startswith("last closing"):
                    odd.append(f"{title} row {i}: {r[:3]} (no serial)")
                continue
            if len(r) != first + n_extra + 2 * len(cols):
                odd.append(f"{title} row {i}: {len(r)} cells, expected {first + n_extra + 2 * len(cols)}: {r[:2]}")
                continue
            name, vals = r[first - 1], r[first + n_extra:]
            for k, c in enumerate(cols):
                if kind == "mf":
                    got = pairs_mf(vals[2 * k], vals[2 * k + 1])
                    if got is None:
                        odd.append(f"{title} row {i} {c}: {vals[2 * k]!r} / {vals[2 * k + 1]!r}")
                        continue
                    q, cat = arg[c]
                    for g, air, score in got:
                        rows.append({"year": year, "name": name, "quota": q, "cat": f"{cat}-{g}", "round": "ALL", "close": air,
                                     "score": score, "table": title, "row": i})
                    continue
                air, score = num(vals[2 * k]), num(vals[2 * k + 1])
                if air is None and score is None:
                    continue
                if not (isinstance(air, int) and isinstance(score, int)):
                    odd.append(f"{title} row {i} {c}: {vals[2 * k]!r} / {vals[2 * k + 1]!r}")
                    continue
                q, cat = arg[c] if kind == "cats" else arg
                rows.append({"year": year, "name": name, "quota": q, "cat": cat, "round": "ALL" if kind == "cats" else c,
                             "close": air, "score": score, "table": title, "row": i})
    return rows, odd


def fits_nta(air, score):
    m = marks_for(2025, air)
    if not m:
        return True
    return min(m["low"], m["high"]) - 2 <= score <= max(m["low"], m["high"]) + 2


def held_2024_ids(rows):
    """2024 has no NTA marks curve. A value is held out when it breaks NTA's own 2024 points (marks m with c candidates at
    or above it: above m needs a rank within c + 2%, below m a rank past c - 2%), or when its score is more than 1 mark
    above a smaller AIR's and below a larger one's neighbours (up_unof.held_2024)."""
    pts = nta.points(2024)
    bad = {id(r) for r in rows for m, c, _ in pts
           if (r["score"] > m and r["close"] > c * 1.02) or (r["score"] < m and r["close"] < c / 1.02)}
    order = [r for r in rows]
    return bad | {id(order[i]) for i in held_2024(order)}


def rows_2024(c24):
    """-> rows like read_tables', and problems (both reads must give the same values)."""
    a, odd_a, b, odd_b = ngg24.read(DATA / c24["pdf"], c24["sections"], "2023")
    problems = []
    if a != b:
        problems.append(f"2024 PDF: the two reads differ ({len(a)} / {len(b)})")
    for o in sorted(set(odd_a) | set(odd_b)):
        structural = any(w in o for w in ("values for", "blank between", "without a serial", "before the heading"))
        problems.append(("2024 PDF: " if structural else "left out: 2024 ") + o)
    out = []
    for n, (sec, name, col, air, score, page) in enumerate(a):
        title, kind, arg = c24["sections"][sec]
        if kind == "cats":
            if col not in arg:
                problems.append(f"2024 PDF: column {col!r} not known in {title}")
                continue
            (q, cat), rnd = arg[col], "ALL"
        else:
            (q, cat), rnd = arg, ("ALL" if kind == "single" else col)
        if rnd not in ROUND_NAME:
            problems.append(f"2024 PDF: round {rnd!r} not known in {title}")
            continue
        out.append({"year": 2024, "name": name, "quota": q, "cat": cat, "round": rnd, "close": air, "score": score,
                    "table": title, "row": n + 1, "pdf": True, "page": page})
    return out, problems


def main():
    state = sys.argv[1]
    dry = "dry" in sys.argv[2:]
    conf = CONF[state]
    d = db()
    now = dt.datetime.now(dt.timezone.utc)
    stamp = now.isoformat(timespec="seconds")
    build = f"{conf['st']}-{now:%Y%m%d-%H%M%S}"
    old = d.wc_college_builds.find_one({"authority": state, "ok": True, "year_cover": {"$exists": False}}, sort=[("at", -1)])
    colleges = {c["_id"]: c["name"] for c in d.wc_colleges.find({"authority": state, "courses": "MBBS"})}
    match = matcher(colleges)
    page = json.loads((DATA / "ngg" / f"{conf['n']}.json").read_text())
    problems, checks = Counter(), Counter()
    if not page["reads_agree"]:
        problems["page: the two reads differ"] += 1
    rows, odd = read_tables(page, conf)
    for o in odd:  # a row printed without its serial and short of cells (Karnataka GMP's "Last" rows): left out, listed
        if o.endswith("(no serial)"):
            checks["rows without serial (left out)"] += 1
            problems[f"left out: {o}"] += 1
        else:
            problems[f"page: {o}"] += 1
    for r in rows:
        r.setdefault("year", 2025)
    c24 = CONF24.get(state)
    if c24:
        r24, p24 = rows_2024(c24)
        rows += r24
        for p in p24:
            problems[p] += 1
            if p.startswith("left out"):
                checks["2024 values left out (not numbers)"] += 1
    bad24 = held_2024_ids([r for r in rows if r["year"] == 2024])
    mapping = {}
    for r in rows:
        if r["name"] not in mapping:
            mapping[r["name"]] = match(r["name"])
    (DATA / conf["st"]).mkdir(parents=True, exist_ok=True)
    (DATA / conf["st"]).joinpath("ngg_map.json").write_text(json.dumps({"2024 and 2025": mapping}, indent=1, ensure_ascii=False))
    use, seen = [], {}
    for r in rows:
        y = r["year"]
        checks[f"{y} values"] += 1
        cid = mapping[r["name"]][0]
        if not cid:
            problems[f"college not matched: {r['name'][:60]}"] += 1
            continue
        if (y == 2025 and not fits_nta(r["close"], r["score"])) or (y == 2024 and id(r) in bad24):
            checks[f"{y} held out (score does not fit)"] += 1
            problems[f"held out: {y} {r['name'][:40]} {r['quota']} {r['cat']} {r['round']} {r['close']}/{r['score']}"] += 1
            continue
        k = (y, r["round"], cid, r["quota"], r["cat"])
        if k in seen:
            if (seen[k]["close"], seen[k]["score"]) == (r["close"], r["score"]):
                checks["printed twice, same numbers (kept once)"] += 1
            else:
                problems[f"twice with other numbers: {k} {seen[k]['close']} / {r['close']}"] += 1
            continue
        seen[k] = r
        use.append(dict(r, college=cid))
    checks["unofficial values used"] = len(use)
    held = sum(v for k, v in checks.items() if "held out" in k)
    print(build, dict(checks), "after", old["_id"] if old else None)
    for name, (cid, off, how) in mapping.items():
        print(f"   {name[:58]:58} -> {cid or '-':38} {(off or '')[:50]:50} {how}")
    for k, v in list(problems.items())[:40]:
        print("  !", v, k)
    if dry:
        return
    ok = not [k for k in problems if not k.startswith(("held out", "left out"))] and held <= max(5, len(use) // 20)
    out = []
    for r in d.wc_college_cutoffs.find({"build": old["_id"]}):  # 2026, the state's own lists, unchanged
        r["_id"] = build + r["_id"][len(old["_id"]):]
        r["build"] = build
        r["source"] = r.get("source") or "official"
        out.append(r)
    checks["2026 official rows copied"] = len(out)
    via = f"neetugguidance.in (Career World, Kota): {state} Cutoff page"
    for r in use:
        y = r["year"]
        src = ({"doc": f"ngg_{conf['st']}_2024_pdf", "table": r["table"][:120], "serial": r["row"], "page": r["page"]} if r.get("pdf") else
               {"doc": f"ngg_cut_{conf['n']}", "table": r["table"][:120], "row": r["row"]})
        out.append({"_id": f"{build}:{y}:{r['round']}:{r['college']}:MBBS:{r['quota']}:{r['cat']}", "build": build,
                    "authority": state, "year": y, "round": r["round"], "round_name": ROUND_NAME[r["round"]],
                    "version": "unofficial copy (aggregator)", "stray": r["round"] in ("STRAY", "SSTRAY"),
                    "main": r["round"] in ("R1", "R2", "R3"),
                    "college": r["college"], "course": "MBBS", "quota": r["quota"], "cat": r["cat"], "open": None,
                    "close": r["close"], "score": r["score"], "held": None, "new": None, "rank_kind": "AIR", "source": "unofficial",
                    "via": via + (" (PDF of the page, 2024)" if r.get("pdf") else ""), "src": src})
    d.wc_college_cutoffs.insert_many(out, ordered=False)
    url = PAGE.format(conf["n"])
    if c24:
        keep_page(d, f"ngg_{conf['st']}_2024_pdf", c24["url"], (DATA / c24["pdf"]).read_bytes(), state, kind="unofficial_pdf",
                  mime="application/pdf", ext="pdf")
    for c, w in conf["words"].items():
        put(d.wc_college_categories, f"{state}:{c}", {"authority": state, "code": c, "plain": w, "unofficial": True,
                                                      "source": {"name": via, "url": url}}, stamp)
    years_used = sorted({r["year"] for r in use})
    for y in years_used:
        put(d.wc_college_notes, f"STATE:{state}:{y}", {
            "state": state, "year": y, "kind": "year-unofficial", "title": f"{state} {y}: unofficial copy",
            "text": f"The counselling authority's own {y} lists are not reachable and no official copy was archived. Witcircle shows "
                    f"{state}'s {y} MBBS closing ranks from an aggregator's copy (closing All India Rank and score per college and the "
                    "aggregator's category or round columns; no BDS, no opening ranks); values whose score does not fit NTA's own "
                    "numbers are left out. Marked unofficial everywhere it is shown.",
            "source": {"name": via + (" (PDF of the page, 2024)" if y == 2024 and c24 else ""),
                       "url": c24["url"] if y == 2024 and c24 else url}}, stamp)
    if conf.get("note24") and 2024 not in (old.get("years") or []):  # the aggregator's 2024 file holds no 2024 table
        n = d.wc_college_notes.find_one({"_id": f"STATE:{state}:2024"}) or {}
        put(d.wc_college_notes, f"STATE:{state}:2024", {"state": state, "year": 2024, "kind": "year-missing",
                                                        "title": n.get("title") or f"{state} 2024: official lists not reachable",
                                                        "text": (n.get("text") or "") + " " + conf["note24"],
                                                        "source": n.get("source")}, stamp)
    years = sorted(set(old.get("years") or []) | set(years_used))
    cover = {**{str(y): "data" for y in old.get("years") or [2026]}, **{str(y): "unofficial" for y in years_used}}
    d.wc_college_builds.insert_one({"_id": build, "authority": state, "at": stamp, "ok": ok and len(use) > 0, "years": years,
                                    "gaps": old.get("gaps") or [], "year_cover": cover,
                                    "sources": {**{str(y): old.get("sources") or "official" for y in old.get("years") or [2026]},
                                                **{str(y): "unofficial" for y in years_used}},
                                    "checks": dict(checks),
                                    "problems": dict(problems), "colleges": len({r["college"] for r in out}), "after": old["_id"],
                                    "official_checks": old.get("checks")})
    print(build, "ok" if ok else "NOT ok", len(out), "rows")


if __name__ == "__main__":
    main()
