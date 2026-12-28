"""Phase 130 / 130b: one engine for every state view - each state's rank type, the profile -> state category table, and the
second source kind `andaza` (the owner's research ranges, REQ-13051..13066). Official values always win: an andaza cell is kept
only where the official file has no value for that college + course + category over the doc's round span (the college joined
through the reviewed table andaza_match_p130b.json, never automatically). Ranks are never converted here: the only converted
numbers are the doc's own TN AIR conversion, carried as printed in the doc and labelled so (REQ-13057)."""
import gzip
import json
import re
from functools import lru_cache
from pathlib import Path

DIR = Path(__file__).resolve().parents[2] / "data" / "rank" / "neet_state"

# REQ-13002: one rank type per state, as its source prints it (TN groups: GQ = the TN merit list; 7.5 % / MQ = their own lists)
RANK_TYPE = {"MH": "AIR", "BR": "AIR", "KL": "KEAM", "WB": "AIR", "TN": "TN_MERIT", "MP": "AIR", "PB": "AIR", "DL": "AIR", "RJ": "AIR",
             "UP": "AIR", "GJ": "AIR", "KA": "AIR"}
GROUP_RANK_TYPE = {"GQ": "TN_MERIT", "G75": "STATE_MERIT", "MQ": "STATE_MERIT"}
RANK_ASK = {"KEAM": "Apna Kerala merit rank daalo", "TN_MERIT": "Apna Tamil Nadu merit rank daalo"}  # REQ-13004

# REQ-13007 / 13008: profile category (+ PwD) -> the state's own names (reviewed). Missing = no equivalent: all categories, no default pick.
PROFILE = {
    "MH": {"Open": ["OPEN"], "OBC": ["OBC"], "SC": ["SC"], "ST": ["ST"], "EWS": ["EWS"]},
    "BR": {"Open": ["UR · GENERAL"], "SC": ["SC · GENERAL"], "ST": ["ST · GENERAL"], "EWS": ["EWS · GENERAL"]},
    "KL": {"Open": ["SM"], "SC": ["SC"], "ST": ["ST"], "EWS": ["EW"]},
    "WB": {"Open": ["UR"], "SC": ["SC"], "ST": ["ST"], "EWS": ["EWS"], "Open-PwD": ["UR PwD"], "SC-PwD": ["SC PwD"]},
    "TN": {"Open": ["OC"], "SC": ["SC"], "ST": ["ST"]},
    "MP": {"Open": ["UR/X/OP"], "OBC": ["OBC/X/OP"], "SC": ["SC/X/OP"], "ST": ["ST/X/OP"], "EWS": ["EWS/X/OP"], "Open-PwD": ["UR/PH/OP"],
           "OBC-PwD": ["OBC/PH/OP"], "SC-PwD": ["SC/PH/OP"], "ST-PwD": ["ST/PH/OP"], "EWS-PwD": ["EWS/PH/OP"]},
    "PB": {"Open": ["Open"], "OBC": ["Backward Classes"], "SC": ["Scheduled Caste"], "EWS": ["EWS"], "Open-PwD": ["PWD"], "OBC-PwD": ["PWD"], "SC-PwD": ["PWD"], "EWS-PwD": ["PWD"]},
    "DL": {"Open": ["Open"], "OBC": ["OBC"], "SC": ["SC"], "ST": ["ST"], "EWS": ["EWS"], "Open-PwD": ["Open-PwD"], "OBC-PwD": ["OBC-PwD"], "SC-PwD": ["SC-PwD"]},
    "RJ": {"Open": ["GEN URB", "GEN URG"], "OBC": ["OBC OBB", "OBC OBG"], "SC": ["SC SCB", "SC SCG"], "ST": ["ST STB"], "EWS": ["EWS EWB"]},
    "UP": {"Open": ["UR"], "OBC": ["OBC"], "SC": ["SC"], "ST": ["ST"], "EWS": ["EWS"]},
    "GJ": {"Open": ["UR"], "OBC": ["SE"], "SC": ["SC"], "ST": ["ST"], "EWS": ["EWS"]},
    "KA": {"Open": ["UR"], "OBC": ["OBC"], "SC": ["SC"], "ST": ["ST"], "EWS": ["EWS"]},
}
# the doc's 5 columns -> the official file's own labels (used only to find an official value in the same cell)
DOC_TO_STATE = {
    "MH": {"UR": ["OPEN"], "OBC": ["OBC"], "EWS": ["EWS"], "SC": ["SC"], "ST": ["ST"]},
    "BR": {"UR": ["UR · GENERAL"], "BC": ["BC · GENERAL"], "EBC": ["EBC · GENERAL"], "EWS": ["EWS · GENERAL"], "SC": ["SC · GENERAL"], "ST": ["ST · GENERAL"]},
    "KL": {"UR": ["SM"], "EWS": ["EW"], "SC": ["SC"], "ST": ["ST"]},
    "WB": {"UR": ["UR"], "OBC-B": ["OBC-B (Non-Creamy Layer)"], "EWS": ["EWS"], "SC": ["SC"], "ST": ["ST"]},
    "TN": {"UR": ["OC"], "BC": ["BC"], "MBC": ["MBC&DNC"], "SC": ["SC"], "ST": ["ST"]},
    "MP": {"UR": ["UR/X/OP"], "OBC": ["OBC/X/OP"], "EWS": ["EWS/X/OP"], "SC": ["SC/X/OP"], "ST": ["ST/X/OP"]},
    "PB": {"UR": ["Open"], "Backward Area": ["Backward Area"], "EWS": ["EWS"], "SC": ["Scheduled Caste"]},
    "RJ": {"UR": ["GEN URB", "GEN URG"], "OBC": ["OBC OBB", "OBC OBG"], "EWS": ["EWS EWB"], "SC": ["SC SCB", "SC SCG"], "ST": ["ST STB"]},
}
CHIP = "Andaza · official nahi"
TAP = "Yeh official PDF se nahi hai. Owner ki research ({sites}) se range hai. Official file milte hi badal denge."
TN_AIR = "Andaza AIR (state rank se convert kiya gaya)"
NO_DATA = "Abhi data nahi mila"


@lru_cache(maxsize=1)
def _doc() -> dict:
    return json.loads(gzip.open(DIR / "andaza_p130b.json.gz", "rt", encoding="utf-8").read())


@lru_cache(maxsize=1)
def _match() -> dict:
    return json.loads((DIR / "andaza_match_p130b.json").read_text())


def _span(rnd: str, keys: list[str]) -> list[str]:
    """The doc's round text (R1, R3, R1-final, R1R2-R3, P1-P3, late, est ...) -> the official round keys it spans."""
    if not keys:
        return []
    alias = {"R4": "STRAY"} if "R4" not in keys and "STRAY" in keys else {}
    parts = [alias.get(p, p) for p in re.split(r"-", rnd)]
    first = re.match(r"^([A-Z]+\d)", parts[0])
    a = keys.index(first.group(1)) if first and first.group(1) in keys else 0
    last = re.findall(r"([A-Z]+\d)", parts[-1]) if len(parts) > 1 else ([first.group(1)] if first and first.group(1) in keys else [])
    b = keys.index(last[-1]) if last and last[-1] in keys else len(keys) - 1
    return keys[a:b + 1] if b >= a else keys[a:]


def _cell(c: dict, code: str | None, cats: list[str]) -> dict:
    sites = ", ".join(c["sites"]) or "research notes"
    out = {"kind": "andaza", "college": f"{c['college']}, {c['city']}" if c["city"] and c["city"] not in c["college"] else c["college"], "code": code,
           "course": c["course"], "quota": c["quota"], "round": c["round"], "category": c["category"], "cats": cats or [c["category"]],
           "low": c["low"], "high": c["high"], "rank_type": "TN_MERIT" if c["rank_type"] == "STATE" else c["rank_type"],
           "rank_label": "TN merit rank (andaza)" if c["rank_type"] == "STATE" else "NEET AIR (andaza)", "tier": c["tier"], "conf": c["conf"],
           "sites": c["sites"], "chip": CHIP, "tap": TAP.format(sites=sites), "rules": c["rules"]}
    if "air_low" in c:
        out.update(air_low=c["air_low"], air_high=c["air_high"], air_label=TN_AIR)
    if any(r.startswith("one value") for r in c["rules"]) or c["low"] == c["high"]:  # iteration 122: low == high is one printed value too  # root (iteration 136): one printed value, no rule -> "≈ value", never an invented low
        out.update(single=True, single_text=f"≈ {c['high']:,} · andaza (ek hi value mili)")
    return out


@lru_cache(maxsize=16)
def cells(state: str, official_json: str | None = None) -> tuple:
    """The andaza cells a state view may show. official_json = the official file name (None = no official data for this state)."""
    doc = [c for c in _doc()["cells"] if c["state"] == state]
    if not official_json:
        return tuple(_cell(c, None, []) for c in doc)
    d = json.loads(gzip.open(DIR / official_json, "rt", encoding="utf-8").read())
    keys = [r["key"] for r in d["rounds"]]
    m = _match().get(state, {})
    have = {}
    for r in d["rows"]:
        have.setdefault((r[0], r[1], r[3]), []).append((r[4], r[2]))
    out = []
    for c in doc:
        k = f"{c['college']}|{c['city']}"
        code = m.get(k)
        cats = DOC_TO_STATE.get(state, {}).get(c["category"], [])
        if k not in m or (code and not cats):  # not reviewed / no state equivalent for a college the official file has: never guessed
            continue
        span = _span(c["round"], keys)
        if code and any(rk in span and (state != "TN" or q.startswith("Government Quota")) for cat in cats for rk, q in have.get((code, c["course"], cat), [])):
            continue  # official wins: the official file has this cell
        out.append(_cell(c, code, cats))
    return tuple(out)


def counts() -> dict:
    return {"cells": len(_doc()["cells"]), "fidelity": _doc()["fidelity"]}


# REQ-13011 / REQ-13061: marks -> AIR. Official printed points first; the doc's section 3 ranges only for marks with no official point.
DOC_MARKS = [(680, 1, 20), (670, 20, 40), (660, 40, 65), (650, 65, 90), (640, 120, 150), (630, 230, 260), (620, 450, 480), (610, 770, 790), (600, 1330, 1400),
             (595, 1700, 1760), (590, 2150, 2250), (585, 2800, 2900), (580, 3450, 3600), (575, 4350, 4500), (570, 5300, 5450), (565, 6600, 6950), (560, 8300, 8500),
             (555, 10100, 10400), (550, 11990, 12300), (545, 14500, 14900), (540, 17100, 17700), (535, 20300, 20500), (530, 24000, 24300), (525, 27400, 28000),
             (520, 32000, 32700), (515, 36200, 36700), (510, 41500, 41800), (505, 46100, 47500), (500, 51500, 52200), (495, 57800, 58800), (490, 63800, 64800),
             (485, 70000, 71000), (480, 76900, 77600), (475, 83800, 84800), (470, 90800, 92000), (465, 98100, 98600), (460, 105000, 106000), (455, 113500, 114500),
             (450, 121000, 122000), (400, 209000, 210500), (390, 229000, 231000), (380, 250000, 251500), (370, 272000, 274000), (360, 294000, 296000),
             (350, 315000, 318000), (340, 340000, 343000), (330, 363000, 366000), (320, 388000, 390000), (310, 415000, 418000), (300, 441000, 446000),
             (280, 500000, 504000), (260, 568000, 575000), (250, 600000, 606000), (240, 642000, 652000), (220, 710000, 722000), (200, 800000, 806000),
             (180, 890000, 900000), (160, 1003000, 1007000), (140, 1110000, 1130000)]


@lru_cache(maxsize=1)
def marks_table() -> dict:
    off = json.loads(gzip.open(DIR / "marks_air_p130.json.gz", "rt", encoding="utf-8").read())
    have = {p["marks"] for p in off["points"]}
    rows = [{"marks": p["marks"], "low": p["air_best"], "high": p["air_worst"], "kind": "official"} for p in off["points"]]
    rows += [{"marks": m, "low": lo, "high": hi, "kind": "andaza", "chip": CHIP,
              "tap": TAP.format(sites="NTA press release via admission.aglasem.com, cee.kerala.gov.in, justgetadmission.com")} for m, lo, hi in DOC_MARKS if m not in have]
    return {"label": "NEET 2025 marks → AIR (2025 paper only)", "rule": off["rule"], "source": off["source"], "coverage_note": off["coverage_note"],
            "andaza_note": "Andaza rows: owner ki research (section 3) se, sirf un marks ke liye jinka official point nahi hai.",
            "top_note": f"Official point {max(have)} marks tak hai; upar andaza",
            "rows": sorted(rows, key=lambda r: -r["marks"])}
