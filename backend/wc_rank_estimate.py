"""Witcircle NEET Rank I, the estimators: marks -> rank, rank -> marks and percentile -> rank, worked out from NTA's own
numbers only and always shown as an estimate (plan/plan.md, part 11). No coaching or news site's marks-vs-rank table
is used. Nothing is stored; a request is pure arithmetic on the numbers below.

The official numbers, each with its source and page:
- how many appeared each year, and each year's qualifying cut-off marks with the count at the 50th percentile mark:
  NTA, "Key data points of NEET (UG) over years" (16 July 2026), pages 1 and 3;
- 2026's score bands (above 700, 650 and above, 600 and above, 500 and above, above 705, 690 and above) and its top
  score: NTA press release, 16 July 2026, page 2, and NTA's list of toppers, page 1;
- how many scored in each marks band, and the marks at selected ranks (every 50,000th): 2026, NTA's list of toppers
  (16 July 2026), pages 14-15; 2025, NTA's press release (14 June 2025), page 16;
- 2024's top ranks with their marks and percentiles: NTA press release, 26 July 2024, pages 5-6 (2024 has no marks
  bands, so its marks -> rank is not worked out).

How a rank is worked out:
- count(m) is how many candidates scored m or more. It is known exactly at every official point. At the 45th and
  40th percentile cut-off marks it follows from NTA's own definition of percentile (a candidate's percentile is the
  share of candidates who scored less), so about 55% and 60% of those who appeared scored at least that much.
- Between two points the count follows a smooth curve that never turns back (monotone cubic, PCHIP) drawn on the
  bell-curve (probit) scale. Checked by hiding each official point in turn and working it out from the others: the
  middle error was 0.3% (2026) and 0.7% (2025); the largest were at the very top, where points are far apart (2025's
  601 marks: 23% with 100 marks between its neighbours).
- The range shown follows that check: 2% at an official point, widening midway between two by 0.25% for each mark
  between them (at most 25%).
- A year is not used for marks where its official points are more than GAP marks apart (2024 between 715 and 162).
- Percentile -> rank needs no curve: (100 - percentile) / 100 x candidates is how many scored that mark or more, so
  the rank is at most that (NTA breaks ties by its tie rules, so it can be a little better).
Category rank is not estimated: no official number links a category's ranks to marks; the scorecard gives it."""
import math
from statistics import NormalDist

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from exam_groups import require_active_exam

NO_STORE = {"Cache-Control": "no-store"}
GAP = 300            # marks: the widest stretch between two official points the curve may bridge
FLOOR = 0.02         # the range at an official point (a rank's ties)
PER_MARK = 0.0025    # and midway between two points, 0.25% more for each mark between them, at most 25% (see above)
ND = NormalDist()

KEY = {"name": "NTA: Key data points of NEET (UG) over years, 16 July 2026",
       "url": "https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2026/07/202607161539405935.pdf"}
PRESS_2026 = {"name": "NTA press release: Result of NEET (UG) 2026, 16 July 2026",
              "url": "https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2026/07/20260716477215762.pdf"}
PRESS_2024 = {"name": "NTA press release: Re-revised result of NEET (UG) 2024, 26 July 2024",
              "url": "https://www.nta.ac.in/Download/Notice/Notice_20240726213317.pdf"}

CATEGORIES = ["UR/EWS", "OBC", "SC", "ST"]

# the marks bands each year: (from, to, how many scored in it), and the marks at selected ranks: (rank, marks)
BANDS_2026 = [(701, 720, 19), (651, 700, 1371), (601, 650, 8425), (551, 600, 27055), (501, 550, 52471), (451, 500, 77023),
              (401, 450, 105403), (351, 400, 142003), (301, 350, 180494), (251, 300, 215148), (201, 250, 250899), (151, 200, 289565)]
RANKS_2026 = [(50000, 535), (100000, 493), (150000, 460), (200000, 433), (250000, 410), (300000, 389), (350000, 371), (400000, 355),
              (450000, 340), (500000, 325), (550000, 312), (600000, 299), (650000, 287), (700000, 275), (750000, 264), (800000, 253),
              (850000, 242), (900000, 232), (950000, 222), (1000000, 212), (1050000, 202), (1100000, 193), (1150000, 185), (1200000, 176),
              (1250000, 167), (1300000, 159), (1350000, 150), (1400000, 143), (1450000, 135), (1500000, 126), (1550000, 119), (1600000, 110),
              (1650000, 102), (1700000, 94), (1750000, 85), (1800000, 76), (1850000, 66), (1900000, 54), (1950000, 38)]
BANDS_2025 = [(651, 686, 73), (601, 650, 1259), (551, 600, 10658), (501, 550, 39521), (451, 500, 69503), (401, 450, 88239),
              (351, 400, 105578), (301, 350, 126935), (251, 300, 157952), (201, 250, 198346), (144, 200, 303040)]
RANKS_2025 = [(50000, 502), (100000, 464), (150000, 433), (200000, 405), (250000, 380), (300000, 357), (350000, 336), (400000, 316),
              (450000, 298), (500000, 281)]
TOPPERS_2026 = {"name": "NTA: List of toppers of NEET (UG) 2026, 16 July 2026",
                "url": "https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2026/07/20260716180970800.pdf"}
PRESS_2025 = {"name": "NTA press release: Result of NEET (UG) 2025, 14 June 2025",
              "url": "https://cdnbbsr.s3waas.gov.in/s37bc1ec1d9c3426357e69acd5bf320061/uploads/2025/06/2025061472.pdf"}


def _from_bands(bands: list, src: str) -> list:
    """(lowest marks of a band, how many scored that or more, source), adding the bands from the top down."""
    out, total = [], 0
    for lo, _hi, n in bands:
        total += n
        out.append((lo, total, src))
    return out


# per year: candidates (the count NTA's percentiles are worked on), top score, qualifying marks (lowest marks that
# qualify) by category without / with PwBD, and the official points (marks, how many scored that or more, source).
# A rank R at marks M means about R scored M or more (NTA breaks ties, so a few more can share M).
YEARS = {
    2026: {"appeared": 1999895, "top": 715,
           "cutoff": {"UR/EWS": 213, "OBC": 177, "SC": 177, "ST": 177},
           "cutoff_pwbd": {"UR/EWS": 194, "OBC": 177, "SC": 177, "ST": 177},
           "points": [(715, 2, "press 2026 p. 2"), (706, 17, "press 2026 p. 2"), (690, 138, "toppers 2026 p. 1"),
                      (650, 1492, "press 2026 p. 2"), (600, 10160, "press 2026 p. 2"), (500, 90780, "press 2026 p. 2"),
                      (213, 996935, "key data p. 3")]
                     + _from_bands(BANDS_2026, "toppers 2026 p. 14")
                     + [(m, r, "toppers 2026 p. 14-15") for r, m in RANKS_2026]},
    2025: {"appeared": 2209318, "top": 686,
           "cutoff": {"UR/EWS": 144, "OBC": 113, "SC": 113, "ST": 113},
           "cutoff_pwbd": {"UR/EWS": 127, "OBC": 113, "SC": 113, "ST": 113},
           "points": [(686, 1, "press 2025 p. 3")] + [p for p in _from_bands(BANDS_2025, "press 2025 p. 16") if p[0] != 144]
                     + [(144, 1101151, "key data p. 3")] + [(m, r, "press 2025 p. 16") for r, m in RANKS_2025]},
    # 2024: 2,333,297 appeared, of whom 135 were unfair-means cases; NTA's percentiles are on the other 2,333,162. Its
    # press release gives no marks bands, so only the top and the cut-off are known: marks -> rank is not worked out
    2024: {"appeared": 2333162, "top": 720, "derive": True,
           "cutoff": {"UR/EWS": 162, "OBC": 127, "SC": 127, "ST": 127},
           "cutoff_pwbd": {"UR/EWS": 144, "OBC": 127, "SC": 127, "ST": 127},
           "points": [(720, 17, "press 2024 p. 5"), (716, 23, "press 2024 p. 6"), (715, 124, "press 2024 p. 6 (percentile 99.9946856)"),
                      (162, 1165334, "key data p. 3")]},
}


def points(year: int) -> list:
    """The year's official points, highest marks first (a year without marks bands: with the two that follow from the
    percentile cut-offs)."""
    y = YEARS[year]
    got = {m: (c, src) for m, c, src in y["points"]}
    n = y["appeared"]
    if y.get("derive"):  # no marks bands: the two points that follow from the percentile cut-offs
        for share, m in ((0.55, y["cutoff_pwbd"]["UR/EWS"]), (0.60, y["cutoff"]["OBC"])):
            got.setdefault(m, (round(share * n), f"{int(share * 100)}% of candidates (NTA's percentile cut-off)"))
    return sorted(((m, c, s) for m, (c, s) in got.items()), reverse=True)


def _z(count: float, n: int) -> float:
    return ND.inv_cdf(min(max(1 - count / n, 1e-9), 1 - 1e-9))


def _pchip(xs: list, ys: list, x: float) -> float:
    """Monotone cubic (Fritsch-Carlson) through (xs, ys), xs increasing."""
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / h[i] for i in range(n - 1)]
    m = [d[0]] + [0.0] * (n - 2) + [d[-1]]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            w1, w2 = 2 * h[i] + h[i - 1], h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    for i in range(n - 1):
        if xs[i] <= x <= xs[i + 1]:
            t = (x - xs[i]) / h[i]
            return ((2 * t ** 3 - 3 * t ** 2 + 1) * ys[i] + (t ** 3 - 2 * t ** 2 + t) * h[i] * m[i]
                    + (-2 * t ** 3 + 3 * t ** 2) * ys[i + 1] + (t ** 3 - t ** 2) * h[i] * m[i + 1])
    raise ValueError("outside the points")


def count_at(year: int, marks: float):
    """(mid, low, high, the two points around it) for how many scored `marks` or more; None where the year has no
    official points close enough (more than GAP marks apart) or the marks are outside its points."""
    y, pts = YEARS[year], points(year)
    n = y["appeared"]
    hi_m, lo_m = pts[0][0], pts[-1][0]
    if marks >= hi_m:
        c = pts[0][1]
        return c, c, c, (pts[0], pts[0])
    if marks < lo_m:
        return None
    for a, b in zip(pts, pts[1:]):
        if b[0] <= marks <= a[0]:
            if a[0] - b[0] > GAP:
                return None
            if marks in (a[0], b[0]):
                c = a[1] if marks == a[0] else b[1]
                return c, max(1, round(c / (1 + FLOOR))), round(c * (1 + FLOOR)), (a, b)
            xs = [p[0] for p in reversed(pts)]
            zs = [_z(p[1], n) for p in reversed(pts)]
            mid = n * (1 - ND.cdf(_pchip(xs, zs, marks)))
            t = (a[0] - marks) / (a[0] - b[0])
            e = FLOOR + min(0.25, PER_MARK * (a[0] - b[0])) * 4 * t * (1 - t)
            mid = min(max(mid, a[1]), b[1])
            return mid, max(a[1], mid / (1 + e)), min(b[1], mid * (1 + e)), (a, b)
    return None


def _round(x: float) -> int:
    """A rank as people say it: 3 significant figures above 1,000."""
    x = max(1, int(round(x)))
    if x < 1000:
        return x
    k = 10 ** (len(str(x)) - 3)
    return int(round(x / k) * k)


def qualifies(year: int, marks: float, category: str, pwbd: bool) -> dict:
    cut = YEARS[year]["cutoff_pwbd" if pwbd else "cutoff"][category]
    return {"ok": marks >= cut, "cutoff": cut}


def by_marks(year: int, marks: int, category: str, pwbd: bool) -> dict:
    y = YEARS[year]
    out = {"year": year, "qualifies": qualifies(year, marks, category, pwbd), "top": y["top"], "candidates": y["appeared"]}
    if marks > y["top"]:
        return {**out, "ok": False, "why": f"{year} mein sabse zyada {y['top']} marks the."}
    got = count_at(year, marks)
    if got is None:
        lowest = points(year)[-1][0]
        why = (f"{lowest} se kam marks par {year} ke official numbers rank nahi batate."
               if marks < lowest else f"{year} ke official numbers in marks ke aas-paas nahi hain, isliye andaaza nahi.")
        return {**out, "ok": False, "why": why}
    mid, lo, hi, (a, b) = got
    pct = 100 * (1 - mid / y["appeared"])
    return {**out, "ok": True, "rank": {"mid": _round(mid), "low": _round(lo), "high": _round(hi)},
            "percentile": round(pct, 4), "between": [{"marks": a[0], "count": a[1], "source": a[2]}, {"marks": b[0], "count": b[1], "source": b[2]}]}


def by_rank(year: int, rank: int) -> dict:
    """The lowest marks at which `rank` was reached (mid, and the range from the low and high curves)."""
    y = YEARS[year]
    found = {}
    for m in range(y["top"], -181, -1):
        got = count_at(year, m)
        if got is None:
            break
        mid, lo, hi, _ = got
        for k, c in (("mid", mid), ("low", lo), ("high", hi)):
            if k not in found and c >= rank:
                found[k] = m
        if len(found) == 3:
            break
    if "mid" not in found:
        return {"year": year, "ok": False, "candidates": y["appeared"], "why": f"{year} ke official numbers is rank tak marks nahi batate."}
    # more candidates above each mark (the high curve) means more marks are needed for the same rank
    return {"year": year, "ok": True, "candidates": y["appeared"], "marks": {"mid": found["mid"], "low": found.get("low", found["mid"]), "high": found.get("high", found["mid"])}}


def by_percentile(year: int, pct: float) -> dict:
    n = YEARS[year]["appeared"]
    return {"year": year, "ok": True, "rank": {"mid": max(1, math.ceil((100 - pct) / 100 * n))}, "candidates": n}


class EstimateIn(BaseModel):
    mode: str = Field(pattern="^(marks|rank|percentile)$")
    value: float
    category: str = "UR/EWS"
    pwbd: bool = False


def estimate(body: EstimateIn) -> dict:
    if body.category not in CATEGORIES:
        raise HTTPException(422, "Category: UR/EWS, OBC, SC ya ST.")
    v = body.value
    if body.mode == "marks":
        if v != int(v) or not -180 <= v <= 720:
            raise HTTPException(422, "Marks −180 se 720 ke beech poore ank mein daalo.")
        years = [by_marks(y, int(v), body.category, body.pwbd) for y in sorted(YEARS, reverse=True)]
    elif body.mode == "rank":
        if v != int(v) or not 1 <= v <= 2500000:
            raise HTTPException(422, "Rank 1 se 25,00,000 ke beech poore ank mein daalo.")
        years = [by_rank(y, int(v)) for y in sorted(YEARS, reverse=True)]
    else:
        if not 0 <= v <= 100:
            raise HTTPException(422, "Percentile 0 se 100 ke beech daalo.")
        years = [by_percentile(y, v) for y in sorted(YEARS, reverse=True)]
    return {"mode": body.mode, "value": v, "category": body.category, "pwbd": body.pwbd, "estimate": True, "years": years,
            "sources": [KEY, PRESS_2026, TOPPERS_2026, PRESS_2025, PRESS_2024],
            "note": "Ye andaaza hai: NTA ke official numbers (har saal kitne candidates, score bands, toppers ki rank, cut-off) "
                    "ke beech se nikala. Har saal paper aur candidates alag hote hain; asli rank NTA ka scorecard batata hai."}


def make_router():
    router = APIRouter()

    @router.post("/rank/neet/estimate")
    async def neet_estimate(body: EstimateIn):
        require_active_exam("NEET")  # a Witcircle build, NEET on, safe mode off
        return JSONResponse(estimate(body), headers=NO_STORE)

    return router
