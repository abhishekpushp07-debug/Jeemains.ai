"""Phase 28 (REQ-720-722): JEE Main seats for COLLEGE WORLD, the college sheet (every round, every seat path) and CUT OFF.
Every rule is the tested reference rule, unchanged; it reads only our own copies of the 2026 data in data/rank/
(jee_main_2026.json.gz with every seat and round, jee_main_2025_close.json.gz for last year's final round).
All figures are previous-year data used as estimates, never official (NOTE). The maths comes from jee_main (Phase 22)."""
import gzip
import json
import math
from functools import lru_cache
from typing import Literal, Optional

from fastapi import HTTPException
from pydantic import Field

from features.rank import jee_main as jm
from features.rank.jee_main import (CURVES, DATA, DIR, FORM_FIELDS, GROUPS, N, NOTE, PWD_SHARE, STATES, Form, cat_rank,  # noqa: F401
                                    crl_from_cat, fmt, marks_at, pct_from_marks, pct_from_rank, rank_from_pct, result_block)

_T25 = json.load(gzip.open(DIR / "jee_main_2025_close.json.gz", "rt", encoding="utf-8"))  # JoSAA 2025 final round
Y25_LABEL = f"2025 R{_T25['round']}"
Y25 = {tuple(r[:5]): r[5] for r in _T25["seats"]}
INST, PROGS = DATA["institutes"], DATA["programs"]

JOSAA_ROUNDS = ["R1", "R2", "R3", "R4", "R5", "CSAB 1", "CSAB 2"]
JAC_ROUNDS = ["R1", "R2", "R3", "R4", "Upgrade", "Spot"]
QUOTA_LABEL = {"AI": "All India", "HS": "Home state", "OS": "Other state", "GO": "Goa quota", "JK": "J&K quota",
               "LA": "Ladakh quota", "DL": "Delhi region", "OD": "Outside Delhi"}
OFFICIAL = {"josaa": "https://josaa.admissions.nic.in/Applicant/SeatAllotmentResult/CurrentORCR.aspx",
            "csab": "https://admissions.nic.in/csabspl/Applicant/seatallotmentresult/currentorcr.aspx",
            "jac": "https://jacdelhi.admissions.nic.in/or-cr/"}
MISSING = ["JAC Delhi ki Upgradation aur Spot round ki closing rank JAC ne publish nahi ki, isliye wo khaane khaali hain.",
           "IIIT-Delhi Round 1 ki PDF ka format alag hai; uski Round 1 rank abhi shaamil nahi."]


# ---------- seats ----------
class Seat:
    __slots__ = ("prog", "inst", "kind", "state", "quota", "cat", "pwd", "female", "jac", "opens", "closes", "jclose", "jround", "cclose", "cround", "y25")

    def __init__(self, row):
        self.prog, self.quota, self.cat, self.pwd, self.female, self.opens, self.closes = row
        p = PROGS[self.prog]
        self.inst = p["inst"]
        inst = INST[self.inst]
        self.kind, self.state, self.jac = inst["type"], inst["state"], inst["body"] == "jac"
        main = self.closes[:4] if self.jac else self.closes[:5]
        best = max(((c, i) for i, c in enumerate(main) if c), default=(None, None))
        self.jclose, self.jround = best
        csab = [] if self.jac else [(c, i) for i, c in enumerate(self.closes[5:7], 5) if c]
        self.cclose, self.cround = max(csab) if csab else (None, None)
        self.y25 = Y25.get((self.prog, self.quota, self.cat, self.pwd, self.female))


SEATS = [Seat(r) for r in DATA["seats"]]
BY_INST = {}
for _s in SEATS:
    BY_INST.setdefault(_s.inst, []).append(_s)


def round_label(seat, i):
    return (JAC_ROUNDS if seat.jac else JOSAA_ROUNDS)[i]


class PredictIn(Form):
    segment: Literal["all", "NIT", "IIIT", "GFTI", "DELHI"] = "all"
    page: int = Field(default=1, ge=1, le=2)
    page_size: Literal[20, 25] = 25


class CollegeIn(Form):
    inst: int = Field(ge=0)
    prog: Optional[int] = None
    quota: Optional[str] = None
    gender: Optional[Literal["N", "F"]] = None
    seat: Optional[Literal["open", "cat"]] = None
    all: bool = False



class Student(jm.Student):
    """Phase 22's student (score -> rank range) plus the seat rule: which seat paths this profile may take."""

    def eligible(self, s: Seat):
        f = self.f
        if s.cat != "OPEN" and s.cat != self.cat:
            return False
        if s.pwd and not f.pwd or s.female and not f.female:
            return False
        q = s.quota
        if q in ("DL", "OD"):
            return (q == "DL") == (f.state == "Delhi")
        if q == "AI":
            return True
        if q == "HS":
            return f.state == s.state
        if q == "OS":
            return f.state != s.state
        return f.state == {"GO": "Goa", "JK": "Jammu & Kashmir", "LA": "Ladakh"}[q]


STATUS_ORDER = {"safe": 3, "likely": 2, "borderline": 1}


def judge(close, lo, mid, hi):
    if not close or close < lo:
        return None
    if close >= hi and close >= 1.15 * mid:
        return "safe"
    return "likely" if close >= hi else "borderline"


def path_label(s: Seat):
    seat = s.cat if s.cat != "OPEN" else "Open"
    if s.pwd:
        seat += " (PwD)"
    parts = [QUOTA_LABEL[s.quota], seat]
    if s.female:
        parts.append("Female-only")
    return " · ".join(parts)


def best_paths(st: Student, seats=None, every_miss=False):
    """Per program: the easiest seat this student can get, or the nearest miss.
    `seats`: look only at these (Cut off: one college); `every_miss`: keep each program's nearest miss however far it is."""
    best, near = {}, {}
    groups = set(st.f.branches)
    for s in SEATS if seats is None else seats:
        if groups and PROGS[s.prog]["group"] not in groups:
            continue
        if not st.eligible(s):
            continue
        options = []
        if s.jclose:
            lo, mid, hi, label = st.ranks_for(s.cat, s.pwd, s.jac)
            options.append((judge(s.jclose, lo, mid, hi), s.jclose, s.jround, lo, mid, label))
        if s.cclose:
            lo, mid, hi, _ = st.ranks_for(s.cat, s.pwd, True)
            st_c = judge(s.cclose, lo, mid, hi)
            options.append(("borderline" if st_c else None, s.cclose, s.cround, lo, mid, "CRL"))
        for status, close, rnd, lo, mid, label in options:
            ease = close / max(mid, 1)
            if status:
                cand = (STATUS_ORDER[status], ease, status, close, rnd, label, s)
                if s.prog not in best or cand[:2] > best[s.prog][:2]:
                    best[s.prog] = cand
            elif every_miss or close >= lo / 1.10:
                cand = (ease, close, rnd, label, s)
                if s.prog not in near or cand[0] > near[s.prog][0]:
                    near[s.prog] = cand
    return best, near


def demand_key(prog):
    d = PROGS[prog]["demand"]
    return (d is None, d or 0, prog)


def item(prog, close, rnd, label, s, status=None):
    p = PROGS[prog]
    inst = INST[p["inst"]]
    out = {"prog": prog, "inst": p["inst"], "college": inst["short"], "type": inst["type"], "branch": p["name"],
           "degree": p["degree"], "close": close, "round": round_label(s, rnd), "rank_type": label,
           "path": path_label(s), "quota": s.quota, "gender": "F" if s.female else "N", "seat": "open" if s.cat == "OPEN" else "cat",
           "y25": s.y25, "y26": s.jclose}
    if status:
        out["tag"] = status
    return out


def marks_gap(st: Student, close, label, s):
    """How much more the student needs for this closing rank: marks if they typed marks, ranks for a rank, else percentile."""
    crl_needed = close
    if label not in ("CRL",):
        base = close / PWD_SHARE if s.pwd else close
        crl_needed = crl_from_cat(base, s.cat) if s.cat != "OPEN" else base
    if st.source == "rank":
        return f"rank lagbhag {fmt(max(1, round(st.mid - crl_needed)))} aur upar chahiye"
    p_need = pct_from_rank(crl_needed)
    if st.from_marks:
        gap = math.ceil(marks_at(p_need, st.f.level) - st.f.marks)
        return f"lagbhag +{max(1, gap)} marks aur"
    return f"lagbhag +{max(0.01, p_need - st.pct):.2f} percentile aur"


# The 50 shown are the most wanted seats of each chance, so a student always sees dream, fair and safe picks together.
MIX = (("borderline", 20), ("likely", 15), ("safe", 15))


def mixed(ordered, best, size=50):
    chosen = set()
    for tag, n in MIX:
        chosen.update([p for p in ordered if best[p][2] == tag][:n])
    for p in ordered:
        if len(chosen) >= size:
            break
        chosen.add(p)
    return sorted(chosen, key=demand_key)


@lru_cache(maxsize=512)
def _ranked(key):
    f = Form(**{k: (list(v) if k == "branches" else v) for k, v in zip(FORM_FIELDS, key)})
    st = Student(f)
    best, near = best_paths(st)
    ordered = sorted(best, key=demand_key)
    lists = {"all": mixed(ordered, best)}
    for kind in ("NIT", "IIIT", "GFTI", "DELHI"):
        lists[kind] = mixed([p for p in ordered if INST[PROGS[p]["inst"]]["type"] == kind], best)
    near_sorted = sorted(near, key=demand_key)
    return st, best, near, lists, near_sorted


def predict(body: PredictIn):
    st, best, near, lists, near_sorted = _ranked(body.key())
    chosen = lists[body.segment] if body.page_size == 25 else lists[body.segment][:20]
    start = (body.page - 1) * body.page_size
    page = chosen[start:start + body.page_size]
    items = []
    for prog in page:
        _, _, status, close, rnd, label, s = best[prog]
        items.append(item(prog, close, rnd, label, s, status))
    seg = body.segment
    near_items = []
    for prog in near_sorted:
        if seg != "all" and INST[PROGS[prog]["inst"]]["type"] != seg:
            continue
        _, close, rnd, label, s = near[prog]
        it = item(prog, close, rnd, label, s)
        it["gap"] = marks_gap(st, close, label, s)
        near_items.append(it)
        if len(near_items) == 5:
            break
    reach = {"all": len(best), **{k: sum(1 for p in best if INST[PROGS[p]["inst"]]["type"] == k) for k in ("NIT", "IIIT", "GFTI", "DELHI")}}
    return {"result": result_block(st), "counts": {k: len(v) for k, v in lists.items()}, "reach": reach, "segment": seg,
            "page": body.page, "pages": max(1, math.ceil(len(chosen) / body.page_size)), "total": len(chosen),
            "items": items, "near": near_items if body.page_size == 25 else [], "note": NOTE}


SPECIAL_STATE = {"GO": "Goa", "JK": "Jammu & Kashmir", "LA": "Ladakh"}


def blocked(st: Student, inst, quota, gender):
    """Why this quota / gender path is closed to this student, or None if it is open to them."""
    f = st.f
    if gender == "F" and not f.female:
        return "Female-only seat sirf girls ke liye hai"
    if quota == "HS" and f.state != inst["state"]:
        return f"Home state quota sirf {inst['state']} ke students ke liye hai"
    if quota == "OS" and f.state == inst["state"]:
        return f"Aapka home state {inst['state']} hai, isliye Other state seat nahi milegi"
    if quota == "DL" and f.state != "Delhi":
        return "Delhi region seat sirf Delhi se 12th pass students ke liye hai"
    if quota == "OD" and f.state == "Delhi":
        return "Delhi ke students Delhi region seat lete hain, Outside Delhi nahi"
    if quota in SPECIAL_STATE and f.state != SPECIAL_STATE[quota]:
        return f"{QUOTA_LABEL[quota]} sirf {SPECIAL_STATE[quota]} ke students ke liye hai"
    return None


def college(body: CollegeIn):
    if body.inst >= len(INST):
        raise HTTPException(404, "College nahi mila.")
    st = Student(body)
    inst = INST[body.inst]
    seats = BY_INST[body.inst]
    rounds = JAC_ROUNDS if inst["body"] == "jac" else JOSAA_ROUNDS
    quotas = sorted({s.quota for s in seats if s.quota in ("AI", "HS", "OS", "DL", "OD") or st.eligible(s)},
                    key=lambda q: list(QUOTA_LABEL).index(q))
    quota = body.quota if body.quota in quotas else next((q for q in quotas if any(st.eligible(s) for s in seats if s.quota == q)), quotas[0])
    gender = body.gender or ("F" if body.female and inst["type"] == "DELHI" and "Women" in inst["name"] else "N")
    if not any(s.female == (gender == "F") for s in seats if s.quota == quota):
        gender = "F" if gender == "N" else "N"
    seat_kind = body.seat or "open"
    cat = "OPEN" if seat_kind == "open" or not st.cat else st.cat
    pwd = body.pwd and any(s.pwd and s.quota == quota and s.cat == cat for s in seats)
    lo, mid, hi, label = st.ranks_for(cat, pwd, inst["body"] == "jac")
    crl = st.crl_range()
    block = blocked(st, inst, quota, gender)
    rows = {}
    for s in seats:
        if s.quota == quota and s.female == (gender == "F") and s.cat == cat and bool(s.pwd) == pwd:
            rows[s.prog] = s
    progs = sorted(rows, key=demand_key)
    shown = progs if body.all else progs[:10]
    if body.prog in rows and body.prog not in shown:  # the tapped branch is always in the sheet, even outside the top 10
        shown = shown + [body.prog]
    out_rows = []
    for prog in shown:
        s = rows[prog]
        cells = []
        for i in range(len(rounds)):
            close = s.closes[i] if i < len(s.closes) else None
            opening = s.opens[i] if i < len(s.opens) else None
            csab = i >= 5 and not s.jac
            mine, worst = (crl[0], crl[2]) if csab else (lo, hi)
            cells.append({"open": opening, "close": close, "in": bool(not block and close and mine <= close),
                          "mine": None if block else mine, "hi": None if block else worst,
                          "unpublished": bool(s.jac and i >= 4)})
        first = next((rounds[i] for i, c in enumerate(cells) if c["in"]), None)
        out_rows.append({"prog": prog, "branch": PROGS[prog]["name"], "degree": PROGS[prog]["degree"], "cells": cells, "first_in": first, "y25": s.y25})
    target = next((r for r in out_rows if r["prog"] == body.prog), None) or next((r for r in out_rows if r["first_in"]), None)
    line = None
    if block:
        line = f"Ye raasta aapke liye nahi: {block}."
    elif target:
        line = ladder_line(target["branch"], rounds, target["cells"])
    elif out_rows:
        line = "Is raaste se aapki rank in branches ke kisi round mein andar nahi aayi."
    return {
        "college": {"id": body.inst, "name": inst["name"], "short": inst["short"], "type": inst["type"], "city": inst["city"], "state": inst["state"]},
        "your_rank": {"label": label, "range": [lo, lo if st.source == "rank" else hi]}, "rounds": rounds, "rows": out_rows, "total": len(progs), "line": line,
        "blocked": block, "y25_label": None if inst["body"] == "jac" else Y25_LABEL,
        "path": {"quota": quota, "gender": gender, "seat": "cat" if cat != "OPEN" else "open"},
        "options": {"quota": [{"key": q, "label": QUOTA_LABEL[q]} for q in quotas],
                    "gender": [g for g in ("N", "F") if any(s.female == (g == "F") and s.quota == quota for s in seats)],
                    "seat": ["open"] + (["cat"] if st.cat and any(s.cat == st.cat and s.quota == quota for s in seats) else []),
                    "cat_label": st.cat},
        "official": OFFICIAL["jac"] if inst["body"] == "jac" else OFFICIAL["josaa"],
        "official_csab": None if inst["body"] == "jac" else OFFICIAL["csab"],
    }


def ladder_line(name, rounds, cells):
    """Same rule as the app's round ladder: surely in once the worst estimate is inside, borderline if only the best is."""
    sure = next((rounds[i] for i, c in enumerate(cells) if c["close"] and c.get("hi") is not None and c["close"] >= c["hi"]), None)
    maybe = next((rounds[i] for i, c in enumerate(cells) if c["in"]), None)
    if sure:
        return f"{name}: aapki rank {sure} se andar aati hai."
    if maybe:
        return f"{name}: {maybe} se borderline, aapki range ke andar par pakka nahi."
    return f"{name}: aapki rank kisi round ki closing rank tak nahi pahunchi."


def meta_extra():
    """What COLLEGE WORLD adds to /api/rank/meta: branch groups, last year's round label and the data notes."""
    return {"branches": GROUPS, "y25_label": Y25_LABEL, "missing": MISSING,
            "sources": [*jm.SOURCES, {"label": "JoSAA 2026 Round 1-5", "url": OFFICIAL["josaa"]}, {"label": "CSAB Special 2026 Round 1-2", "url": OFFICIAL["csab"]},
                        {"label": "JAC Delhi 2026 Round 1-4", "url": OFFICIAL["jac"]},
                        {"label": "JoSAA 2025 final round (archive)", "url": "https://josaa.admissions.nic.in/applicant/seatmatrix/openingclosingrankarchieve.aspx"}]}
