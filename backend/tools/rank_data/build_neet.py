"""NEET for the Rank tools, built like JEE Advanced's and WBJEE's files: rank_data/neet_2026.json.gz.

From the checked builds in the database (wc_college_cutoffs, every number read from the counselling body's own lists):
- MCC: MBBS and BDS seats a student from any state may take (All India 15%, open seats of AIIMS / JIPMER / central
  universities, deemed and self-financed seats);
- each state's own MBBS / BDS seats, by its rules in neet_states.py (which codes count, which seats need the home state,
  which rank the lists are on);
2026 R1, R2, R3 and Stray closing (and opening) rank per college, course, quota and category, and 2025's last main round as
the trend. Numbers the owner holds and unofficial copies are left out. Ranks stay exactly as printed.
A state college that is also an MCC college (same state, same course, clearly the same name) is one college with both paths.

Run from /app/backend:  python3 tools/rank_data/build_neet.py
"""
import collections
import difflib
import gzip
import json
import os
import re
import sys
from pathlib import Path

from dotenv import load_dotenv
from pymongo import MongoClient

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent.parent
sys.path.insert(0, str(HERE))
load_dotenv(BACKEND / ".env")
from neet_states import RULES, step  # noqa: E402

OUT = BACKEND / "rank_data" / "neet_2026.json.gz"
YEAR, TREND = 2026, (2025, "R3")
ROUNDS = ["R1", "R2", "R3", "STRAY"]
LABELS = ["R1", "R2", "R3", "Stray"]
QUOTAS = ("AI", "OS", "PS", "SF", "SA")  # MCC seats open to all (MCC's own rules); NRI, ESIC, DU / IP, minority ... left out
COURSES = ("MBBS", "BDS")
CAT = {"OPEN": "OPEN", "EWS": "EWS", "OBC": "OBC-NCL", "SC": "SC", "ST": "ST"}
# wc_college.STATES (kept here so the builder needs only the database)
STATES = ["Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chhattisgarh", "Goa", "Gujarat", "Haryana", "Himachal Pradesh",
          "Jharkhand", "Karnataka", "Kerala", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya", "Mizoram", "Nagaland", "Odisha",
          "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura", "Uttar Pradesh", "Uttarakhand", "West Bengal",
          "Andaman and Nicobar Islands", "Chandigarh", "Dadra and Nagar Haveli and Daman and Diu", "Delhi", "Jammu and Kashmir",
          "Ladakh", "Lakshadweep", "Puducherry"]
STOP = {"MEDICAL", "COLLEGE", "HOSPITAL", "AND", "OF", "THE", "INSTITUTE", "SCIENCES", "SCIENCE", "RESEARCH", "CENTRE", "CENTER",
        "GOVERNMENT", "GOVT", "HEALTH", "UNIVERSITY", "MC", "GMC", "GMCH", "MCH", "IMS", "ASSOCIATED", "HOSPITALS", "SOCIETY", "&"}
COMMON = {"AND", "OF", "THE", "FOR", "NEW", "OLD", "SRI", "SHRI", "DR", "ST", "MAA", "RAM", "DEV", "LAL", "ALL", "DAS", "PUR", "SIR", "MATA", "BAI"}


def kind_of(c, quotas=()):
    n = c["name"].upper()
    if "AIIMS" in n or "ALL INDIA INSTITUTE OF MEDICAL" in n:
        return "AIIMS"
    if "JIPMER" in n:
        return "JIPMER"
    if "ESIC" in n or "EMPLOYEES STATE INSURANCE" in n or "EMPLOYEES' STATE INSURANCE" in n:
        return "ESIC"
    if c.get("type") == "Deemed university":
        return "Deemed"
    if c.get("type") is None and quotas and "AI" not in quotas:  # no type and only self-financed / open seats: a private college
        return "Private"
    return "Govt"


def state_kind(c, private_seen):
    """A state college: its recorded type, else its name, else whether the state lists management / NRI seats for it."""
    t, n = (c.get("type") or "").lower(), c["name"].upper()
    if "esic" in t or "ESIC" in n or "EMPLOYEES STATE INSURANCE" in n:
        return "ESIC"
    if "AIIMS" in n:
        return "AIIMS"
    if t.startswith("gov") or t == "municipal":
        return "Govt"
    if "private" in t or "self" in t:
        return "Private"
    if re.search(r"\bGOVT\.?\b|GOVERNMENT|\bGMC\b|\bGMCH\b|AUTONOMOUS STATE|MUNICIPAL|STATE INSTITUTE|\bRIMS\b|\bIGIMS\b|\bPGIMS\b", n):
        return "Govt"
    return "Private" if c["_id"] in private_seen else "Govt"


def title(name):
    """UPPER CASE names from state lists read as names; short all-capital words (GSVM, KGMU, BRD) stay capital."""
    if name.upper() != name:
        return re.sub(r"\s+", " ", name).strip()
    out = []
    for w in re.sub(r"\s+", " ", name).strip().split(" "):
        core = re.sub(r"[^A-Z]", "", w)
        keep = core and core not in COMMON and (len(core) <= 3 or not re.search(r"[AEIOU]", core) or core in ("KGMU", "AIIMS", "IGIMS", "PGIMS", "GSVM"))
        out.append(w if keep else w.capitalize() if "-" not in w else "-".join(p.capitalize() for p in w.split("-")))
    return " ".join(out)


def cap(s):
    """jashpur-kunkuri -> Jashpur-Kunkuri; words already capitalised stay as they are."""
    return re.sub(r"(^|[\s-])([a-z])", lambda m: m.group(1) + m.group(2).upper(), s)


def city_of(name, state):
    """The last part of the name that is a place: not the state's name or short form ("Raipur C.G." -> Raipur), a pin code,
    "District" / "Taluk", a seat note ("Muslim Minority") or a part like "Medical College & Hospital"; with no such part, the
    name's very last word when that is a place ("... Medical College Kannur"), else the state."""
    n = re.sub(r"\(.*?\)", " ", name)
    n = re.sub(r"[-\s]*\b\d{6}\b", " ", n)

    def clean(c):
        c = re.sub(r"[^\w .-]", "", c).strip(" .-")
        c = re.sub(r"\s*\b(DIST(RICT)?|TALUK|TQ)\b\.?", "", c, flags=re.I).strip(" .-")
        words = c.split()
        while words and words[-1].replace(".", "").upper() in STATE_SHORT:
            words.pop()
        return " ".join(words).strip(" .-")

    def place(c):
        up = c.upper()
        return (c and up != state.upper() and re.search(r"[A-Za-z]{3,}", c) and c.replace(".", "").replace(" ", "").upper() not in STATE_SHORT
                and not re.search(r"MINORITY|\bINDIA\b|\d", up) and not set(re.findall(r"[A-Z]+", up)) & CITY_NOT)
    parts = [clean(p) for p in n.split(",")]
    for c in reversed(parts[1:] if len(parts) > 1 else []):
        if place(c):
            return cap(title(c))
    last = re.findall(r"[A-Za-z]{3,}", clean(n))
    if last and place(last[-1]):
        return cap(title(last[-1]))
    return state


CITY_NOT = {"COLLEGE", "HOSPITAL", "HOSPITALS", "RESEARCH", "INSTITUTE", "INSTT", "SCIENCES", "SCIENCE", "CENTRE", "CENTER", "DENTAL", "MEDICAL",
            "AND", "OF", "THE", "TRUST", "FOUNDATION", "PVT", "LTD", "NEAR", "UNIVERSITY", "GOVT", "GOVERNMENT", "SOCIETY", "MEMORIAL", "DEEMED",
            "SOCIETYS", "HEALTH", "EDUCATION", "CAMPUS", "MEDICINE", "SURGERY", "FACULTY", "SCHOOL", "STUDIES", "TECHNOLOGY", "AUTONOMOUS", "STATE",
            "ROAD", "VIDYAPEETH", "VIDYAPITH", "MULTISPECIALITY", "COL", "RURAL", "ACADEMY", "MISSION", "DENTISTRY"}


STATE_SHORT = {"UP", "CG", "MP", "HP", "TN", "AP", "WB", "UK", "JK", "MH", "KA", "RJ", "GJ", "OD", "TS", "TG", "BR", "JH", "PB", "HR"}


# Short forms the lists use for the same college ("KG MED UNIV" = King George's Medical University; "DEN SCI" = Dental Sciences)
ALIAS = [(r"\bK\.?\s?G\.?\s?MED(ICAL)?\.?\s?UNIV(ERSITY)?\b|\bKING GEORGE'?S? MEDICAL UNIVERSITY\b", " KGMU "), (r"\bDEN\.?\s+SCI\b", " DENTAL "),
         (r"\bDR\.\s*", " DR "), (r"\bRML\b", " RAM MANOHAR LOHIA "), (r"\bSAROJINI NAIDU\b", " SN "), (r"\bR\.?\s?G\.?\s?KAR\b", " RG KAR "),
         (r"\bEMPLOYEES'?\s+STATE\s+INSURANCE(\s+CORPORATION)?\b", " ESIC "), (r"\bMAHARANI\s+LAXMI\s*BAI\b|\bM\.?\s?L\.?\s?B\.?\b", " MLB "),
         (r"\bSIDDHARTH\s+NAGAR\b", " SIDDHARTHNAGAR "), (r"\bK\.?\s?G\.?\s+DENTAL\b", " KGMU DENTAL "), (r"\bLAKHI\s+RAM\b", " LAKHIRAM "),
         (r"\bDENT\b\.?", " DENTAL "), (r"\bCOLL\b\.?", " COLLEGE "), (r"\bHOSP\b\.?", " HOSPITAL "),
         # MCC names without their town: Mahatma Vidur ASMC is Bijnor's; Kalyan Singh GMC is Bulandshahr's ASMC renamed
         (r"\bMAHATMA VIDUR AUTONOMOUS STATE MEDICAL COLLEGE\b", " MAHATMA VIDUR AUTONOMOUS STATE MEDICAL COLLEGE BIJNOR "),
         (r"\bKALYAN SINGH GOVERNMENT MEDICAL COLLEGE\b", " KALYAN SINGH AUTONOMOUS STATE MEDICAL COLLEGE BULANDSHAHR ")]
BRACKET = r"\(\s*[A-Z][A-Z.\-]{1,10}\s*\)"  # "(RIMS)", "(TRIHMS)": the name's own short form; but "(SARAN)" is a place, so names are read both ways


def toks(name, state):
    """A name's telling words, read with and without a one-word bracket: initials kept together ("S N" -> SN, "F.H." -> FH),
    working words, directions ("North Lakhimpur") and the state left out."""
    return words_of(name, state), words_of(re.sub(BRACKET, " ", name.upper()), state)


def words_of(name, state):
    n = name.upper()
    for pat, to in ALIAS:
        n = re.sub(pat, to, n)
    words, run = [], ""
    for w in re.findall(r"[A-Z0-9]+", n):
        if len(w) == 1 and w.isalpha():
            run += w
            continue
        if run:
            words.append(run)
            run = ""
        words.append(w)
    if run:
        words.append(run)
    return {w for w in words if len(w) > 1} - STOP - {"SCI", "MED", "UNIV", "DR", "NORTH", "SOUTH", "EAST", "WEST"} - STATE_SHORT - set(state.upper().split())


def skel(w):
    """A word's consonants, doubled letters once: spellings of one place agree (VIJAYWADA / VIJAYAWADA -> VJYWD), different
    places do not (RANIGANJ -> RNGNJ, RAIGANJ -> RGNJ)."""
    return re.sub(r"(.)\1+", r"\1", re.sub(r"[AEIOUH]", "", w))


def alike(w, v):
    if len(w) < 5 or len(v) < 5:
        return False
    r = difflib.SequenceMatcher(None, w, v).ratio()
    a, b = sorted((skel(w), skel(v)), key=len)
    if a == b:
        return r >= 0.75  # only vowels differ: KHERI / KHIRI
    return r >= 0.85 and (b.startswith(a) or (len(a) == len(b) and a[:-1] == b[:-1]))  # Anantapur / Ananthapuram, Viswanatham / -n


# Different colleges whose names one would read as one (same words, one name inside the other)
NOT_SAME = [("DHANALAKSHMI SRINIVASAN MEDICAL COLLEGE", "DHANALAKSHMI SRINIVASAN INSTITUTE")]


def shared(t, mt):
    """Words two names share; a long word spelt a little differently counts (Vijaywada / Vijayawada, Agarwal / Agrawal)."""
    exact = t & mt
    rest = sorted(mt - exact)
    n = len(exact)
    for w in sorted(t - exact):
        hit = next((v for v in rest if alike(w, v)), None)
        if hit:
            rest.remove(hit)
            n += 1
    return n


def same(a, b):
    """How surely two names are one college, the better of reading them with or without their brackets."""
    return max(same1(x, y) for x in a for y in b)


def same1(t, mt):
    """Overlap of two names' words, or one name's words all inside the other's (3+ words)."""
    inter = shared(t, mt)
    if min(len(t), len(mt)) >= 3 and inter == min(len(t), len(mt)):
        return 0.9
    return inter / max(1, len(t) + len(mt) - inter)


def ints(r):
    try:
        o = int(r["open"]) if r.get("open") is not None else None
        return o, int(r["close"])
    except (TypeError, ValueError):
        return None


def main():
    d = MongoClient(os.environ["MONGO_URL"])[os.environ["DB_NAME"]]
    held = {h["_id"] for h in d.wc_college_holds.find({"held": True}, {"_id": 1})}
    key = lambda r: f"{r['year']}:{r['round']}:{r['college']}:{r['course']}:{r['quota']}:{r['cat']}"  # noqa: E731 (wc_college.key_of)

    # ---- MCC ----
    b = d.wc_college_builds.find_one({"authority": "MCC", "ok": True}, sort=[("at", -1)])
    want = {"build": b["_id"], "course": {"$in": list(COURSES)}, "quota": {"$in": list(QUOTAS)}}
    seats, trend = {}, {}  # (college, course, quota, cat, pwd, female, label) -> {"cells", "home", "list"}
    for r in d.wc_college_cutoffs.find({**want, "year": {"$in": [YEAR, TREND[0]]}}):
        if key(r) in held or r.get("close") is None:
            continue
        base, pwd = r["cat"].replace("-PWD", ""), r["cat"].endswith("-PWD")
        if base not in CAT:
            continue
        k = (r["college"], r["course"], r["quota"], CAT[base], int(pwd), 0, "")
        if r["year"] == TREND[0]:
            if r["round"] == TREND[1]:
                trend[k] = (2, int(r["close"]))
        elif r["round"] in ROUNDS:
            seats.setdefault(k, {"cells": [[None, None] for _ in ROUNDS], "home": "", "list": "AIR"})["cells"][ROUNDS.index(r["round"])] = [int(r["open"]), int(r["close"])]
    mcc_cols = {c["_id"]: c for c in d.wc_colleges.find({"authority": "MCC", "build": b["_id"]})}
    quotas = {q["code"]: q["plain"] for q in d.wc_college_quotas.find({"authority": "MCC", "code": {"$in": list(QUOTAS)}})}
    sources = [{"label": f"MCC UG {YEAR} {LABELS[ROUNDS.index(x['_id'].rsplit('_', 1)[1])]} result", "url": x["url"]}
               for x in d.wc_college_docs.find({"_id": {"$in": [f"mcc_{YEAR}_{r}" for r in ROUNDS]}}, {"url": 1}).sort("_id", 1) if x.get("url")]
    builds = {"MCC": b["_id"]}

    # ---- states ----
    state_cols, private_seen, skipped = {}, set(), collections.Counter()
    for st, rule in RULES.items():
        sb = d.wc_college_builds.find_one({"authority": st, "ok": True}, sort=[("at", -1)])
        if not sb:
            continue
        builds[st] = sb["_id"]
        kind = rule.get("kind", "AIR")
        lst = rule.get("list", "AIR")
        for r in d.wc_college_cutoffs.find({"build": sb["_id"], "year": {"$in": [YEAR, TREND[0]]}, "course": {"$in": list(COURSES)}}):
            if re.search(r"MGMT|MGT|MANAGEMENT|^MQ|NRI|^N$|^Q$", str(r.get("quota") or ""), re.I) or re.search(r"NRI|MANAGEMENT|^MQ$", str(r.get("cat") or ""), re.I):
                private_seen.add(r["college"])
            if key(r) in held or r.get("close") is None or r.get("rank_kind") != kind or r.get("source") == "unofficial":
                continue
            q = rule["quotas"].get(r["quota"])
            m = rule["cat"](r["cat"]) if q else None
            stp = step(r["round"]) if m else None
            nums = ints(r) if stp is not None else None
            if not nums:
                skipped[st] += 1
                continue
            cat, pwd, fem, lab = m
            if r["quota"] in rule.get("pwd_quotas", ()):
                pwd = 1
            qlabel, open_all = rule.get("open_cat", {}).get(r["cat"], None), True
            if qlabel is None:
                qlabel, open_all = q
            qkey = f"{st}:{qlabel}"
            quotas[qkey] = qlabel
            k = (r["college"], r["course"], qkey, cat, pwd, fem, lab)
            if r["year"] == TREND[0]:
                if stp <= 2 and (k not in trend or (stp, nums[1]) > trend[k]):
                    trend[k] = (stp, nums[1])
                continue
            cell = seats.setdefault(k, {"cells": [[None, None] for _ in ROUNDS], "home": "" if open_all else st, "list": lst})["cells"][stp]
            cell[1] = nums[1] if cell[1] is None else max(cell[1], nums[1])
            if nums[0] is not None:
                cell[0] = nums[0] if cell[0] is None else min(cell[0], nums[0])
        for c in d.wc_colleges.find({"authority": st}):
            if c.get("name"):  # a college still to be named from its round's matrix (owner review) stays out
                state_cols[c["_id"]] = c
        doc = d.wc_college_docs.find_one({"authority": st, "year": YEAR, "url": {"$exists": True}}, {"url": 1}, sort=[("_id", 1)])
        if doc:
            sources.append({"label": f"{st} {YEAR} state counselling lists", "url": doc["url"]})

    # ---- colleges: MCC first, then state colleges (merged into an MCC college when clearly the same) ----
    # A college another state's list names (Arunachal's and Tripura's lists carry seats in other states' colleges, recorded
    # with the college's own state) comes after that state's own lists, so it can join the college from either.
    insts, inst_of = [], {}
    mcc_by = collections.defaultdict(list)  # (state, course) -> [(inst, tokens)]
    own_by = collections.defaultdict(list)  # (state, course) -> [(inst, tokens)]: state-only colleges from the state's own lists
    tok_of = {}  # inst -> its name's telling words
    mcc_courses, mcc_quotas = collections.defaultdict(set), collections.defaultdict(set)
    for k in seats:
        if k[0] in mcc_cols:
            mcc_courses[k[0]].add(k[1])
            mcc_quotas[k[0]].add(k[2])
    for code in sorted(mcc_courses):
        c = mcc_cols[code]
        inst_of[code] = len(insts)
        insts.append({"name": c["name"], "short": c["name"], "city": city_of(c["name"], c.get("state") or ""), "state": c.get("state") or "",
                      "kind": kind_of(c, mcc_quotas[code]), "code": code})
        for course in mcc_courses[code]:
            tok_of[inst_of[code]] = toks(c["name"], c.get("state") or "")
            mcc_by[(c.get("state") or "", course)].append((inst_of[code], tok_of[inst_of[code]]))
    merged, two = [], []
    by_name = {}  # (state, course, name): a state college listed under more than one code (Tamil Nadu's quota sheets) is one college
    home_of = lambda code: state_cols[code].get("state") or state_cols[code]["authority"]  # noqa: E731
    for code in sorted({k[0] for k in seats if k[0] in state_cols}, key=lambda code: (home_of(code) != state_cols[code]["authority"], code)):
        c = state_cols[code]
        if re.search(r"MINORITY", c["name"], re.I):
            continue  # a minority code (UP lists a college's minority seats under their own code): minority seats are left out (neet_states.py)
        two_names = list(re.finditer(r"(MEDICAL|DENTAL) COLLEGE", re.sub(r"\(.*?\)", lambda m: " " * len(m.group()), c["name"].upper())))
        if len(two_names) >= 2:
            tail = c["name"][two_names[1].start():]
            if "," in tail and len(tail) >= 20 and tail in c["name"][:two_names[1].start()]:
                c["name"] = c["name"][:c["name"].find(tail) + len(tail)]  # one name printed twice ("..., Dumkado Kanhu Medical College ..., Dumka")
            else:
                two.append(c["name"])
                continue  # two colleges' names run together in the list ("... TRICHY GOVERNMENT ERODE MEDICAL COLLEGE"): whose seats is unclear
        c["name"] = re.sub(r"[\s,&]+(AND)?$", "", re.sub(r"^\d+\s+", "", c["name"].strip()), flags=re.I)  # names cut off in the list ("... College &")
        st = home_of(code)
        course = next(k[1] for k in seats if k[0] == code)
        t = toks(c["name"], st)
        foreign = st != c["authority"]
        scored = sorted(((same(t, mt), i) for i, mt in mcc_by.get((st, course), []) + (own_by.get((st, course), []) if foreign else [])
                         if not any(x in c["name"].upper() and y in insts[i]["name"].upper() or y in c["name"].upper() and x in insts[i]["name"].upper()
                                    for x, y in NOT_SAME)), reverse=True)
        if t[0] and scored and scored[0][0] >= 0.75 and (len(scored) == 1 or scored[1][0] <= scored[0][0] - 0.25):
            inst_of[code] = scored[0][1]
            t_, j = (c.get("type") or "").lower(), scored[0][1]
            if insts[j]["city"] == insts[j]["state"]:
                insts[j]["city"] = city_of(c["name"], st)  # the MCC name has no place ("Kalyan Singh Government Medical College"): the state's may
            if insts[j]["kind"] == "Govt" and mcc_cols.get(insts[j]["code"], {}).get("type") is None and ("private" in t_ or "self" in t_):
                insts[j]["kind"] = "Private"  # MCC gives no type; the state's record says private / self-financing (Karnataka marks govt colleges "private", so never over an MCC type)
            merged.append((c["name"], insts[scored[0][1]]["name"], round(scored[0][0], 2), round(len(t[1] & tok_of[scored[0][1]][1]) / max(1, len(t[1] | tok_of[scored[0][1]][1])), 2)))
            continue
        name = title(c["name"])
        nk = (st, course, name.upper())
        if nk in by_name:
            inst_of[code] = by_name[nk]
            if code in private_seen and insts[by_name[nk]]["kind"] == "Govt" and not (c.get("type") or "").lower().startswith("gov"):
                insts[by_name[nk]]["kind"] = "Private"  # the same college's other code has management / NRI seats
            continue
        inst_of[code] = by_name[nk] = len(insts)
        if not foreign:
            own_by[(st, course)].append((len(insts), t))
        tok_of[len(insts)] = t
        insts.append({"name": name, "short": name, "city": city_of(c["name"], st), "state": st, "kind": state_kind(c, private_seen), "code": code})

    progs, prog_of, rows = [], {}, []
    for k in sorted(seats, key=lambda k: min(c[1] for c in seats[k]["cells"] if c[1])):
        if k[0] not in inst_of:
            continue
        pk = (inst_of[k[0]], k[1])
        if pk not in prog_of:
            prog_of[pk] = len(progs)
            progs.append({"inst": pk[0], "name": k[1], "degree": "", "group": k[1]})
        s = seats[k]
        rows.append([prog_of[pk], k[2], k[3], k[4], s["cells"], trend[k][1] if k in trend else None, k[5], s["home"], s["list"], k[6]])

    per_state = collections.Counter(r[7] for r in rows if r[7])
    open_by = collections.Counter(k[2].split(":", 1)[0] for k, s in seats.items() if ":" in k[2] and not s["home"])
    states = [{"name": s, "list": RULES[s].get("list", "AIR") if s in RULES and builds.get(s) else "AIR",
               "ask": RULES[s].get("ask") if s in RULES and builds.get(s) else None, "seats": per_state[s] + open_by[s]} for s in STATES]
    out = {"exam": "neet", "name": "NEET UG", "year": YEAR, "max_marks": 720, "rounds": LABELS, "trend_label": f"{TREND[0]} {TREND[1]}",
           "institutes": insts, "programs": progs, "seats": rows, "quotas": quotas, "states": states, "builds": builds,
           "sources": sources or [{"label": "MCC UG Medical Counselling 2026: allotment results", "url": "https://mcc.nic.in/ug-medical-counselling/"}]}
    with gzip.open(OUT, "wt", encoding="utf-8") as f:
        json.dump(out, f, separators=(",", ":"))
    print(OUT.name, len(insts), "colleges", len(progs), "college-courses", len(rows), "seats", sum(1 for r in rows if r[5]), "with 2025 trend,",
          OUT.stat().st_size // 1024, "KB")
    print("state seats:", dict(per_state), "| open-to-all:", dict(open_by))
    print("rows not used (code / round / rank not counted):", dict(skipped))
    print("merged with MCC:", len(merged), "| names of two colleges run together, left out:", two)
    for m in merged:
        if m[3] < 0.75:  # joined by a spelling / short form / one name inside the other: worth a look
            print("   ", m)


if __name__ == "__main__":
    main()
