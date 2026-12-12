"""Phase 28 (REQ-720/721): CUT OFF for JEE Main. The student picks ONE thing, a college or a branch, and sees every
round's 2026 cut-off:

    by = "college"  ->  every branch of that college
    by = "branch"   ->  the 100 most wanted college-branches of that branch

A score (marks, percentile or rank) is optional. With it only the rows the student can reach stay: Safe, Likely and
Borderline, by COLLEGE WORLD's own rule (jee_seats.judge). The reference rules, unchanged; other exams come later (REQ-726).
Also here: the JoSAA 2026 seat matrix (seats per program) and the JEE college list for the pickers."""
import json
import math
from typing import List, Literal, Optional

from fastapi import HTTPException
from pydantic import BaseModel, Field, field_validator

from features.rank import jee_seats as rp

_SM = rp.DIR / "jee_main_2026_seat_matrix.json"
JEE_SEATS = {int(k): v for k, v in json.load(open(_SM))["seats"].items()}
LEVELS = ("tough", "normal", "easy")
Category = Literal["GEN", "EWS", "OBC-NCL", "SC", "ST"]


# ---------- target marks ----------
def _marks(crl):
    p = rp.pct_from_rank(crl)
    return round(p, 2), {lvl: min(300, max(-75, math.ceil(rp.marks_at(p, lvl)))) for lvl in LEVELS}


def _crl_needed(close, s, i):
    """The CRL a student needs for a closing rank: CSAB and JAC close on CRL, JoSAA category / PwD seats on their own rank."""
    if s.jac or i >= 5:
        return close
    base = close / rp.PWD_SHARE if s.pwd else close
    return rp.crl_from_cat(base, s.cat) if s.cat != "OPEN" else base


def _rank_type(s):
    if s.jac or (s.cat == "OPEN" and not s.pwd):
        return "CRL"
    if s.pwd:
        return "PwD rank" if s.cat == "OPEN" else f"{s.cat}-PwD rank"
    return f"{s.cat} rank"


class Profile(BaseModel):
    """The student's JEE seat profile (from the College predictor form)."""
    category: Category = "GEN"
    female: bool = False
    pwd: bool = False
    state: Optional[str] = None

    @field_validator("state")
    @classmethod
    def known_state(cls, v):
        if v and v not in rp.STATES:
            raise ValueError("unknown state")
        return v or None


def colleges():
    jee = [{"inst": i, "short": c["short"], "name": c["name"], "type": c["type"], "state": c["state"], "city": c["city"]}
           for i, c in enumerate(rp.INST) if i in rp.BY_INST]
    return {"jee": sorted(jee, key=lambda c: (c["type"] != "NIT", c["short"]))}


LIMIT = 100  # rows of a branch list
NEAR = 3     # nearest misses shown under a filtered list
KIND = {"NIT": "NIT", "IIIT": "IIIT", "GFTI": "GFTI", "DELHI": "JAC Delhi"}
JEE_COLUMNS, JAC_COLUMNS = rp.JOSAA_ROUNDS, rp.JAC_ROUNDS[:4]  # JAC never published its Upgrade / Spot ranks
ELIGIBLE = "Eligible = Safe + Likely + Borderline, College world wala hi rule. Borderline kinare par hai, pakka nahi."


class CutoffIn(Profile):
    """category, female, pwd and state (Profile) are JEE Main's seat profile."""
    exam: Literal["jee"]
    by: Literal["college", "branch"]
    key: str = Field(min_length=1, max_length=60)  # exactly as GET /rank/cutoff/options gave it
    marks: Optional[int] = Field(default=None, ge=-130, le=390)
    percentile: Optional[float] = Field(default=None, ge=0, le=100)
    rank: Optional[int] = Field(default=None, ge=1, le=2_000_000)
    level: Literal["tough", "normal", "easy"] = "normal"  # JEE Main marks only: how hard the student's shift was



def _cell(label, close, state=None, **more):
    """One round of one row. state: "in" = the whole rank range is inside, "edge" = only part of it, "out"."""
    out = {"label": label, "close": close, **more}
    if state and close:
        out["state"] = state
    return out


def _state(close, lo, hi):
    return None if not close else "in" if close >= hi else "edge" if close >= lo else "out"


def _counts(rows):
    return {tag: sum(1 for r in rows if r["tag"] == tag) for tag in ("safe", "likely", "borderline")}


def _trend(prev, cur, higher_harder):
    """Last year vs this year's closing. higher_harder: a bigger number is tougher (BITSAT score). For a closing rank a
    smaller number is tougher. dir = "tough" / "easy" / "same" so the app can draw an up / down / level arrow."""
    if not prev or not cur:
        return None
    d = cur - prev
    if abs(d) < prev * 0.03:
        return {"dir": "same", "prev": prev, "label": "≈ pichhle saal jaisa"}
    harder = d > 0 if higher_harder else d < 0
    return {"dir": "tough" if harder else "easy", "prev": prev,
            "label": "is saal aur mushkil" if harder else "is saal thoda aasaan"}


def _answer(body, head, columns, rows, total, you, near, notes, **more):
    """rows = every row that passed, most wanted first; a branch list keeps the first LIMIT of them."""
    shown = rows[:LIMIT] if body.by == "branch" else rows
    if you:
        you["counts"] = _counts(rows)
    return {"exam": body.exam, "by": body.by, "key": body.key, **head, "columns": columns, "rows": shown, "total": total,
            "eligible": len(rows) if you else None, "limit": LIMIT if body.by == "branch" else None,
            "you": you, "near": near if you else [], "notes": notes, **more}


# ---------- JEE Main ----------
def _jee_row(s, close, rnd, st, level, columns, tag=None):
    p, inst = rp.PROGS[s.prog], rp.INST[s.inst]
    own = rp.JAC_ROUNDS if s.jac else rp.JOSAA_ROUNDS
    cells = []
    for label in columns:
        i = own.index(label) if label in own else None
        if i is None or (s.jac and i >= 4):
            cells.append(_cell(label, None, na=True))  # this college has no such round (JAC Delhi: R1 to R4 only)
            continue
        value = s.closes[i] if i < len(s.closes) else None
        crl = i >= 5  # CSAB closes on CRL, even on a category or PwD seat
        state = None
        if st:
            lo, _, hi, _ = st.ranks_for(s.cat, s.pwd, s.jac or crl)
            state = _state(value, lo, hi)
            if crl and state == "in":
                state = "edge"  # CSAB only fills left-over seats: a seat from it is Borderline at best (best_paths)
        cells.append(_cell(label, value, state, **({"crl": True} if crl and _rank_type(s) != "CRL" else {})))
    pct, marks = _marks(_crl_needed(close, s, rnd))
    branch = p["name"] + (f" ({p['degree']})" if p["degree"] else "")
    path = rp.path_label(s)
    rank_type = "CRL" if rnd >= 5 else _rank_type(s)
    return {"id": f"jee-{s.prog}", "college": inst["short"], "place": f"{inst['city']}, {inst['state']}", "kind": inst["type"],
            "branch": branch, "path": path,
            "rank_type": rank_type, "cells": cells, "final": {"label": own[rnd], "close": close},
            "prev": None if s.jac else {"label": rp.Y25_LABEL, "close": s.y25}, "seats": JEE_SEATS.get(s.prog), "fee": None,
            "need": {"marks": marks[level], "pct": pct, "level": level}, "tag": tag,
            # Like for like: this year's last JoSAA round against last year's, on the same seat path. Never the CSAB
            # closing that may have decided the tag (a left-over round, on CRL): that would always look "easier".
            "trend": None if s.jac else _trend(s.y25, s.jclose, False),
            "save": {"id": f"jee-{s.prog}", "exam": "jee", "title": inst["short"], "sub": branch,
                     "line": f"Closing {rp.fmt(close)} {rank_type} · {own[rnd]} · {path}", "tag": tag,
                     "jee": {"prog": s.prog, "quota": s.quota, "gender": "F" if s.female else "N", "path": path}}}


def _jee(body: CutoffIn):
    if body.marks is not None and not -75 <= body.marks <= 300:
        raise HTTPException(422, "JEE Main marks −75 se 300 ke beech daalo.")
    if body.by == "college":
        if not body.key.isdigit() or int(body.key) not in rp.BY_INST:
            raise HTTPException(404, "College nahi mila.")
        inst = rp.INST[int(body.key)]
        seats, groups = rp.BY_INST[int(body.key)], []
        columns = JAC_COLUMNS if inst["body"] == "jac" else JEE_COLUMNS
        head = {"title": inst["short"], "name": inst["name"], "sub": f"{KIND[inst['type']]} · {inst['city']}, {inst['state']}", "kind": inst["type"]}
    else:
        if body.key not in rp.GROUPS:
            raise HTTPException(404, "Branch nahi mili.")
        seats, groups, columns = None, [body.key], JEE_COLUMNS
        head = {"title": body.key, "name": body.key, "sub": "JEE Main 2026 · NIT, IIIT, GFTI aur Delhi (JAC)", "kind": None}
    scored = body.rank is not None or body.percentile is not None or body.marks is not None
    profile = body.model_dump(include={"category", "female", "pwd", "state"})
    # Without a score only the seat rules are used; the placeholder percentile never reaches the answer.
    form = rp.Form(marks=body.marks, percentile=body.percentile if scored else 50, rank=body.rank, level=body.level, branches=groups, **profile)
    st = rp.Student(form)
    pool = rp.SEATS if seats is None else seats

    # Every program's easiest seat path open to this profile (the same pick as Target marks): the list without a score.
    easiest = {}
    for s in pool:
        if not s.jclose or (groups and rp.PROGS[s.prog]["group"] not in groups) or not st.eligible(s):
            continue
        need = _crl_needed(s.jclose, s, s.jround)
        if s.prog not in easiest or need > easiest[s.prog][0]:
            easiest[s.prog] = (need, s)
    order = sorted(easiest, key=rp.demand_key)
    notes = ["Closing rank = us round mein us seat par allot hui aakhri rank. Chhota number = mushkil seat.",
             "Har row ka seat raasta likha hai: aapki category, gender, PwD aur home state par khulne wala sabse aasaan raasta.",
             "JoSAA rounds (R1–R5) seat ke apne rank type par band hote hain; CSAB 1 aur CSAB 2 hamesha CRL par.",
             "≈ Marks = final closing tak pahunchne ke liye lagbhag kitne marks (aapka chuna hua paper type).", rp.NOTE]
    if columns is JAC_COLUMNS or any(rp.INST[rp.PROGS[p]["inst"]]["body"] == "jac" for p in order[:LIMIT]):
        notes.insert(3, "JAC Delhi (DTU, NSUT, IIIT-Delhi, IGDTUW): sirf R1–R4. Upgrade aur Spot round ki rank JAC ne publish nahi ki.")
    official = rp.OFFICIAL["jac"] if columns is JAC_COLUMNS else rp.OFFICIAL["josaa"]
    if not scored:
        rows = [_jee_row(easiest[p][1], easiest[p][1].jclose, easiest[p][1].jround, None, body.level, columns) for p in order]
        return _answer(body, head, columns, rows, len(order), None, [], notes, metric="rank", prev_label=None if columns is JAC_COLUMNS else rp.Y25_LABEL, official=official)

    best, miss = rp.best_paths(st, seats, every_miss=True)
    rows = []
    for p in sorted(best, key=rp.demand_key):
        _, _, tag, close, rnd, _, s = best[p]
        rows.append(_jee_row(s, close, rnd, st, body.level, columns, tag))
    near = []
    for p in sorted((p for p in miss if p not in best), key=lambda p: -miss[p][0])[:NEAR]:
        _, close, rnd, label, s = miss[p]
        near.append({**_jee_row(s, close, rnd, st, body.level, columns), "gap": rp.marks_gap(st, close, label, s)})
    res = rp.result_block(st)
    line = [res["summary"].split(" · ")[0] + (f" ({body.level.capitalize()} paper)" if st.from_marks else "")]
    if st.source != "percentile":
        line.append(f"{_pct(res['percentile'])} percentile")
    if st.source != "rank":
        line.append(f"rank {_rng(res['crl'])} (CRL)")
    you = {"source": st.source, "summary": res["summary"], "percentile": res["percentile"], "rank": {"label": "CRL", "range": res["crl"]},
           "cat_rank": res.get("cat_rank"), "pwd_rank": res.get("pwd_rank"), "check": res.get("check"), "line": " ≈ ".join(line)}
    if columns is JEE_COLUMNS:
        notes.append("CSAB 1 / CSAB 2 sirf bachi hui seats ke round hain: jo seat sirf wahan se milti hai wo hamesha Borderline hai, isliye uska box peela.")
    return _answer(body, head, columns, rows, len(order), you, near, notes + [ELIGIBLE], metric="rank",
                   prev_label=None if columns is JAC_COLUMNS else rp.Y25_LABEL, official=official)


def _rng(r):
    return rp.fmt(r[0]) if r[0] == r[1] else f"{rp.fmt(r[0])} – {rp.fmt(r[1])}"


def _pct(r):
    return f"{r[0]:.2f}" if r[0] == r[1] else f"{r[0]:.2f} – {r[1]:.2f}"


def cutoff(body: CutoffIn):
    return _jee(body)


# What students type for a branch; the picker also searches every course name inside the group.
SHORT = {"Computer Science": "CSE CS", "AI & Data Science": "AI ML DS AIML AIDS", "Information Technology": "IT", "Mathematics & Computing": "MnC MNC",
         "Electronics & Communication": "ECE EC ENTC VLSI", "Electrical": "EE EEE", "Instrumentation": "EIE ICE", "Mechanical": "ME Mech", "Civil": "CE",
         "Chemical": "CH ChE", "Metallurgy & Materials": "MME Meta", "Production & Industrial": "PIE", "Aerospace": "AE Aero", "Biotechnology": "BT Biotech",
         "Cyber Security & IoT": "Cyber IoT", "Information Science & IT": "ISE IT"}


def _find(group, names):
    return " ".join([SHORT.get(group, ""), *dict.fromkeys(names)]).strip()


def _options():
    """Everything the two pickers need. `key` goes back to POST /rank/cutoff exactly as it is."""
    jee_progs = {}
    for s in rp.SEATS:
        if s.jclose:
            jee_progs.setdefault(rp.PROGS[s.prog]["group"], set()).add(s.prog)
    jee_colleges = sorted((i for i in rp.BY_INST), key=lambda i: (rp.INST[i]["type"] != "NIT", rp.INST[i]["short"]))
    return {
        "limit": LIMIT,
        "jee": {"name": "JEE Main", "score": ["marks", "percentile", "rank"], "marks": [-75, 300], "levels": True, "profile": True,
                "colleges": [{"key": str(i), "title": rp.INST[i]["short"], "sub": f"{KIND[rp.INST[i]['type']]} · {rp.INST[i]['city']}, {rp.INST[i]['state']}",
                              "find": rp.INST[i]["name"], "kind": rp.INST[i]["type"]} for i in jee_colleges],
                "branches": [{"key": g, "title": g, "sub": f"{len(jee_progs[g])} college-branch · {len({rp.PROGS[p]['inst'] for p in jee_progs[g]})} colleges",
                              "find": _find(g, (rp.PROGS[p]["name"] for p in sorted(jee_progs[g])))} for g in rp.GROUPS if g in jee_progs]},
    }


OPTIONS = _options()  # the data never changes while the server runs


def options():
    return OPTIONS


# ---------- saved colleges (Meri colleges list and its PDF), JEE Main seats ----------
JEE_FEE_NOTE = "JoSAA college-wise fee publish nahi karta; JEE colleges ki fee college ki website par dekho."


class CompareItem(BaseModel):
    exam: Literal["jee"]
    id: str
    prog: Optional[int] = None
    quota: Optional[str] = None
    gender: Optional[Literal["N", "F"]] = None
    path: Optional[str] = None


def _jee_seat(it: CompareItem):
    """Saved JEE items carry prog, quota, gender and the readable path 'Home state · OBC-NCL (PwD) · Female-only'."""
    if it.prog is None or not it.path or it.prog >= len(rp.PROGS):
        return None
    part = (it.path.split(" · ") + ["", ""])[1]
    cat = "OPEN" if part.startswith("Open") else part.replace("(PwD)", "").strip()
    pwd, female = "(PwD)" in part, it.gender == "F"
    return next((s for s in rp.BY_INST[rp.PROGS[it.prog]["inst"]]
                 if s.prog == it.prog and s.quota == it.quota and s.cat == cat and bool(s.pwd) == pwd and bool(s.female) == female), None)



def _compare_one(it: CompareItem):
    # JEE Main only (other exams come later)
    s = _jee_seat(it)
    if not s:
        return {"exam": "jee", "id": it.id, "missing": True}
    p, inst = rp.PROGS[s.prog], rp.INST[s.inst]
    rounds = rp.JAC_ROUNDS if s.jac else rp.JOSAA_ROUNDS
    return {"exam": "jee", "id": it.id, "title": inst["short"], "name": inst["name"], "place": f"{inst['city']}, {inst['state']}",
            "sub": p["name"] + (f" ({p['degree']})" if p["degree"] else ""), "path": rp.path_label(s), "rank_label": _rank_type(s),
            # CSAB closes on CRL even for category / PwD seats, so those cells say so.
            "rounds": [{"label": rd, "close": s.closes[i] if i < len(s.closes) else None, "crl": i >= 5 and not s.jac and _rank_type(s) != "CRL"}
                       for i, rd in enumerate(rounds)],
            "final": {"label": rounds[s.jround], "close": s.jclose} if s.jclose else None,
            "prev": {"label": rp.Y25_LABEL, "close": s.y25} if not s.jac else None,
            "seats": JEE_SEATS.get(s.prog), "seats_label": "JoSAA seats (sab quota)" if not s.jac else None,
            "fee": None, "fee_note": JEE_FEE_NOTE, "higher_is_harder": False}


# ---------- Phase 29 (REQ-730/731): TARGET MARKS for one JEE college, branch by branch ----------
class TargetJeeIn(Profile):
    inst: int = Field(ge=0)


def target_jee(body: TargetJeeIn):
    if body.inst >= len(rp.INST):
        raise HTTPException(404, "College nahi mila.")
    inst = rp.INST[body.inst]
    # Only the seat rules are used here; the placeholder percentile never reaches the answer.
    st = rp.Student(rp.Form(percentile=50, category=body.category, female=body.female, pwd=body.pwd, state=body.state))
    best = {}
    for s in rp.BY_INST[body.inst]:
        if not s.jclose or not st.eligible(s):
            continue
        need = _crl_needed(s.jclose, s, s.jround)
        if s.prog not in best or need > best[s.prog][0]:
            best[s.prog] = (need, s)
    rounds = rp.JAC_ROUNDS if inst["body"] == "jac" else rp.JOSAA_ROUNDS
    rows = []
    for prog in sorted(best, key=rp.demand_key):
        need, s = best[prog]
        cells = []
        for i, label in enumerate(rounds):
            close = s.closes[i] if i < len(s.closes) else None
            if close:
                crl = _crl_needed(close, s, i)
                pct, marks = _marks(crl)
                cells.append({"label": label, "close": close, "crl": round(crl), "pct": pct, "marks": marks})
            else:
                cells.append({"label": label, "close": None, "unpublished": bool(s.jac and i >= 4)})
        pct, marks = _marks(need)
        p = rp.PROGS[prog]
        rows.append({"prog": prog, "branch": p["name"], "degree": p["degree"], "group": p["group"], "path": rp.path_label(s),
                     "quota": s.quota, "gender": "F" if s.female else "N",
                     "rank_type": _rank_type(s), "cells": cells, "seats": JEE_SEATS.get(prog), "y25": s.y25,
                     "final": {"label": rounds[s.jround], "close": s.jclose, "crl": round(need), "pct": pct, "marks": marks}})
    return {"exam": "jee", "college": {"id": body.inst, "name": inst["name"], "short": inst["short"], "type": inst["type"],
                                       "city": inst["city"], "state": inst["state"]},
            "rounds": rounds, "rows": rows,
            "official": rp.OFFICIAL["jac"] if inst["body"] == "jac" else rp.OFFICIAL["josaa"],
            "notes": ["Target = 2026 mein us round ki closing rank tak pahunchne ke liye lagbhag kitne marks (paper type ke hisaab se).",
                      "Sabse aasaan seat raasta liya gaya hai jo aapke category, state aur gender par khulta hai.",
                      "Cutoff har saal badalta hai; 10-15 marks extra ka target rakho."]}


# ---------- Phase 29 (REQ-732): COLLEGE COMPARE, saved branches side by side and college vs college (JEE Main) ----------
class CompareIn(BaseModel):
    items: List[CompareItem] = Field(min_length=1, max_length=3)


def compare(body: CompareIn):
    return {"items": [_compare_one(it) for it in body.items],
            "notes": ["Closing rank: chhota number = mushkil seat. BITSAT mein ulta: zyada cutoff score = mushkil.",
                      "JEE seats = JoSAA 2026 seat matrix (us branch ki saari quota-category seats). COMEDK seats = sirf GM."]}


class CollegeRef(BaseModel):
    exam: Literal["jee"]  # other exams come later (REQ-737)
    id: str = Field(min_length=1, max_length=40)  # JEE institute number


class CollegeCompareIn(Profile):
    items: List[CollegeRef] = Field(min_length=1, max_length=3)


CS = "Computer Science"


def _college_one(it: CollegeRef, prof: Profile):
    """One college as a whole: how many branches, the branch needing the fewest / most marks, its Computer Science seat,
    seats and fee. Marks = normal paper, the same numbers as Target marks (JEE: the student's easiest seat path)."""
    gone = {"exam": it.exam, "id": it.id, "missing": True}
    if it.exam == "jee":
        if not it.id.isdigit() or int(it.id) not in rp.BY_INST:
            return gone
        t = target_jee(TargetJeeIn(inst=int(it.id), **prof.model_dump(include={"category", "female", "pwd", "state"})))
        c = t["college"]
        sides = [{"branch": r["branch"] + (f" ({r['degree']})" if r["degree"] else ""), "close": r["final"]["close"], "label": r["final"]["label"],
                  "rank_label": r["rank_type"], "marks": r["final"]["marks"]["normal"], "cs": r["group"] == CS} for r in t["rows"]]
        head = {"title": c["short"], "name": c["name"], "place": f"{c['city']}, {c['state']}", "kind": c["type"]}
        seats, seats_label, fees, fee_note = sum(r["seats"] or 0 for r in t["rows"]), "JoSAA seats (sab quota)", [], JEE_FEE_NOTE
    by_marks = sorted(sides, key=lambda s: s["marks"])
    cs = [s for s in sides if s["cs"]]
    return {"exam": it.exam, "id": it.id, **head, "branches": len(sides), "seats": seats or None, "seats_label": seats_label,
            "fee": [min(fees), max(fees)] if fees else None, "fee_note": fee_note,
            "easiest": by_marks[0] if by_marks else None, "toughest": by_marks[-1] if by_marks else None,
            "cs": max(cs, key=lambda s: s["marks"]) if cs else None, "cs_count": len(cs)}


def compare_colleges(body: CollegeCompareIn):
    return {"items": [_college_one(it, body) for it in body.items],
            "notes": ["Marks = normal paper par 2026 ki final closing tak pahunchne ke liye lagbhag kitne marks. JEE: aapki category, state aur gender ka sabse aasaan seat raasta.",
                      "Sabse aasaan branch = jisme sabse kam marks chahiye; sabse mushkil = sabse zyada.",
                      "Cutoff har saal badalta hai; 10-15 marks extra ka target rakho."]}
