"""Phase 28 (REQ-720/721) + Phase 30 (REQ-770): CUT OFF for JEE Main, COMEDK and BITSAT. The student picks ONE thing, a college or a branch, and sees every
round's 2026 cut-off:

    by = "college"  ->  every branch of that college
    by = "branch"   ->  the 100 most wanted college-branches of that branch

A score (marks, percentile or rank) is optional. With it only the rows the student can reach stay: Safe, Likely and
Borderline, by COLLEGE WORLD's own rule (jee_seats.judge). The reference rules, unchanged (rank_cutoff + rank_tools).
Also here: the JoSAA 2026 seat matrix (seats per program) and the JEE college list for the pickers."""
import json
import math
from typing import List, Literal, Optional

from fastapi import HTTPException
from pydantic import BaseModel, Field, field_validator

from features.rank import bitsat as rank_bitsat
from features.rank import comedk as ck
from features.rank import jee_seats as rp

rb = rank_bitsat  # the reference's two names for the BITSAT module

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


class TargetComedkIn(BaseModel):
    code: str


def _comedk_marks(close):
    per = [next((m for m in range(ck.MAX_MARKS + 1) if ck._curve_rank(c["points"], m) <= close), ck.MAX_MARKS) for c in ck.CURVES]
    return [min(per), max(per)], ck.marks_for(close)


def target_comedk(body: TargetComedkIn):
    if body.code not in ck.BY_COLLEGE:
        raise HTTPException(404, "College nahi mila.")
    rows = []
    for s in ck.BY_COLLEGE[body.code]:
        cells = []
        for label, close in zip(ck.ROUNDS, s.rounds):
            if close:
                rng, mid = _comedk_marks(close)
                cells.append({"label": label, "close": close, "marks": rng, "mid": mid})
            else:
                cells.append({"label": label, "close": None})
        rng, mid = _comedk_marks(s.close)
        rows.append({"cc": s.cc, "course": ck._D["courses"].get(s.cc, s.cc), "group": ck.group_of(s.cc), "cells": cells,
                     "final": {"label": ck.ROUNDS[s.rnd], "close": s.close, "marks": rng, "mid": mid},
                     "fee": s.fee, "seats": s.gm, "y25": s.y25})
    return {"exam": "comedk", "college": ck.INFO[body.code], "rounds": ck.ROUNDS, "rows": rows, "official": ck.OFFICIAL,
            "notes": ["Target = 2026 mein us round ki GM closing rank tak pahunchne ke liye lagbhag kitne marks (3 public analyses ki range).",
                      "COMEDK marks-rank table publish nahi karta; 5-10 marks extra ka target rakho."]}


def target_bitsat():
    return {"exam": "bitsat", "years": rank_bitsat.YEARS, "max": rank_bitsat.MAX, "source": rank_bitsat.SOURCE,
            "rows": [{"id": r["id"], "campus": r["campus"], "college": r["college"], "program": r["program"], "degree": r["degree"],
                      "cutoff": r["cutoff"], "history": r["history"], "safe": min(rank_bitsat.MAX, r["cutoff"] + 10)} for r in rank_bitsat.ROWS],
            "notes": ["BITSAT mein cutoff hi target hai: 2026 final cutoff, sab categories ke liye ek.",
                      "Safe = cutoff + 10, kyunki cutoff har saal 10-20 marks upar-neeche hota hai."]}


def colleges():
    jee = [{"inst": i, "short": c["short"], "name": c["name"], "type": c["type"], "state": c["state"], "city": c["city"]}
           for i, c in enumerate(rp.INST) if i in rp.BY_INST]
    comedk = [{"code": code, "short": ck.INFO[code]["short"], "name": ck.INFO[code]["name"], "city": ck.INFO[code]["city"]}
              for code in sorted(ck.BY_COLLEGE, key=lambda c: ck.BY_COLLEGE[c][0].demand)]
    bitsat = [{"campus": campus, "name": f"BITS {campus}", "programs": sum(r["campus"] == campus for r in rank_bitsat.ROWS)}
              for campus in ("Pilani", "Goa", "Hyderabad") if any(r["campus"] == campus for r in rank_bitsat.ROWS)]
    return {"jee": sorted(jee, key=lambda c: (c["type"] != "NIT", c["short"])), "comedk": comedk, "bitsat": bitsat}


LIMIT = 100  # rows of a branch list
NEAR = 3     # nearest misses shown under a filtered list
KIND = {"NIT": "NIT", "IIIT": "IIIT", "GFTI": "GFTI", "DELHI": "JAC Delhi"}
JEE_COLUMNS, JAC_COLUMNS = rp.JOSAA_ROUNDS, rp.JAC_ROUNDS[:4]  # JAC never published its Upgrade / Spot ranks
ELIGIBLE = "Eligible = Safe + Likely + Borderline, College world wala hi rule. Borderline kinare par hai, pakka nahi."


class CutoffIn(Profile):
    """category, female, pwd and state (rank_tools.Profile) are used by JEE Main only."""
    exam: Literal["jee", "comedk", "bitsat"]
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


COMEDK_MID = [ck.mid_rank(m) for m in range(ck.MAX_MARKS + 1)]  # marks -> middle rank estimate, worked out once


def _comedk_row(s, st=None):
    c = ck.INFO[s.code]
    cells = [_cell(label, close, _state(close, st.lo, st.hi) if st else None) for label, close in zip(ck.ROUNDS, s.rounds)]
    course = ck._D["courses"].get(s.cc, s.cc)
    tag = st.judge(s.close) if st else None
    return {"id": f"{s.code}|{s.cc}", "college": c["short"], "place": c["city"], "kind": "COMEDK", "branch": course,
            "path": "GM · All India", "rank_type": "COMEDK rank", "cells": cells, "final": {"label": ck.ROUNDS[s.rnd], "close": s.close},
            "prev": {"label": "2025 final", "close": s.y25}, "seats": s.gm, "fee": s.fee,
            "need": {"marks": next((m for m, r in enumerate(COMEDK_MID) if r <= s.close), ck.MAX_MARKS)}, "tag": tag,
            "trend": _trend(s.y25, s.close, False),
            "save": {"id": f"comedk-{s.code}|{s.cc}", "exam": "comedk", "title": c["short"], "sub": course,
                     "line": f"COMEDK 2026 closing {ck.fmt(s.close)} · {ck.ROUNDS[s.rnd]} · GM", "tag": tag}}


def _comedk(body: CutoffIn):
    if body.percentile is not None:
        raise HTTPException(422, "COMEDK mein percentile nahi chalta. Marks ya rank daalo.")
    if body.marks is not None and not 0 <= body.marks <= ck.MAX_MARKS:
        raise HTTPException(422, "COMEDK marks 0 se 180 ke beech daalo.")
    if body.rank is not None and body.rank > 200000:
        raise HTTPException(422, "COMEDK rank 1 se 2,00,000 ke beech daalo.")
    if body.by == "college":
        if body.key not in ck.BY_COLLEGE:
            raise HTTPException(404, "College nahi mila.")
        c = ck.INFO[body.key]
        seats, head = ck.BY_COLLEGE[body.key], {"title": c["short"], "name": c["name"], "sub": f"COMEDK · GM · {c['city'] or 'Karnataka'}", "kind": "COMEDK"}
    else:
        if body.key not in ck.GROUPS:
            raise HTTPException(404, "Branch nahi mili.")
        seats = [s for s in ck.SEATS if ck.group_of(s.cc) == body.key]
        head = {"title": body.key, "name": body.key, "sub": "COMEDK 2026 · GM (All India) seats", "kind": None}
    notes = ["Closing rank = us round mein GM seat par allot hui aakhri rank. Chhota number = mushkil seat.",
             "— = us round mein is seat par allotment nahi hua.", "≈ Marks = final closing tak pahunchne ke liye lagbhag kitne marks (180 mein se).", *ck.NOTES[:1]]
    more = {"metric": "rank", "prev_label": "2025 final", "official": ck.OFFICIAL}
    if body.rank is None and body.marks is None:
        return _answer(body, head, ck.ROUNDS, [_comedk_row(s) for s in seats], len(seats), None, [], notes, **more)
    st = ck.Student(ck.Form(marks=body.marks, rank=body.rank))
    rows = [_comedk_row(s, st) for s in seats if st.judge(s.close)]
    missed = sorted((s for s in seats if not st.judge(s.close)), key=lambda s: -s.close)[:NEAR]
    est = ck.estimate(body.marks) if st.from_marks else None
    you = {"source": "marks" if st.from_marks else "rank", "summary": ck.result_block(st, 0, 0)["summary"],
           "percentile": est["percentile"] if est else None, "rank": {"label": "COMEDK rank", "range": st.shown}, "cat_rank": None, "pwd_rank": None,
           "check": "COMEDK marks-rank table publish nahi karta, isliye marks se rank ek andaaza hai." if st.from_marks else None,
           "line": (f"{body.marks} / {ck.MAX_MARKS} marks ≈ rank {_rng(st.shown)} (beech ka andaaza {rp.fmt(st.mid)}) ≈ {_pct(est['percentile'])} percentile"
                    if est else f"Rank {rp.fmt(body.rank)} · GM (All India)")}
    near = [{**_comedk_row(s, st), "gap": st.gap(s.close)} for s in missed]
    return _answer(body, head, ck.ROUNDS, rows, len(seats), you, near, notes + [ELIGIBLE], **more)


def _bitsat_row(r, score=None):
    tag = rb.chance(score, r["cutoff"]) if score is not None else None
    last = len(rb.YEARS) - 1
    state = None if score is None else "in" if tag in ("safe", "likely") else "edge" if tag else "out"
    cells = [_cell(str(y), h, state if i == last else None) for i, (y, h) in enumerate(zip(rb.YEARS, r["history"]))]
    prev = r["history"][-2] if len(r["history"]) >= 2 else None
    return {"id": r["id"], "college": r["college"], "place": r["campus"], "kind": "BITS", "branch": r["program"], "path": "Sab categories, ek cutoff",
            "rank_type": f"score / {rb.MAX}", "cells": cells, "final": {"label": str(rb.YEARS[-1]), "close": r["cutoff"]},
            "prev": None, "seats": None, "fee": None, "need": {"marks": r["cutoff"]}, "tag": tag,
            "trend": _trend(prev, r["cutoff"], True),
            "save": {"id": f"bitsat-{r['id']}", "exam": "bitsat", "title": r["college"], "sub": r["program"],
                     "line": f"BITSAT 2026 cutoff {r['cutoff']} / {rb.MAX}", "tag": tag}}


def _bitsat(body: CutoffIn):
    if body.percentile is not None or body.rank is not None:
        raise HTTPException(422, "BITSAT mein sirf score chalta hai (390 mein se).")
    if body.by == "college":
        rows_in = [r for r in rb.ROWS if r["campus"] == body.key]
        if not rows_in:
            raise HTTPException(404, "Campus nahi mila.")
        head = {"title": rows_in[0]["college"], "name": rows_in[0]["college"], "sub": f"BITSAT · {body.key} campus", "kind": "BITS"}
    else:
        rows_in = [r for r in rb.ROWS if r["id"].split("-", 1)[1] == body.key]
        if not rows_in:
            raise HTTPException(404, "Program nahi mila.")
        head = {"title": rb.NAMES[body.key], "name": rb.NAMES[body.key], "sub": "BITSAT · Pilani, Goa aur Hyderabad", "kind": None}
    columns = [str(y) for y in rb.YEARS]
    notes = ["BITS round-wise cutoff publish nahi karta. Yahan 5 saal ke final cutoff score hain; sabse naya saal hi aaj ka cutoff hai.",
             "Cutoff score: bada number = mushkil. Aapka score cutoff ke barabar ya zyada ho to seat milti hai.", *rb.NOTES[:2]]
    more = {"metric": "score", "prev_label": None, "official": rb.SOURCE}
    if body.marks is None:
        return _answer(body, head, columns, [_bitsat_row(r) for r in rows_in], len(rows_in), None, [], notes, **more)
    rows = [_bitsat_row(r, body.marks) for r in rows_in if rb.chance(body.marks, r["cutoff"])]
    missed = sorted((r for r in rows_in if not rb.chance(body.marks, r["cutoff"])), key=lambda r: r["cutoff"])[:NEAR]
    you = {"source": "marks", "summary": f"{body.marks} / {rb.MAX}", "percentile": None, "rank": None, "cat_rank": None, "pwd_rank": None, "check": None,
           "line": f"Score {body.marks} / {rb.MAX} · BITSAT mein percentile aur rank publish nahi hote, seedha cutoff score se milaya"}
    near = [{**_bitsat_row(r, body.marks), "gap": f"+{r['cutoff'] - body.marks} marks aur"} for r in missed]
    return _answer(body, head, columns, rows, len(rows_in), you, near,
                   notes + ["Eligible = Safe (cutoff se 10+ upar), Likely (cutoff ya upar) aur Borderline (cutoff se 5 tak neeche, pakka nahi)."], **more)


def cutoff(body: CutoffIn):
    return {"jee": _jee, "comedk": _comedk, "bitsat": _bitsat}[body.exam](body)


# What students type for a branch; the picker also searches every course name inside the group.
SHORT = {"Computer Science": "CSE CS", "AI & Data Science": "AI ML DS AIML AIDS", "Information Technology": "IT", "Mathematics & Computing": "MnC MNC",
         "Electronics & Communication": "ECE EC ENTC VLSI", "Electrical": "EE EEE", "Instrumentation": "EIE ICE", "Mechanical": "ME Mech", "Civil": "CE",
         "Chemical": "CH ChE", "Metallurgy & Materials": "MME Meta", "Production & Industrial": "PIE", "Aerospace": "AE Aero", "Biotechnology": "BT Biotech",
         "Cyber Security & IoT": "Cyber IoT", "Information Science & IT": "ISE IT"}


def _find(group, names):
    return " ".join([SHORT.get(group, ""), *dict.fromkeys(names)]).strip()


def _options():
    """Everything the two pickers need, per exam. `key` goes back to POST /rank/cutoff exactly as it is."""
    jee_progs = {}
    for s in rp.SEATS:
        if s.jclose:
            jee_progs.setdefault(rp.PROGS[s.prog]["group"], set()).add(s.prog)
    jee_colleges = sorted((i for i in rp.BY_INST), key=lambda i: (rp.INST[i]["type"] != "NIT", rp.INST[i]["short"]))
    comedk_groups = {g: [s for s in ck.SEATS if ck.group_of(s.cc) == g] for g in ck.GROUPS}
    programs = {}
    for r in rb.ROWS:  # already highest cut-off first
        programs.setdefault(r["id"].split("-", 1)[1], []).append(r["campus"])
    return {
        "limit": LIMIT,
        "jee": {"name": "JEE Main", "score": ["marks", "percentile", "rank"], "marks": [-75, 300], "levels": True, "profile": True,
                "colleges": [{"key": str(i), "title": rp.INST[i]["short"], "sub": f"{KIND[rp.INST[i]['type']]} · {rp.INST[i]['city']}, {rp.INST[i]['state']}",
                              "find": rp.INST[i]["name"], "kind": rp.INST[i]["type"]} for i in jee_colleges],
                "branches": [{"key": g, "title": g, "sub": f"{len(jee_progs[g])} college-branch · {len({rp.PROGS[p]['inst'] for p in jee_progs[g]})} colleges",
                              "find": _find(g, (rp.PROGS[p]["name"] for p in sorted(jee_progs[g])))} for g in rp.GROUPS if g in jee_progs]},
        "comedk": {"name": "COMEDK", "score": ["marks", "rank"], "marks": [0, ck.MAX_MARKS], "levels": False, "profile": False,
                   "colleges": [{"key": code, "title": ck.INFO[code]["short"], "sub": ck.INFO[code]["city"] or "Karnataka", "find": ck.INFO[code]["name"], "kind": "COMEDK"}
                                for code in sorted(ck.BY_COLLEGE, key=lambda c: ck.BY_COLLEGE[c][0].demand)],
                   "branches": [{"key": g, "title": g, "sub": f"{len(v)} college-course · {len({s.code for s in v})} colleges",
                                 "find": _find(g, (ck._D["courses"].get(s.cc, s.cc) for s in v))} for g, v in comedk_groups.items() if v]},
        "bitsat": {"name": "BITSAT", "score": ["marks"], "marks": [-130, rb.MAX], "levels": False, "profile": False,
                   "colleges": [{"key": c, "title": rb.COLLEGE[c], "sub": f"{sum(r['campus'] == c for r in rb.ROWS)} programs", "kind": "BITS"}
                                for c in ("Pilani", "Goa", "Hyderabad")],
                   "branches": [{"key": k, "title": rb.NAMES[k], "sub": " · ".join(c for c in ("Pilani", "Goa", "Hyderabad") if c in campuses)}
                                for k, campuses in programs.items()]},
    }


OPTIONS = _options()  # the data never changes while the server runs


def options():
    return OPTIONS


# ---------- saved colleges (Meri colleges list and its PDF), JEE Main seats ----------
JEE_FEE_NOTE = "JoSAA college-wise fee publish nahi karta; JEE colleges ki fee college ki website par dekho."


class CompareItem(BaseModel):
    exam: Literal["jee", "bitsat", "comedk"]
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
    if it.exam == "jee":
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
    if it.exam == "comedk":
        code, _, cc = it.id.partition("|")
        s = next((x for x in ck.BY_COLLEGE.get(code, []) if x.cc == cc), None)
        if not s:
            return {"exam": "comedk", "id": it.id, "missing": True}
        c = ck.INFO[code]
        return {"exam": "comedk", "id": it.id, "title": c["short"], "name": c["name"], "place": c["city"],
                "sub": ck._D["courses"].get(cc, cc), "path": "GM · All India", "rank_label": "COMEDK rank",
                "rounds": [{"label": rd, "close": v} for rd, v in zip(ck.ROUNDS, s.rounds)],
                "final": {"label": ck.ROUNDS[s.rnd], "close": s.close}, "prev": {"label": "2025 final", "close": s.y25},
                "seats": s.gm, "seats_label": "GM seats", "fee": s.fee, "higher_is_harder": False}
    r = next((x for x in rank_bitsat.ROWS if x["id"] == it.id), None)
    if not r:
        return {"exam": "bitsat", "id": it.id, "missing": True}
    years = rank_bitsat.YEARS
    return {"exam": "bitsat", "id": it.id, "title": r["college"], "name": r["college"], "place": r["campus"], "sub": r["program"],
            "path": "Sab categories, ek cutoff", "rank_label": f"score / {rank_bitsat.MAX}",
            "rounds": [{"label": str(y), "close": v} for y, v in zip(years, r["history"])],
            "final": {"label": str(years[-1]), "close": r["cutoff"]}, "prev": {"label": str(years[-2]), "close": r["last"]},
            "seats": None, "fee": None, "fee_note": "BITS program-wise fee aur seats bits-pilani.ac.in par.", "higher_is_harder": True}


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
    exam: Literal["jee", "bitsat", "comedk"]
    id: str = Field(min_length=1, max_length=40)  # JEE institute number, COMEDK code, BITS campus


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
    elif it.exam == "comedk":
        if it.id not in ck.BY_COLLEGE:
            return gone
        t = target_comedk(TargetComedkIn(code=it.id))
        c = t["college"]
        sides = [{"branch": r["course"], "close": r["final"]["close"], "label": r["final"]["label"], "rank_label": "COMEDK rank",
                  "marks": r["final"]["mid"], "cs": r["group"] == CS} for r in t["rows"]]
        head = {"title": c["short"], "name": c["name"], "place": c["city"], "kind": "COMEDK"}
        seats, seats_label, fees, fee_note = sum(r["seats"] or 0 for r in t["rows"]), "GM seats", [r["fee"] for r in t["rows"] if r["fee"]], None
    else:
        rows = [r for r in rank_bitsat.ROWS if r["campus"] == it.id]
        if not rows:
            return gone
        sides = [{"branch": r["program"], "close": r["cutoff"], "label": str(rank_bitsat.YEARS[-1]), "rank_label": f"score / {rank_bitsat.MAX}",
                  "marks": r["cutoff"], "cs": CS in r["program"]} for r in rows]
        head = {"title": rows[0]["college"], "name": rows[0]["college"], "place": it.id, "kind": "BITS"}
        seats, seats_label, fees, fee_note = 0, None, [], "BITS program-wise fee aur seats bits-pilani.ac.in par."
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
