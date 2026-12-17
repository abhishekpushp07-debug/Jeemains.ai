"""JEELIVE.AI Rank: JEE Advanced (IIT + IISc seats of JoSAA 2026) and WBJEE (WBJEEB 2026 counselling) for every Rank tool.

Data: rank_data/jee_adv_2026.json.gz (tools/rank_data/build_advanced.py) and rank_data/wbjee_2026.json.gz
(tools/rank_data/build_wbjee.py), all official opening/closing ranks, every round, college-wise and branch-wise.
JEE Advanced marks -> rank comes from the official JEE (Advanced) 2026 report tables; WBJEE does not publish one, so three
public analyses are kept side by side (like COMEDK). Pure in-memory lookups; the website can call the same routes:
  GET  /api/rank/x/{exam}/meta                 exam = adv | wb
  POST /api/rank/x/{exam}/estimate | predict | college | branch | compare
"""
import bisect, gzip, json, math, statistics
from pathlib import Path
from typing import List, Literal, Optional

from fastapi import Depends, HTTPException
from pydantic import BaseModel, Field

DIR = Path(__file__).parent / "rank_data"
CAT_LABEL = {"GEN": "General", "OPEN": "Open", "EWS": "EWS", "OBC-NCL": "OBC-NCL", "OBC": "OBC", "SC": "SC", "ST": "ST", "TFW": "TFW"}


def fmt(n):
    s = str(int(n))
    if len(s) <= 3:
        return s
    head, tail, parts = s[:-3], s[-3:], []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ",".join(([head] if head else []) + parts + [tail])


def judge(close, lo, mid, hi):
    if close is None or close < lo:
        return None
    if close >= hi and close >= 1.15 * mid:
        return "safe"
    return "likely" if close >= hi else "borderline"


class Seat:
    __slots__ = ("prog", "quota", "cat", "pwd", "female", "kind", "cells", "close", "rnd", "y25")

    def __init__(self, prog, quota, cat, pwd, female, kind, cells, y25):
        self.prog, self.quota, self.cat, self.pwd, self.female, self.kind, self.cells, self.y25 = prog, quota, cat, pwd, female, kind, cells, y25
        self.close, self.rnd = next((c[1], i) for i, c in reversed(list(enumerate(cells))) if c[1])


class Exam:
    """One exam's seats, programs and colleges, and the rules for who may take which seat."""
    key = name = ""
    categories: list = []
    headline = "Computer Science"  # the group College compare shows beside the toughest and easiest

    def __init__(self, file):
        d = json.load(gzip.open(DIR / file, "rt", encoding="utf-8"))
        self.d, self.rounds, self.max_marks = d, d["rounds"], d["max_marks"]
        self.insts, self.progs = d["institutes"], d["programs"]
        self.seats = [self.seat(row) for row in d["seats"]]
        by_prog = {}
        for s in self.seats:
            by_prog.setdefault(s.prog, []).append(s)
        self.by_prog = by_prog
        # A program's demand: its open seat's lowest closing rank (most wanted first).
        self.demand = {p: self.demand_of(ss) for p, ss in by_prog.items()}
        self.order = sorted(by_prog, key=lambda p: (self.demand[p], p))
        self.by_inst = {}
        for p in self.order:
            self.by_inst.setdefault(self.progs[p]["inst"], []).append(p)
        self.groups = sorted({self.progs[p]["group"] for p in self.order}, key=lambda g: min(self.demand[p] for p in self.order if self.progs[p]["group"] == g))

    def college(self, i):
        c = self.insts[i]
        return {"id": i, "short": c["short"], "name": c["name"], "city": c["city"], "state": c["state"], "kind": c["kind"]}

    @staticmethod
    def demand_of(ss):
        return min((s.close for s in ss if s.cat == "OPEN" and not s.pwd and not s.female), default=10 ** 9)

    def meta(self):
        cols = sorted(self.by_inst, key=lambda i: min(self.demand[p] for p in self.by_inst[i]))
        return {"exam": self.key, "name": self.name, "year": self.d["year"], "max_marks": self.max_marks, "rounds": self.rounds,
                "trend_label": self.d["trend_label"], "groups": self.groups, "kinds": self.kinds,
                "categories": [{"key": c, "label": CAT_LABEL[c]} for c in self.categories], "fields": self.fields,
                "colleges": [{**self.college(i), "programs": len(self.by_inst[i])} for i in cols],
                "notes": self.notes, "sources": self.d["sources"], "official": self.official, "score": self.score_help, "headline": self.headline}


class Adv(Exam):
    key, name = "adv", "JEE Advanced"
    categories = ["GEN", "EWS", "OBC-NCL", "SC", "ST"]
    kinds: list = []
    fields = {"female": True, "home": False, "tfw": False, "jee_rank": False, "cat_rank": True, "pwd_rank": True}
    official = "https://josaa.admissions.nic.in/Applicant/SeatAllotmentResult/CurrentORCR.aspx"
    score_help = {"marks": "Marks (out of 360)", "rank": "CRL rank (rank card se)", "marks_min": -100}
    LIST_OF = {"OPEN": "CRL", "EWS": "GEN-EWS", "OBC-NCL": "OBC-NCL", "SC": "SC", "ST": "ST"}
    notes = ["Sirf IIT (aur IISc) seats, JoSAA 2026 Round 1-5. Category seat ki closing rank us category ki rank list mein hai.",
             "Marks se rank: JEE (Advanced) 2026 ki official report (har 100vi rank ke marks). Category-PwD list report mein nahi, wo rank card se daalo.",
             "Closing rank = us round mein seat par allot hui aakhri rank. Preparatory (P) ranks list mein nahi."]

    def __init__(self):
        super().__init__("jee_adv_2026.json.gz")
        self.lists = self.d["lists"]

    @staticmethod
    def seat(row):
        prog, quota, cat, pwd, female, cells, y25 = row
        return Seat(prog, quota, cat, pwd, female, None, cells, y25)

    def list_of(self, s):
        base = self.LIST_OF[s.cat]
        return ("CRL-PwD" if base == "CRL" else f"{base}-PwD") if s.pwd else base

    # official table: every 100th rank of a list and its marks
    def marks_at(self, lst, rank):
        t = self.lists.get(lst)
        if not t:
            return None
        rs = [r for r, _ in t]
        i = bisect.bisect_left(rs, rank)
        if i >= len(t):
            return t[-1][1]
        if i == 0:
            return t[0][1]
        (r0, m0), (r1, m1) = t[i - 1], t[i]
        return round(m0 + (rank - r0) * (m1 - m0) / (r1 - r0))

    def rank_at(self, lst, marks):
        """Rank reached with these marks (inverse of the table); None below the list's last ranked marks."""
        t = self.lists[lst]
        if marks < t[-1][1]:
            return None
        if marks >= t[0][1]:
            return 1
        for (r0, m0), (r1, m1) in zip(t, t[1:]):
            if m0 >= marks >= m1:
                return max(1, round(r0 + (m0 - marks) * (r1 - r0) / max(1, m0 - m1)))
        return t[-1][0]

    def student(self, f):
        cat = f.category if f.category in self.categories else "GEN"
        own = self.LIST_OF["OPEN" if cat == "GEN" else cat]
        marks = f.marks
        if marks is None and f.rank:
            marks = self.marks_at("CRL", f.rank)
        if marks is None and f.cat_rank and own != "CRL":
            marks = self.marks_at(own, f.cat_rank)
        if marks is None:
            raise HTTPException(422, "Marks ya CRL rank mein se koi ek daalo.")
        ranks = {}
        # Marks worked out from a rank are only near: the other lists then get a wider range, never one exact number.
        near = 0.5 if f.marks is not None else 2.5
        for lst in {"CRL", own} | ({"CRL-PwD"} if f.pwd else set()):
            hi, lo = self.rank_at(lst, marks - near), self.rank_at(lst, marks + near)
            if lo is not None:
                ranks[lst] = [lo, hi if hi is not None else self.lists[lst][-1][0]]
        if f.rank:
            ranks["CRL"] = [f.rank, f.rank]
        if f.cat_rank and own != "CRL":
            ranks[own] = [f.cat_rank, f.cat_rank]
        if f.pwd and f.pwd_rank:
            ranks["CRL-PwD" if own == "CRL" else f"{own}-PwD"] = [f.pwd_rank, f.pwd_rank]
        return Student(self, f, cat, marks, ranks, exact=f.marks is None, main=own if own in ranks else "CRL")

    def eligible(self, st, s):
        return (s.cat == "OPEN" or s.cat == st.cat) and (not s.pwd or st.f.pwd) and (not s.female or st.f.female)

    def path(self, s):
        return f"{CAT_LABEL[s.cat]}{' (PwD)' if s.pwd else ''} · {'Female-only' if s.female else 'Gender-neutral'}"

    def rank_type(self, s):
        return self.list_of(s) if s.cat == "OPEN" and not s.pwd else f"{self.list_of(s)} rank"

    def need(self, st, s, close):
        return self.marks_at(self.list_of(s), close)

    def own_path(self, st, seats):
        """No score: the seat a student of this profile would look at first."""
        def score(s):
            return (s.cat == st.cat) * 4 + (s.female == bool(st.f.female)) * 2 + (s.pwd == bool(st.f.pwd))
        ok = [s for s in seats if self.eligible(st, s)]
        return max(ok, key=lambda s: (score(s), s.close), default=None)


class Wb(Exam):
    key, name = "wb", "WBJEE"
    categories = ["GEN", "OBC", "SC", "ST", "EWS"]
    kinds = ["Govt", "Private"]
    fields = {"female": False, "home": True, "tfw": True, "jee_rank": True, "cat_rank": False, "pwd_rank": False}
    official = "https://wbjeeb.nic.in"
    score_help = {"marks": "Marks (out of 200)", "rank": "GMR (rank card se)", "marks_min": -50}
    notes = ["WBJEE seats GMR (General Merit Rank) par bharti hain, category seats bhi GMR par. JEE(Main) seats JEE Main CRL par.",
             "Home State seats sirf West Bengal domicile ke liye; All India seats sabke liye. TFW = Tuition Fee Waiver (income limit wale WB students).",
             "WBJEEB marks-rank table publish nahi karta; marks se GMR 3 public analyses ki range hai. Rank card aa gaya ho to GMR daalo."]

    def __init__(self):
        super().__init__("wbjee_2026.json.gz")
        self.curves, self.last_gmr = self.d["curves"], self.d["last_gmr"]

    @staticmethod
    def seat(row):
        prog, kind, quota, cat, pwd, cells, y25 = row
        return Seat(prog, quota, cat, pwd, 0, kind, cells, y25)

    def curve_rank(self, points, marks):
        ms = [p[0] for p in reversed(points)]
        rs = [math.log(p[1]) for p in reversed(points)]
        if marks < ms[0]:
            return self.last_gmr
        i = bisect.bisect_left(ms, marks)
        if i >= len(ms):
            return 1
        if ms[i] == marks:
            return round(math.exp(rs[i]))
        m0, m1, r0, r1 = ms[i - 1], ms[i], rs[i - 1], rs[i]
        return max(1, round(math.exp(r0 + (marks - m0) * (r1 - r0) / (m1 - m0))))

    def ranks_at(self, marks):
        return [self.curve_rank(c["points"], marks) for c in self.curves]

    def mid_rank(self, marks):
        return round(statistics.median(self.ranks_at(marks)))

    def student(self, f):
        cat = f.category if f.category in self.categories else "GEN"
        ranks = {}
        if f.rank:
            ranks["GMR"] = [f.rank, f.rank]
        elif f.marks is not None:
            rs = self.ranks_at(f.marks)
            ranks["GMR"] = [min(rs), max(rs)]
        if f.jee_rank:
            ranks["JEE Main CRL"] = [f.jee_rank, f.jee_rank]
        if not ranks:
            raise HTTPException(422, "Marks ya GMR mein se koi ek daalo.")
        st = Student(self, f, cat, f.marks, ranks, exact=f.rank is not None, main="GMR" if "GMR" in ranks else "JEE Main CRL")
        if f.rank is None and f.marks is not None:
            st.mids["GMR"] = self.mid_rank(f.marks)
        return st

    def list_of(self, s):
        return "JEE Main CRL" if s.kind == "J" else "GMR"

    def eligible(self, st, s):
        f = st.f
        if s.quota == "HS" and not f.home:
            return False
        if s.cat == "TFW":
            return bool(f.tfw and f.home)
        return (s.cat == "OPEN" or s.cat == st.cat) and (not s.pwd or f.pwd)

    def path(self, s):
        where = "JEE Main seat · All India" if s.kind == "J" else ("Home State" if s.quota == "HS" else "All India")
        return f"{where} · {CAT_LABEL[s.cat]}{' (PwD)' if s.pwd else ''}"

    def rank_type(self, s):
        return self.list_of(s)

    def need(self, st, s, close):
        if s.kind == "J":
            return None
        return next((m for m in range(0, self.max_marks + 1) if self.mid_rank(m) <= close), self.max_marks)

    def own_path(self, st, seats):
        def score(s):
            return (s.kind == "W") * 8 + (s.cat == st.cat) * 4 + (s.quota == ("HS" if st.f.home else "AI")) * 2 + (s.pwd == bool(st.f.pwd))
        ok = [s for s in seats if self.eligible(st, s) and (s.kind == "W" or st.f.jee_rank)]
        return max(ok, key=lambda s: (score(s), s.close), default=None)


class NeetSeat(Seat):
    __slots__ = ("home", "lab")


class Neet(Exam):
    """NEET UG: MCC's seats (All India 15%, AIIMS / JIPMER / central open seats, deemed and self-financed; every state, NEET
    AIR) and each state's own seats (its home-state quota, and its private open seats for every state). Most states fill on
    NEET AIR; Kerala, Tamil Nadu, Telangana, Jharkhand and J&K on the state's own merit rank, so those seats are judged only
    on the state rank the student types (no AIR -> state rank guess). Marks -> AIR is Rank World's estimate from NTA's 2026
    numbers (wc_rank_estimate). Data: rank_data/neet_2026.json.gz (tools/rank_data/build_neet.py, from the checked builds)."""
    key, name = "neet", "NEET UG"
    categories = ["GEN", "EWS", "OBC-NCL", "SC", "ST"]
    kinds = ["Govt", "Private", "AIIMS", "JIPMER", "ESIC", "Deemed"]
    headline = "MBBS"
    fields = {"female": True, "home": False, "tfw": False, "jee_rank": False, "cat_rank": False, "pwd_rank": False, "state": True}
    official = "https://mcc.nic.in/ug-medical-counselling/"
    score_help = {"marks": "Marks (out of 720)", "rank": "NEET AIR", "marks_min": -180}
    EST = {"GEN": "UR/EWS", "EWS": "UR/EWS", "OBC-NCL": "OBC", "SC": "SC", "ST": "ST"}
    notes = ["MCC (All India 15%, AIIMS, JIPMER, central, deemed) aur aapke home state ki seats: 2026 Round 1-3 aur Stray, MBBS aur BDS. "
             "Category aur PwD seats bhi rank par bharti hain.",
             "Marks se AIR: NTA NEET (UG) 2026 ke official numbers se andaaza (Rank World wala). Scorecard aa gaya ho to AIR daalo.",
             "Closing rank = us round mein seat par allot hui aakhri rank, counselling ki apni list se. Kerala, Tamil Nadu, Telangana, "
             "Jharkhand aur J&K state merit rank se bharte hain: wahan aapka state rank hi chalega.",
             "State seats: wahi category jo saaf General / EWS / OBC / SC / ST (aur PwD, women) se milti hai. Sports, ex-servicemen, "
             "management, NRI jaisi seats isme nahi."]

    def __init__(self):
        import wc_rank_estimate as est
        super().__init__("neet_2026.json.gz")
        self.est, self.quotas = est, self.d["quotas"]
        self.states = {s["name"]: s for s in self.d["states"]}
        # marks -> how many scored that much or more (middle estimate), worked out once: need() is then a lookup
        pts = []
        for m in range(est.YEARS[self.d["year"]]["top"], -181, -1):
            got = est.count_at(self.d["year"], m)
            if got is None:
                break
            pts.append((m, got[0]))
        self.need_m, self.need_c = [m for m, _ in pts], [c for _, c in pts]

    @staticmethod
    def seat(row):
        prog, quota, cat, pwd, cells, y25, female, home, lst, lab = row
        s = NeetSeat(prog, quota, cat, pwd, female, lst, cells, y25)
        s.home, s.lab = home, lab
        return s

    @staticmethod
    def demand_of(ss):
        """Most wanted by NEET AIR; a college only on a state's own rank comes after those, in its own order."""
        air = [s.close for s in ss if s.cat == "OPEN" and not s.pwd and not s.female and s.kind == "AIR"]
        if air:
            return min(air)
        return 10 ** 8 + min((s.close for s in ss if s.cat == "OPEN"), default=min(s.close for s in ss))

    def meta(self):
        return {**super().meta(), "states": self.d["states"]}

    def own_list(self, f):
        """The home state's own merit list ("Kerala rank") when its seats fill on one, else None."""
        s = self.states.get(f.state or "")
        return s["list"] if s and s["list"] != "AIR" else None

    def student(self, f):
        cat = f.category if f.category in self.categories else "GEN"
        own = self.own_list(f)
        ranks, r = {}, None
        if f.rank:
            ranks["AIR"] = [f.rank, f.rank]
        elif f.marks is not None:
            r = self.est.by_marks(self.d["year"], f.marks, self.EST[cat], f.pwd)
            if not r["ok"]:
                raise HTTPException(422, r["why"])
            ranks["AIR"] = [r["rank"]["low"], r["rank"]["high"]]
        elif not (own and f.state_rank):
            raise HTTPException(422, "Marks, NEET AIR ya state rank mein se koi ek daalo.")
        if own and f.state_rank:
            ranks[own] = [f.state_rank, f.state_rank]
        st = Student(self, f, cat, f.marks if r else None, ranks, exact=r is None, main="AIR" if "AIR" in ranks else own)
        if r:
            st.mids["AIR"], st.qualifies = r["rank"]["mid"], r["qualifies"]
        return st

    def list_of(self, s):
        return s.kind

    def eligible(self, st, s):
        f = st.f
        return (not s.home or s.home == f.state) and (not s.female or f.female) and (s.cat == "OPEN" or s.cat == st.cat) and (not s.pwd or f.pwd)

    def path(self, s):
        return f"{self.quotas.get(s.quota, s.quota)} · {s.lab or CAT_LABEL[s.cat]}{' · women' if s.female else ''}{' (PwD)' if s.pwd else ''}"

    def rank_type(self, s):
        return s.kind

    def need(self, st, s, close):
        if s.kind != "AIR":
            return None
        i = bisect.bisect_left(self.need_c, close)
        return self.need_m[i] if i < len(self.need_m) else None

    def own_path(self, st, seats):
        f = st.f

        def score(s):
            return ((s.cat == st.cat) * 8 + (bool(s.home) and s.home == f.state) * 4 + (s.quota == "AI") * 2
                    + (s.pwd == bool(f.pwd)) + (s.female == bool(f.female)))
        ok = [s for s in seats if self.eligible(st, s)]
        return max(ok, key=lambda s: (score(s), s.close), default=None)

    def compare_side(self, rows):
        """College compare for NEET: one college is mostly one course, so its row is the student's seat path on its main
        course (MBBS before BDS), round 1 against the last round, and last year."""
        if not rows:
            return {"branches": 0, "path": None, "first": None, "final": None, "y25": None}
        p, s = min(rows, key=lambda r: (self.progs[r[0]]["group"] != self.headline, r[1].close))
        i = next(i for i, c in enumerate(s.cells) if c[1])
        course = self.progs[p]["name"]
        side = lambda k, close: {"branch": course, "close": close, "label": self.rounds[k], "rank_type": s.kind, "need": self.need(None, s, close)}  # noqa: E731
        return {"branches": len(rows), "path": self.path(s), "first": side(i, s.cells[i][1]), "final": side(s.rnd, s.close), "y25": s.y25}

    def summary(self, st, with_score=True):
        f, own = st.f, self.own_list(st.f)
        score = None
        if with_score:
            score = f"{f.marks} / {self.max_marks} marks" if f.marks is not None and not f.rank else f"AIR {fmt(f.rank)}" if f.rank else None
        bits = [score, f"{own} {fmt(f.state_rank)}" if with_score and own and f.state_rank else None, CAT_LABEL[st.cat],
                "PwD" if f.pwd else None, "Female" if f.female else None, f.state or "Home state nahi chuna"]
        return " · ".join(b for b in bits if b)


class Student:
    def __init__(self, exam, f, cat, marks, ranks, exact, main):
        self.x, self.f, self.cat, self.marks, self.ranks, self.exact, self.main = exam, f, cat, marks, ranks, exact, main
        self.mids = {k: round((a + b) / 2) for k, (a, b) in ranks.items()}

    def band(self, lst):
        """(best, middle, worst) estimate for a list; an exact rank gets the small band that marks Borderline."""
        if lst not in self.ranks:
            return None
        lo, hi = self.ranks[lst]
        if lo == hi:
            return lo, lo, lo + max(50 if lst != "CRL-PwD" else 5, round(lo * 0.05))
        return lo, self.mids[lst], hi

    def chance(self, s):
        b = self.band(self.x.list_of(s))
        return judge(s.close, *b) if b and self.x.eligible(self, s) else None

    def best(self, seats):
        """The eligible seat with the most room for this student (closing rank / own rank on that list)."""
        best = None
        for s in seats:
            b = self.band(self.x.list_of(s))
            if not b or not self.x.eligible(self, s):
                continue
            room = s.close / max(1, b[1])
            if best is None or room > best[0]:
                best = (room, s)
        return best[1] if best else None

    def gap(self, s):
        lst = self.x.list_of(s)
        lo = self.ranks[lst][0]
        need = self.x.need(self, s, s.close)
        if not self.exact and self.marks is not None and need is not None and need > self.marks:
            return f"lagbhag +{max(1, round(need - self.marks))} marks aur"
        return f"{lst} lagbhag {fmt(max(1, lo - s.close))} aur upar chahiye"


# ---------- request ----------
class XIn(BaseModel):
    marks: Optional[int] = Field(default=None, ge=-180, le=720)  # each exam's own range is checked in check()
    rank: Optional[int] = Field(default=None, ge=1, le=2000000)
    cat_rank: Optional[int] = Field(default=None, ge=1, le=500000)
    pwd_rank: Optional[int] = Field(default=None, ge=1, le=100000)
    jee_rank: Optional[int] = Field(default=None, ge=1, le=2000000)
    category: str = "GEN"
    female: bool = False
    pwd: bool = False
    home: bool = True
    tfw: bool = False
    branches: List[str] = []
    kind: str = "all"
    page: int = Field(default=1, ge=1, le=2)
    state: Optional[str] = Field(default=None, max_length=60)  # NEET: the home state, for its state quota seats
    state_rank: Optional[int] = Field(default=None, ge=1, le=500000)  # NEET: that state's own merit rank (Kerala, TN ...)


class CollegeXIn(XIn):
    id: int = Field(ge=0)


class BranchXIn(XIn):
    group: str


class CompareXIn(XIn):
    ids: List[int] = Field(min_length=1, max_length=3)


EXAMS = {}
KINDS = {"adv": lambda: Adv(), "wb": lambda: Wb(), "neet": lambda: Neet()}
# NEET's tools open on the owner's switch (wc_college.tools_open); server.py sets this to that check.
NEET_GATE = None


def exam_of(key: str) -> Exam:
    if key not in KINDS:
        raise HTTPException(404, "Exam nahi mila.")
    if key not in EXAMS:
        EXAMS[key] = KINDS[key]()
    return EXAMS[key]


async def gate(exam: str):
    """JEE's exams pass straight through; NEET needs a Witcircle build with NEET on and the owner's college tools switch."""
    if exam == "neet":
        from exam_groups import require_active_exam
        require_active_exam("NEET")
        if NEET_GATE is None or not await NEET_GATE():
            raise HTTPException(423, "SOON")


def has_score(f):
    return any(v is not None for v in (f.marks, f.rank, f.cat_rank, f.jee_rank, f.state_rank))


def check(x, f):
    if f.category not in x.categories:
        raise HTTPException(422, f"Category in mein se ek chuno: {', '.join(x.categories)}.")
    if f.marks is not None and not (x.score_help["marks_min"] <= f.marks <= x.max_marks):
        raise HTTPException(422, f"Marks {x.score_help['marks_min']} se {x.max_marks} ke beech daalo.")
    if f.state and f.state not in getattr(x, "states", {}):
        raise HTTPException(422, "Home state list mein se chuno.")


def item(x, st, s, tag=None, gap=None):
    p = x.progs[s.prog]
    c = x.insts[p["inst"]]
    out = {"id": s.prog, "inst": p["inst"], "college": c["short"], "place": c["city"], "kind": c["kind"], "branch": p["name"], "degree": p["degree"],
           "group": p["group"], "close": s.close, "round": x.rounds[s.rnd], "path": x.path(s), "rank_type": x.rank_type(s), "y25": s.y25}
    if tag:
        out["tag"] = tag
    if gap:
        out["gap"] = gap
    return out


def row_of(x, st, p, s):
    """A program's round-by-round line on one seat path (the student's best, or the profile's own path)."""
    band = st.band(x.list_of(s)) if st else None
    cells = [{"open": o, "close": c, "in": bool(band and c and c >= band[0]), "mine": band[0] if band else None, "hi": band[2] if band else None,
              "need": x.need(st, s, c) if c else None} for o, c in s.cells]
    need = x.need(st, s, s.close)
    prog = x.progs[p]
    return {"prog": p, "branch": prog["name"], "degree": prog["degree"], "group": prog["group"], "path": x.path(s), "rank_type": x.rank_type(s),
            "cells": cells, "final": {"label": x.rounds[s.rnd], "close": s.close}, "y25": s.y25, "need": need,
            "tag": st.chance(s) if st and band else None, "first_in": next((x.rounds[i] for i, c in enumerate(cells) if c["in"]), None)}


def pick(x, st, seats, scored):
    return st.best(seats) if scored else x.own_path(st, seats)


def profile_student(x, f):
    """With a score: the real student. Without: a stand-in that only carries the profile (for the seat path)."""
    if has_score(f):
        return x.student(f), True
    st = Student(x, f, f.category if f.category in x.categories else "GEN", None, {}, True, "")
    return st, False


def summary(x, st):
    f = st.f
    if x.key == "neet":
        return x.summary(st)
    score = f"{f.marks} / {x.max_marks} marks" if f.marks is not None else (f"{'CRL' if x.key == 'adv' else 'AIR' if x.key == 'neet' else 'GMR'} {fmt(f.rank)}" if f.rank else
                                                                              f"Rank {fmt(f.cat_rank or f.jee_rank or 0)}")
    bits = [score, CAT_LABEL[st.cat], "PwD" if f.pwd else None]
    if x.key == "adv":
        bits += ["Female"] if f.female else []
    elif x.key == "wb":
        bits += ["WB domicile" if f.home else "Other state", "TFW" if f.tfw and f.home else None, f"JEE Main {fmt(f.jee_rank)}" if f.jee_rank else None]
    return " · ".join(b for b in bits if b)


def result(x, st, in_reach, total):
    lines = [{"label": k if x.key in ("wb", "neet") else (k if k in ("CRL", "CRL-PwD") else f"{k} rank"), "range": v} for k, v in st.ranks.items()]
    lines.sort(key=lambda l: l["label"].split(" ")[0] != st.main)
    res = {"summary": summary(x, st), "main": lines[0] if lines else None, "lines": lines, "from_marks": not st.exact, "in_reach": in_reach, "total": total}
    if x.key == "adv":
        if "CRL" not in st.ranks and st.marks is not None:
            res["check"] = f"{st.marks} marks par CRL mein jagah nahi (CRL ke aakhri rank par {x.lists['CRL'][-1][1]} marks)."
        if st.f.pwd and st.cat != "GEN" and not st.f.pwd_rank:
            res["spread"] = f"{st.cat}-PwD rank report mein nahi; rank card se daaloge to {st.cat}-PwD seats bhi judengi."
    elif x.key == "neet":
        checks = []
        if not st.exact:
            lo, hi = st.ranks["AIR"]
            res["spread"] = f"{st.marks} marks par NTA 2026 ke numbers se AIR lagbhag {fmt(lo)} se {fmt(hi)}; beech ka andaaza {fmt(st.mids['AIR'])}."
            if not st.qualifies["ok"]:
                checks.append(f"{st.marks} marks qualifying cut-off ({st.qualifies['cutoff']}) se kam hain: counselling ke liye qualify nahi.")
        own = x.own_list(st.f)
        if own and own not in st.ranks:
            checks.append(f"{st.f.state} ki state seats {own} se bharti hain: wo rank daalo to woh seats bhi judengi.")
        if not st.f.state:
            checks.append("Home state chuno to us state ki quota seats bhi judengi.")
        if checks:
            res["check"] = " ".join(checks)
    elif not st.exact and st.marks is not None:
        rs = x.ranks_at(st.marks)
        res["spread"] = f"{st.marks} marks par 3 analyses GMR {fmt(min(rs))} se {fmt(max(rs))} batate hain; beech ka andaaza {fmt(statistics.median(rs))}."
    return res


def _pool(x, f):
    groups = set(f.branches) & set(x.groups)
    kind = f.kind if f.kind in x.kinds else "all"
    return [p for p in x.order if (not groups or x.progs[p]["group"] in groups)
            and (kind == "all" or x.insts[x.progs[p]["inst"]]["kind"] == kind)]


def predict(exam: str, body: XIn):
    x = exam_of(exam)
    check(x, body)
    st = x.student(body)
    reach, near = [], []
    pool = _pool(x, body)
    for p in pool:
        s = st.best(x.by_prog[p])
        if not s:
            continue
        t = st.chance(s)
        if t:
            reach.append((s, t))
        elif len(near) < 5:
            b = st.band(x.list_of(s))
            if s.close >= b[0] / 1.15:
                near.append(s)
    chosen, taken = [], set()
    for tag, n in (("borderline", 20), ("likely", 15), ("safe", 15)):
        taken.update([i for i, (_, t) in enumerate(reach) if t == tag][:n])
    for i in range(len(reach)):
        if len(taken) >= 50:
            break
        taken.add(i)
    chosen = [reach[i] for i in sorted(taken)]
    page = chosen[(body.page - 1) * 25: body.page * 25]
    return {"result": result(x, st, len(reach), len(pool)), "page": body.page, "pages": max(1, math.ceil(len(chosen) / 25)), "total": len(chosen),
            "items": [item(x, st, s, t) for s, t in page], "near": [item(x, st, s, gap=st.gap(s)) for s in near],
            "rounds": x.rounds, "trend_label": x.d["trend_label"], "notes": x.notes}


def college(exam: str, body: CollegeXIn):
    x = exam_of(exam)
    check(x, body)
    if body.id not in x.by_inst:
        raise HTTPException(404, "College nahi mila.")
    st, scored = profile_student(x, body)
    rows = []
    for p in x.by_inst[body.id]:
        s = pick(x, st, x.by_prog[p], scored)
        if s:
            rows.append(row_of(x, st if scored else None, p, s))
    return {"college": x.college(body.id), "rounds": x.rounds, "rows": rows, "total": len(x.by_inst[body.id]), "trend_label": x.d["trend_label"],
            "you": result(x, st, sum(1 for r in rows if r["tag"]), len(rows)) if scored else None, "notes": x.notes, "official": x.official}


def branch(exam: str, body: BranchXIn):
    x = exam_of(exam)
    check(x, body)
    if body.group not in x.groups:
        raise HTTPException(404, "Branch nahi mili.")
    st, scored = profile_student(x, body)
    rows = []
    for p in x.order:
        if x.progs[p]["group"] != body.group:
            continue
        s = pick(x, st, x.by_prog[p], scored)
        if s:
            r = row_of(x, st if scored else None, p, s)
            c = x.insts[x.progs[p]["inst"]]
            rows.append({**r, "inst": x.progs[p]["inst"], "college": c["short"], "place": c["city"], "kind": c["kind"]})
        if len(rows) == 100:
            break
    return {"group": body.group, "rounds": x.rounds, "rows": rows, "trend_label": x.d["trend_label"],
            "you": result(x, st, sum(1 for r in rows if r["tag"]), len(rows)) if scored else None, "notes": x.notes, "official": x.official}


def compare(exam: str, body: CompareXIn):
    x = exam_of(exam)
    check(x, body)
    st, _ = profile_student(x, body.model_copy(update={"marks": None, "rank": None, "cat_rank": None, "jee_rank": None, "state_rank": None}))
    out = []
    for i in body.ids:
        if i not in x.by_inst:
            out.append({"id": i, "missing": True})
            continue
        rows = [(p, x.own_path(st, x.by_prog[p])) for p in x.by_inst[i]]
        rows = [(p, s) for p, s in rows if s]

        def side(p, s):
            return {"branch": x.progs[p]["name"], "close": s.close, "label": x.rounds[s.rnd], "rank_type": x.rank_type(s), "need": x.need(st, s, s.close)}
        cs = [(p, s) for p, s in rows if x.progs[p]["group"] == x.headline]
        if x.key == "neet":
            out.append({**x.college(i), **x.compare_side(rows)})
            continue
        out.append({**x.college(i), "branches": len(rows), "path": x.path(rows[0][1]) if rows else None,
                    "toughest": side(*min(rows, key=lambda r: r[1].close)) if rows else None,
                    "easiest": side(*max(rows, key=lambda r: r[1].close)) if rows else None,
                    "cs": side(*min(cs, key=lambda r: r[1].close)) if cs else None, "cs_count": len(cs)})
    return {"items": out, "notes": [f"Aapki profile ({summary_profile(x, st)}) ke seat path par, {x.rounds[-1]} tak ki closing rank."] + x.notes[:1]}


def summary_profile(x, st):
    f = st.f
    if x.key == "neet":
        return x.summary(st, with_score=False)
    bits = [CAT_LABEL[st.cat], "PwD" if f.pwd else None]
    if x.key == "adv":
        bits += ["Female"] if f.female else []
    elif x.key == "wb":
        bits += ["WB domicile" if f.home else "Other state", "TFW" if f.tfw and f.home else None]
    return " · ".join(b for b in bits if b)


def estimate(exam: str, body: XIn):
    """Rank predictor: marks -> every rank list the student is on (JEE Advanced) / GMR range with each analysis (WBJEE)."""
    x = exam_of(exam)
    check(x, body)
    if body.marks is None:
        raise HTTPException(422, "Marks daalo.")
    st = x.student(body.model_copy(update={"rank": None, "cat_rank": None, "pwd_rank": None, "jee_rank": None}))
    out = {"exam": x.key, **result(x, st, 0, 0)}
    if x.key == "wb":
        out["sources"] = [{"label": c["label"], "url": c["url"], "rank": r} for c, r in zip(x.curves, x.ranks_at(body.marks))]
        out["last_gmr"] = x.last_gmr
    elif x.key == "adv":
        out["qualify"] = [{"label": k, "marks": t[-1][1], "last": t[-1][0]} for k, t in x.lists.items()]
    out["notes"] = x.notes[2:] if x.key == "wb" else x.notes[1:2]
    return out


def register(router):
    deps = [Depends(gate)]

    @router.get("/x/{exam}/meta", dependencies=deps)
    def _meta(exam: Literal["adv", "wb", "neet"]):
        return exam_of(exam).meta()

    router.post("/x/{exam}/estimate", dependencies=deps)(estimate)
    router.post("/x/{exam}/predict", dependencies=deps)(predict)
    router.post("/x/{exam}/college", dependencies=deps)(college)
    router.post("/x/{exam}/branch", dependencies=deps)(branch)
    router.post("/x/{exam}/compare", dependencies=deps)(compare)
