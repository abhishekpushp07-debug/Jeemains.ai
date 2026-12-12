"""JEE Main 2026 Rank World (Phase 22): marks / percentile / rank -> percentile, CRL range, category and PwD rank.

The maths is ported line for line from the reference rank predictor (curves, the k blend, range widths, category bands,
PwD share, paper rows, spread line and notes) and reads only our own copy of the 2026 data (data/rank/jee_main_2026.json.gz).
tests/test_phase22.py checks it against the reference for 1,000 random inputs. Every number is an estimate, never official.
"""
import bisect
import gzip
import json
from pathlib import Path
from typing import List, Literal, Optional

from fastapi import HTTPException
from pydantic import BaseModel, Field, field_validator

DIR = Path(__file__).resolve().parents[2] / "data" / "rank"
DATA = json.load(gzip.open(DIR / "jee_main_2026.json.gz", "rt", encoding="utf-8"))
NTA = DATA["meta"]["nta"]
N = NTA["candidates"]

STATES = [
    "Andaman & Nicobar Islands", "Andhra Pradesh", "Arunachal Pradesh", "Assam", "Bihar", "Chandigarh", "Chhattisgarh",
    "Dadra & Nagar Haveli and Daman & Diu", "Delhi", "Goa", "Gujarat", "Haryana", "Himachal Pradesh", "Jammu & Kashmir",
    "Jharkhand", "Karnataka", "Kerala", "Ladakh", "Lakshadweep", "Madhya Pradesh", "Maharashtra", "Manipur", "Meghalaya",
    "Mizoram", "Nagaland", "Odisha", "Puducherry", "Punjab", "Rajasthan", "Sikkim", "Tamil Nadu", "Telangana", "Tripura",
    "Uttar Pradesh", "Uttarakhand", "West Bengal",
]
GROUPS = ["Computer Science", "AI & Data Science", "Information Technology", "Mathematics & Computing", "Electronics & Communication",
          "Electrical", "Instrumentation", "Mechanical", "Civil", "Chemical", "Metallurgy & Materials", "Production & Industrial",
          "Aerospace", "Biotechnology", "Engineering Physics", "Mining", "Robotics & Mechatronics", "Environmental",
          "Food/Textile/Ceramic", "Science & integrated courses"]
CATEGORIES = ["GEN", "EWS", "OBC-NCL", "SC", "ST"]

NOTE = "2026 ke data par estimate. Asli cutoff har saal badalta hai."


CURVES = {lvl: (c["pct"], c["marks"]) for lvl, c in DATA["marks"].items()}


def _lerp(x, xs, ys):
    i = bisect.bisect_left(xs, x)
    if i <= 0:
        return ys[0]
    if i >= len(xs):
        return ys[-1]
    x0, x1, y0, y1 = xs[i - 1], xs[i], ys[i - 1], ys[i]
    return y0 if x1 == x0 else y0 + (x - x0) * (y1 - y0) / (x1 - x0)


def pct_from_marks(marks: float, level: str) -> float:
    pct, mk = CURVES[level]
    return min(100.0, max(0.0, _lerp(marks, mk, pct)))


def marks_at(pct: float, level: str) -> float:
    p, mk = CURVES[level]
    return _lerp(pct, p, mk)


# ---------- percentile <-> CRL, fitted on NTA's own count at the General cut-off ----------
P_UR, R_UR = NTA["advanced_cutoff"][0][2], NTA["advanced_cutoff"][0][3]
K_UR = R_UR / ((100 - P_UR) / 100 * N)  # 0.956: NTA's count sits below the plain formula


def _k(p):
    x = 100 - p
    if x <= 100 - P_UR:
        return 1 - (1 - K_UR) * x / (100 - P_UR)
    return K_UR + (1 - K_UR) * (x - (100 - P_UR)) / P_UR


def rank_from_pct(p: float) -> int:
    p = min(100.0, max(0.0, p))
    return max(1, min(N, round(_k(p) * (100 - p) / 100 * N)))


def pct_from_rank(r: float) -> float:
    lo, hi = 0.0, 100.0
    for _ in range(50):
        mid = (lo + hi) / 2
        if _k(mid) * (100 - mid) / 100 * N > r:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


# ---------- category rank: share of each category along the CRL, from NTA's category counts ----------
# Above the General cut-off NTA publishes no split, so the top band uses typical shares (estimate).
TOP_SHARE = {"EWS": 0.13, "OBC-NCL": 0.27, "SC": 0.045, "ST": 0.013}
PWD_SHARE = NTA["categories"]["PwD"] / N


def _bands(cat):
    row = next(r for r in NTA["advanced_cutoff"] if r[0] == cat)
    r_cut = rank_from_pct(row[2])
    top = TOP_SHARE[cat] * R_UR
    band = row[3] / (r_cut - R_UR)
    rest = (NTA["categories"][cat] - top - row[3]) / (N - r_cut)
    return [(0, R_UR, TOP_SHARE[cat]), (R_UR, r_cut, band), (r_cut, N, rest)]


BANDS = {c: _bands(c) for c in TOP_SHARE}


def cat_rank(crl: float, cat: str) -> int:
    total = 0.0
    for a, b, share in BANDS[cat]:
        if crl <= a:
            break
        total += (min(crl, b) - a) * share
    return max(1, round(total))


def crl_from_cat(rank: float, cat: str) -> float:
    total = 0.0
    for a, b, share in BANDS[cat]:
        width = (b - a) * share
        if rank <= total + width:
            return a + (rank - total) / share
        total += width
    return N


def cap(r):
    return 200 if r < 2000 else 500 if r < 10000 else 1000


def fmt(n):
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ",".join(([head] if head else []) + parts + [tail])


class Form(BaseModel):
    marks: Optional[int] = Field(default=None, ge=-75, le=300)
    percentile: Optional[float] = Field(default=None, ge=0, le=100)
    rank: Optional[int] = Field(default=None, ge=1, le=2_000_000)  # the scorecard's All India Rank (CRL)
    level: Literal["tough", "normal", "easy"] = "normal"
    category: Literal["GEN", "EWS", "OBC-NCL", "SC", "ST"] = "GEN"
    female: bool = False
    pwd: bool = False
    state: Optional[str] = None
    branches: List[str] = []

    @field_validator("state")
    @classmethod
    def known_state(cls, v):
        if v and v not in STATES:
            raise ValueError("unknown state")
        return v or None

    @field_validator("branches")
    @classmethod
    def known_groups(cls, v):
        return sorted({g for g in v if g in GROUPS})

    def key(self):
        return tuple(tuple(self.branches) if k == "branches" else getattr(self, k) for k in FORM_FIELDS)


FORM_FIELDS = ("marks", "percentile", "rank", "level", "category", "female", "pwd", "state", "branches")


class Student:
    """Everything the seat check needs, worked out once per form."""

    def __init__(self, f: Form):
        if f.rank is None and f.percentile is None and f.marks is None:
            raise HTTPException(422, "Marks, percentile ya rank mein se koi ek daalo.")
        self.f = f
        # The most exact number the student gave wins: scorecard rank, then NTA percentile, then marks.
        self.source = "rank" if f.rank is not None else "percentile" if f.percentile is not None else "marks"
        self.from_marks = self.source == "marks"
        self.cat = None if f.category == "GEN" else f.category
        if self.source == "rank":
            # A scorecard rank is exact; the small band only marks seats that close just behind it as Borderline.
            r = min(N, f.rank)
            self.pct = pct_from_rank(r)
            self.lo = self.mid = r
            self.hi = min(N, r + min(cap(r), max(4, round(r * 0.02))))
            return
        p = pct_from_marks(f.marks, f.level) if self.from_marks else f.percentile
        self.pct = p
        r = rank_from_pct(p)
        w = min(cap(r), max(4, round(r * (0.10 if self.from_marks else 0.02))))
        self.hi = min(N, max(1, r - w // 2) + w)
        self.lo = max(1, self.hi - w)
        self.mid = r

    def crl_range(self):
        return self.lo, self.mid, self.hi

    def ranks_for(self, cat, pwd, crl_only):
        lo, mid, hi = self.crl_range()
        if crl_only:
            return lo, mid, hi, "CRL"
        if cat != "OPEN":
            lo, mid, hi = cat_rank(lo, cat), cat_rank(mid, cat), cat_rank(hi, cat)
        if pwd:
            lo, mid, hi = max(1, round(lo * PWD_SHARE)), max(1, round(mid * PWD_SHARE)), max(1, round(hi * PWD_SHARE))
        label = ("CRL" if cat == "OPEN" else f"{cat} rank") if not pwd else ("PwD rank" if cat == "OPEN" else f"{cat}-PwD rank")
        return lo, mid, hi, label


def result_block(st: Student):
    f = st.f
    lo, mid, hi = st.crl_range()
    if st.source == "rank":  # the card shows the scorecard rank itself, not the Borderline band behind it
        hi = lo
    p_hi, p_lo = pct_from_rank(lo), pct_from_rank(hi)
    if p_hi - p_lo > 0.5:
        mid_p = (p_hi + p_lo) / 2
        p_hi, p_lo = mid_p + 0.25, mid_p - 0.25
    score = f"Rank {fmt(f.rank)}" if st.source == "rank" else f"{f.marks} marks" if st.from_marks else f"{f.percentile:g} percentile"
    res = {"percentile": [round(p_lo, 2), round(min(100, p_hi), 2)], "crl": [lo, hi], "from_marks": st.from_marks, "source": st.source,
           "summary": " · ".join(x for x in [score, f.level.capitalize() if st.from_marks else None,
                                              {"GEN": "General"}.get(f.category, f.category),
                                              "Female" if f.female else None, "PwD" if f.pwd else None] if x)}
    if st.source == "percentile":
        res["percentile"] = [round(f.percentile, 2), round(f.percentile, 2)]
    if st.cat:
        res["cat_rank"] = {"label": f"{st.cat} rank", "range": [cat_rank(lo, st.cat), cat_rank(hi, st.cat)]}
    if f.pwd:
        base = (cat_rank(lo, st.cat), cat_rank(hi, st.cat)) if st.cat else (lo, hi)
        res["pwd_rank"] = {"label": "PwD rank" if not st.cat else f"{st.cat}-PwD rank",
                           "range": [max(1, round(base[0] * PWD_SHARE)), max(1, round(base[1] * PWD_SHARE))]}
    if st.from_marks:
        tough = rank_from_pct(pct_from_marks(f.marks, "tough"))
        easy = rank_from_pct(pct_from_marks(f.marks, "easy"))
        res["spread"] = f"Tough paper hota to rank lagbhag {fmt(tough)}, Easy paper hota to lagbhag {fmt(easy)}."
    elif f.marks is not None:
        fits = {lvl: abs(marks_at(st.pct, lvl) - f.marks) for lvl in CURVES}
        paper = min(fits, key=fits.get)
        res["paper"] = f"Aapke marks ke hisaab se paper {paper.capitalize()} jaisa tha."
        if f.marks < marks_at(st.pct, "tough") - 12 or f.marks > marks_at(st.pct, "easy") + 12:
            res["check"] = f"Marks aur {st.source} aapas mein mel nahi kha rahe, ek baar check kar lo."
    if st.source == "rank" and f.percentile is not None and abs(rank_from_pct(f.percentile) - st.mid) > max(500, 0.25 * st.mid):
        res["check"] = "Rank aur percentile aapas mein mel nahi kha rahe, ek baar check kar lo."
    if f.state == "Delhi":
        res["delhi_note"] = "Delhi region cutoff ke liye 11th-12th Delhi ke school se hona zaroori hai."
    return res


CHART = ([round(99.9 - 0.1 * i, 1) for i in range(10)] + [round(98.8 - 0.2 * i, 1) for i in range(20)]
         + [round(94.5 - 0.5 * i, 1) for i in range(10)] + [float(89 - i) for i in range(10)])


def chart(category: str = "GEN", pwd: bool = False) -> list:
    """The 50 percentile lines (99.9 -> 80): CRL, or the chosen category's (and PwD) estimate, and Normal-paper marks."""
    out = []
    for p in CHART:
        r = rank_from_pct(p)
        if category != "GEN":
            r = cat_rank(r, category)
        if pwd:
            r = max(1, round(r * PWD_SHARE))
        out.append({"pct": p, "rank": r, "marks": round(marks_at(p, "normal"))})
    return out


SOURCES = [{"label": "NTA JEE Main 2026 result (20 Apr 2026)", "url": "https://cdnbbsr.s3waas.gov.in/s3f8e59f4b2fe7c5705bf878bbd494ccdf/uploads/2026/04/20260420809492136.pdf"}]


def meta():
    return {"states": STATES, "categories": CATEGORIES, "chart": chart(), "note": NOTE, "candidates": N, "sources": SOURCES}


class EstimateIn(BaseModel):
    exam: Literal["jee", "comedk"] = "jee"  # Phase 30: Rank World's COMEDK (the reference rule)
    marks: int = Field(ge=-75, le=300)
    level: Literal["tough", "normal", "easy"] = "normal"
    category: Literal["GEN", "EWS", "OBC-NCL", "SC", "ST"] = "GEN"
    pwd: bool = False


EST_NOTES = ["Tough / Normal / Easy = aapki shift ka paper kaisa tha; NTA 2026 ke shift-wise percentile data se.",
             "Category aur PwD rank estimate hain; NTA inki table nahi deta.",
             "Ye 2026 ke data par andaaza hai, guarantee nahi."]


def estimate(body: EstimateIn):
    """Rank World: marks -> percentile and rank (no colleges), with all three paper types side by side."""
    if body.exam == "comedk":
        from features.rank import comedk as ck  # loaded on first use, like the reference's own module
        if body.marks < 0 or body.marks > ck.MAX_MARKS:
            raise HTTPException(422, "COMEDK marks 0 se 180 ke beech daalo.")
        return ck.estimate(body.marks)
    blocks = {lvl: result_block(Student(Form(marks=body.marks, level=lvl, category=body.category, pwd=body.pwd)))
              for lvl in ("tough", "normal", "easy")}
    levels = [{"level": lvl, "percentile": r["percentile"], "crl": r["crl"], "cat_rank": r.get("cat_rank"), "pwd_rank": r.get("pwd_rank")}
              for lvl, r in blocks.items()]
    return {"exam": "jee", "result": blocks[body.level], "levels": levels, "candidates": N, "notes": EST_NOTES}


class PercentileIn(BaseModel):
    percentile: float = Field(ge=0, le=100)
    category: Literal["GEN", "EWS", "OBC-NCL", "SC", "ST"] = "GEN"
    pwd: bool = False


LEVELS = ("tough", "normal", "easy")


def percentile(body: PercentileIn):
    st = Student(Form(percentile=body.percentile, category=body.category, pwd=body.pwd))
    return {"result": result_block(st), "candidates": N,
            "marks": [{"level": lvl, "marks": round(marks_at(body.percentile, lvl))} for lvl in LEVELS],
            "notes": ["Rank NTA JEE Main 2026 ke 15.38 lakh candidates ke percentile data se; same percentile par rank ki chhoti si range banti hai.",
                      "Category aur PwD rank estimate hain; NTA inki table nahi deta.",
                      "Marks = is percentile ke liye us type ki shift mein lagbhag kitne marks lage."]}
